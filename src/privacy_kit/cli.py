"""The `kit` command (PLAN.md, 2.4 and 2.6).

Two modes: `kit scan <path>...` reads the named files as they are on disk, with the exceptions
list of the current folder; `kit commit` reads what the next commit holds, the index's paths and
contents, with the index's exceptions list. Every search runs in the engine (2.3), with the kit's
rules (`rules.py`), the secrets from P4; a run with no rule is a configuration error, never a clean result.
`kit install` and `kit status` handle the hooks (2.9); `kit hook <name>` is what each hook runs: the pre-commit
hook runs the commit mode, with the kit's rules, from P4.
"""
import argparse
import os
import sys
from dataclasses import dataclass
from typing import Callable

from privacy_kit import __version__, engine, gitindex, install, rules
from privacy_kit.engine import SIZE_LIMIT, Engine, decode
from privacy_kit.exceptions import FILE, Malformed, excepted, lifts_review, load
from privacy_kit.findings import BLOCKED, CONFIG, REVIEW, Finding, content_findings, outcome, redact_path, show

RULES = rules.RULES  # the kit's detectors: the secrets, from P4

# What this version does not bring yet, per hook: fixed here, never taken from RULES at run time,
# so that a list of rules left empty by a failure never lets a hook pass; each mark leaves with the
# step that brings its mode, and a test that the hook then blocks with no rule comes in (decision 50).
NOT_YET = {
    "commit-msg": "the message mode comes in P6",
    "pre-push": "the push mode comes in P7",
}

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"


@dataclass
class Entry:
    """One file to check: its path, its size (None: unreadable), how to read its bytes, and
    whether it has a content here (a submodule has none)."""
    path: str
    size: int | None
    read: Callable[[], bytes]
    content: bool = True


def relative(path):
    """A typed path as the rules read it: an absolute one relative to the current folder, so that the folders above a
    file, a home folder among them, never block it by themselves (the expectation of P5, its note of 16:18)."""
    if not os.path.isabs(path):
        return path
    real = os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))
    return os.path.relpath(real, os.path.realpath(os.getcwd()))


def on_disk(path):
    def read():
        with open(path, "rb") as handle:
            return handle.read()
    try:
        size = os.path.getsize(path) if os.path.isfile(path) else None
    except OSError:
        size = None
    return Entry(relative(path), size, read)


def list_on_disk():
    try:
        with open(FILE, "rb") as handle:
            return handle.read()
    except FileNotFoundError:
        return None
    except OSError:
        raise Malformed("unreadable") from None


def in_index():
    """The staged entries, their contents read by blob id, and the index's exceptions list."""
    root = gitindex.toplevel()
    staged = gitindex.staged(root)
    oids = [oid for _, mode, oid in staged if mode != gitindex.SUBMODULE]
    size_of = dict(zip(oids, gitindex.sizes(root, oids)))
    loaded = gitindex.blobs(root, [oid for oid, size in size_of.items() if size is not None and size <= SIZE_LIMIT])
    entries = [Entry(path, size_of.get(oid), lambda oid=oid: loaded[oid] if oid in loaded else gitindex.blob(root, oid),
                     content=mode != gitindex.SUBMODULE) for path, mode, oid in staged]
    return entries, gitindex.indexed(root, FILE)


def review_line(shown, why):
    reason = {"size": "over 1 MiB", "binary": "binary", "time": f"its search passed {engine.TIMEOUT:g} s",
              "failed": "its search failed", "unreadable": "unreadable"}[why]
    return f"{shown}: review: {reason}; " + ("make it readable, or leave it out" if why == "unreadable" else WAY)


def content_of(entry, searcher):
    """The content's text and hits, or the cause of its review; a file in review is not searched."""
    if entry.size is None:
        return None, None, "unreadable"
    if entry.size > SIZE_LIMIT:
        return None, None, "size"
    try:
        data = entry.read()
    except OSError:
        return None, None, "unreadable"
    text = decode(data)
    if text is None:
        return None, None, "binary"
    hits, why = searcher.search(text, "content", entry.path)
    return text, hits, why


def check(entry, searcher, exceptions):
    """One file's output lines, its number of findings, and 1 if it went to review."""
    hits, why = searcher.search(entry.path, "path", entry.path)
    if why:  # a path not searched is never printed
        what = f"search passed {engine.TIMEOUT:g} s" if why == "time" else "search failed"
        return [f"[a path whose {what}]: review: its path's {what}; rename it"], 0, 1
    hits = [hit for hit in hits if not excepted(exceptions, entry.path, hit.type, entry.path[hit.start:hit.end])]
    shown = show(redact_path(entry.path, hits))
    found = [Finding("path", shown, None, tuple(sorted({hit.type for hit in hits})))] if hits else []
    if entry.content:
        text, hits, why = content_of(entry, searcher)
        if why and why != "unreadable" and lifts_review(exceptions, entry.path, entry.read):
            text, hits, why = "", [], None  # a whole-file exception: the file passes unread
        if why:
            return [str(f) for f in found] + [review_line(shown, why)], len(found), 1
        found += content_findings(shown, text, [hit for hit in hits if not excepted(exceptions, entry.path, hit.type, text[hit.start:hit.end])])
    return [str(f) for f in found], len(found), 0


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def main(argv=None, detectors=None):
    """The `kit` command. The tests pass detectors of their own, which never go into the kit."""
    parser = argparse.ArgumentParser(prog="kit", description="Blocks secrets and personal data before they reach a repository.")
    parser.add_argument("--version", action="version", version=f"kit {__version__}")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("scan", help="check the named files, as they are on disk").add_argument("paths", nargs="+", metavar="path")
    modes.add_parser("commit", help="check what the next commit holds: the index's paths and contents")
    modes.add_parser("install", help="install the kit's three hooks in this repository, never over a hook")
    modes.add_parser("status", help="say whether the kit's three hooks are installed and would run")
    hook = modes.add_parser("hook", help="what each of the kit's hooks runs")
    hook.add_argument("name", choices=install.NAMES)
    hook.add_argument("arguments", nargs="*", help="the hook's own, from Git")
    args = parser.parse_args(argv)
    if args.mode == "install":
        return install.install()
    if args.mode == "status":
        return install.status()
    if args.mode == "hook":
        if args.name in NOT_YET:
            print(f"privacy kit: {args.name}: nothing checked yet: {NOT_YET[args.name]}", file=sys.stderr)
            return 0
        args.mode = "commit"  # the pre-commit hook: the commit mode, with the kit's rules (decision 50)
    detectors = RULES if detectors is None else detectors
    if not detectors:
        print("kit: no rule to check with: a run with no rule is never clean", file=sys.stderr)
        return CONFIG
    try:
        entries, listed = in_index() if args.mode == "commit" else ([on_disk(path) for path in args.paths], list_on_disk())
        exceptions = load(listed)
    except gitindex.NotARepository:
        print("kit: not a Git repository: the commit mode reads the index", file=sys.stderr)
        return CONFIG
    except Malformed as error:
        print(f"kit: {FILE}: {error}", file=sys.stderr)
        return CONFIG
    lines, findings, reviews = [], 0, 0
    with Engine(detectors) as searcher:
        for entry in entries:
            out, found, review = check(entry, searcher, exceptions)
            lines, findings, reviews = lines + out, findings + found, reviews + review
    code = outcome(findings, reviews)
    if code == BLOCKED:
        last = f"blocked: {plural(findings, 'finding')}" + (f"; {plural(reviews, 'file')} in review" if reviews else "")
    elif code == REVIEW:
        last = f"review: {plural(reviews, 'file')}"
    else:
        last = f"clean: {plural(len(entries), 'file')}"
    print("\n".join(lines + [f"kit: {last}"]))
    return code
