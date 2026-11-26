"""The `kit` command (PLAN.md, 2.4, 2.5, 2.6 and 2.8).

Three modes: `kit scan <path>...` reads the named files as they are on disk, with the exceptions list and the configuration
of the current folder; `kit commit` reads what the next commit holds, the index's paths and contents, with the index's
exceptions list, configuration and identities list, and checks the author and the committer (P6); and the message mode,
`kit hook commit-msg -- <file>`, reads the message Git gives the hook, by every rule, the terms and the identity trailers
(P6). Every search runs in the engine (2.3), with the kit's rules (`rules.py`) and the owner's private terms (`terms.py`);
a run with no rule is a configuration error, never a clean result. `kit install` and `kit status` handle the hooks (2.9);
`kit hook <name>` is what each hook runs. A Git that fails, or no Git, ends the run with exit 4 and one line, never a path
nor a traceback (PLAN.md, 3).
"""
import argparse
import os
import sys
import tomllib
from dataclasses import dataclass
from typing import Callable

from privacy_kit import __version__, engine, gitindex, identities, install, lists, rules, terms
from privacy_kit.engine import SIZE_LIMIT, Engine, decode
from privacy_kit.exceptions import FILE, Malformed, excepted, index, lifts_review, load
from privacy_kit.findings import BLOCKED, CONFIG, REVIEW, Finding, Lines, content_findings, outcome, redact_path, show

RULES = rules.RULES  # the kit's detectors: the secrets, from P4

# What this version does not bring yet, per hook: fixed here, never taken from RULES at run time,
# so that a list of rules left empty by a failure never lets a hook pass; each mark leaves with the
# step that brings its mode, and a test that the hook then blocks with no rule comes in (decision 50).
NOT_YET = {
    "pre-push": "the push mode comes in P7",
}

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
CONFIGURATION = ".privacy-kit/config.toml"
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"
GIT_MISSING = "kit: Git was not found: install it, or put it on the PATH"
MESSAGE_MISSING = "kit: the message file is missing: the commit-msg hook reads the file Git gives it"
HINT = ("kit: trailer:{}: if that trailer's identity is yours, or the pair of a model you use, add it to "
        ".privacy-kit/identities, as Git records it")
OFF_FLAG = "kit: private terms: off: --no-private-terms"
UNEXPECTED = ("kit: {}: stopped by an unexpected error ({}); nothing passed: run it again, and keep the files as they are if "
              "it stays")  # the root (decision 69): the mode and the error's type, never its message
UNPLACED = "message: review: a trailer Git reads is not one the kit can place; write each trailer as Key: value on a line of its own"


class Stop(Exception):
    """A run that ends before any search, with exit 4 and this line on the standard error."""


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


def list_on_disk(name=FILE):
    """A list of the current folder, read in the scan mode: its bytes, or None if it is missing; unreadable, the run stops
    with the line that names it (R-05; decision 69)."""
    try:
        with open(name, "rb") as handle:
            return handle.read()
    except FileNotFoundError:
        return None
    except OSError:
        raise Stop(f"kit: {name}: unreadable") from None


def required_by(data):
    """Whether the configuration's bytes require the terms list (doubt 18; decision 66): one key, private_terms, with one
    value, "required"; anything else stops the run before any search."""
    if data is None:
        return False
    try:
        found = tomllib.loads(lists.text(data))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError, RecursionError):  # nested past the parser's limit: R-05
        raise Stop(f"kit: {CONFIGURATION}: not TOML") from None
    if set(found) - {"private_terms"}:
        raise Stop(f"kit: {CONFIGURATION}: a key other than private_terms")
    if "private_terms" in found and found["private_terms"] != "required":
        raise Stop(f'kit: {CONFIGURATION}: private_terms can only be "required"')
    return "private_terms" in found


def listed_in(data):
    """The identities list from the index's bytes (decision 67): missing or malformed, the run stops."""
    if data is None:
        raise Stop(identities.MISSING)
    try:
        return identities.parse(data)
    except identities.Malformed as error:
        raise Stop(f"kit: {identities.FILE}: {error}") from None


def terms_of(args, required):
    """The terms' rule, or why there is none: --no-private-terms wins over `required` (the expectation of P6)."""
    if args.no_private_terms:
        return None, OFF_FLAG, None
    return terms.load(args.terms, required)


def repository(mode):
    try:
        return gitindex.toplevel()
    except gitindex.NotARepository:
        raise Stop(f"kit: not a Git repository: the {mode} mode reads the index") from None


def in_index(root):
    """The staged entries, their contents read by blob id."""
    staged = gitindex.staged(root)
    oids = [oid for _, mode, oid in staged if mode != gitindex.SUBMODULE]
    size_of = dict(zip(oids, gitindex.sizes(root, oids)))
    loaded = gitindex.blobs(root, [oid for oid, size in size_of.items() if size is not None and size <= SIZE_LIMIT])
    return [Entry(path, size_of.get(oid), lambda oid=oid: loaded[oid] if oid in loaded else gitindex.blob(root, oid),
                  content=mode != gitindex.SUBMODULE) for path, mode, oid in staged]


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


def check(entry, searcher, exceptions, named):
    """One file's output lines, its number of findings, and 1 if it went to review; `named` is the exceptions' index."""
    hits, why = searcher.search(entry.path, "path", entry.path)
    if why:  # a path not searched is never printed
        what = f"search passed {engine.TIMEOUT:g} s" if why == "time" else "search failed"
        return [f"[a path whose {what}]: review: its path's {what}; rename it"], 0, 1
    hits = [hit for hit in hits if not excepted(named, entry.path, hit.type, entry.path[hit.start:hit.end])]
    shown = show(redact_path(entry.path, hits))
    found = [Finding("path", shown, None, tuple(sorted({hit.type for hit in hits})))] if hits else []
    if entry.content:
        text, hits, why = content_of(entry, searcher)
        if why and why != "unreadable" and lifts_review(exceptions, entry.path, entry.read):
            text, hits, why = "", [], None  # a whole-file exception: the file passes unread
        if why:
            return [str(f) for f in found] + [review_line(shown, why)], len(found), 1
        if identities.is_list(entry.path):  # the list's own lines pass the e-mail rule and the terms (decision 66)
            hits = identities.excepted(hits, identities.spans(text))
        found += content_findings(shown, text, [hit for hit in hits if not excepted(named, entry.path, hit.type, text[hit.start:hit.end])])
    return [str(f) for f in found], len(found), 0


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def main(argv=None, detectors=None):
    """The `kit` command. The tests pass detectors of their own, which never go into the kit."""
    parser = argparse.ArgumentParser(prog="kit", description="Blocks secrets and personal data before they reach a repository.")
    parser.add_argument("--version", action="version", version=f"kit {__version__}")
    listing = parser.add_mutually_exclusive_group()
    listing.add_argument("--terms", metavar="FILE", help=f"read the private terms from FILE, not from {terms.SHOWN}")
    listing.add_argument("--no-private-terms", action="store_true", help="check no private term, and say so")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("scan", help="check the named files, as they are on disk").add_argument("paths", nargs="+", metavar="path")
    modes.add_parser("commit", help="check what the next commit holds: the index's paths and contents, and its identities")
    modes.add_parser("install", help="install the kit's three hooks in this repository, never over a hook")
    modes.add_parser("status", help="say whether the kit's three hooks are installed and would run")
    hook = modes.add_parser("hook", help="what each of the kit's hooks runs")
    hook.add_argument("name", choices=install.NAMES)
    hook.add_argument("arguments", nargs="*", help="the hook's own, from Git")
    args = parser.parse_args(argv)
    try:
        return run(args, detectors)
    except Stop as stop:
        print(stop.args[0], file=sys.stderr)
    except gitindex.GitMissing:
        print(GIT_MISSING, file=sys.stderr)
    except gitindex.GitError as error:
        print(GIT_FAILED.format(error.args[0]), file=sys.stderr)
    except Exception as error:  # the root of the family (decision 69): any error that escapes a mode, one fixed line
        print(UNEXPECTED.format(args.mode, type(error).__name__), file=sys.stderr)
    return CONFIG


def run(args, detectors):
    """The mode the arguments name; an error that escapes it is main's."""
    if args.mode == "install":
        return install.install()
    if args.mode == "status":
        return install.status()
    if args.mode == "hook":
        if args.name in NOT_YET:
            print(f"privacy kit: {args.name}: nothing checked yet: {NOT_YET[args.name]}", file=sys.stderr)
            return 0
        args.mode = "message" if args.name == "commit-msg" else "commit"  # decision 50: each hook's mode
    detectors = RULES if detectors is None else detectors
    if not detectors:
        print("kit: no rule to check with: a run with no rule is never clean", file=sys.stderr)
        return CONFIG
    return message(args, list(detectors)) if args.mode == "message" else files(args, list(detectors))


def files(args, detectors):
    """The scan and commit modes: the files, their paths and contents; in the commit mode, the author and the committer."""
    if args.mode == "commit":
        root = repository("commit")
        entries = in_index(root)  # the staged entries first: a Git that cannot read the index fails at its diff
        listed, configuration = gitindex.indexed(root, FILE), gitindex.indexed(root, CONFIGURATION)
    else:
        root, entries = None, [on_disk(path) for path in args.paths]
        listed, configuration = list_on_disk(), list_on_disk(CONFIGURATION)
    try:
        exceptions = load(listed)
    except Malformed as error:
        raise Stop(f"kit: {FILE}: {error}") from None
    named = index(exceptions)
    required = required_by(configuration)
    people = listed_in(gitindex.indexed(root, identities.FILE)) if root else None
    rule, off, review = terms_of(args, required)
    if off:
        print(off, file=sys.stderr)
    who = [(role, identities.undated(gitindex.identity(root, role))) for role in ("author", "committer")] if root else []
    lines, findings, reviews = ([review], 0, 1) if review else ([], 0, 0)
    with Engine(detectors + ([rule] if rule else [])) as searcher:
        for entry in entries:
            out, found, review_ = check(entry, searcher, exceptions, named)
            lines, findings, reviews = lines + out, findings + found, reviews + review_
    for role, ident in who:  # never printed: only the role (PLAN.md, 2.4)
        if ident not in people:
            lines.append(f"{role}: identity")
            findings += 1
    return summary(lines, findings, reviews, plural(len(entries), "file"))


def message(args, detectors):
    """The message mode (PLAN.md, 2.6): the message by every rule and the terms, and each identity trailer by the list."""
    path = args.arguments[0] if args.arguments else None
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except (OSError, TypeError):
        raise Stop(MESSAGE_MISSING) from None
    root = repository("message")
    required = required_by(gitindex.indexed(root, CONFIGURATION))
    people = listed_in(gitindex.indexed(root, identities.FILE))
    rule, off, review = terms_of(args, required)
    if off:
        print(off, file=sys.stderr)
    lines, reviews = ([review], 1) if review else ([], 0)
    text = decode(data)
    if text is None:
        return summary(lines + ["message: review: binary; write the message as text"], 0, reviews + 1, "the message")
    found, unplaced = identities.trailers(text, gitindex.parsed_trailers(root, text))
    if unplaced:  # a trailer that Git reads and the kit cannot place goes to review, never away (decision 69)
        lines, reviews = lines + [UNPLACED], reviews + 1
    with Engine(detectors + ([rule] if rule else [])) as searcher:
        hits, why = searcher.search(text, "message", "")
    if why:
        return summary(lines + [f"message: review: its search {'passed ' + format(engine.TIMEOUT, 'g') + ' s' if why == 'time' else 'failed'}"],
                       0, reviews + 1, "the message")
    hits = identities.excepted(hits, [span for _, value, span in found if value in people])
    numbers, grouped = Lines(text), {}
    for hit in hits:
        grouped.setdefault(numbers.number(hit.start), set()).add(hit.type)
    off_list = [n for n, value, _ in found if value not in people]
    for n in off_list:
        grouped.setdefault(n, set()).add("identity")
    trailer_lines = {n for n, _, _ in found}
    lines += [f"{'trailer' if n in trailer_lines else 'message'}:{n}: {', '.join(sorted(types))}" for n, types in sorted(grouped.items())]
    for n in off_list:  # the hint names the line, never the identity
        print(HINT.format(n), file=sys.stderr)
    return summary(lines, len(grouped), reviews, "the message")


def summary(lines, findings, reviews, what):
    code = outcome(findings, reviews)
    if code == BLOCKED:
        last = f"blocked: {plural(findings, 'finding')}" + (f"; {plural(reviews, 'file')} in review" if reviews else "")
    elif code == REVIEW:
        last = f"review: {plural(reviews, 'file')}"
    else:
        last = f"clean: {what}"
    print("\n".join(lines + [f"kit: {last}"]))
    return code
