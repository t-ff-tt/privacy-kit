"""The `kit` command (PLAN.md, 2.4, 2.5, 2.6 and 2.8).

Three modes: `kit scan <path>...` reads the named files as they are on disk, with the exceptions list and the configuration
of the current folder; `kit commit` reads what the next commit holds, the index's paths and contents, with the index's
exceptions list, configuration and identities list, and checks the author and the committer (P6); and the message mode,
`kit hook commit-msg -- <file>`, reads the message Git gives the hook, by every rule, the terms and the identity trailers
(P6). From P7, the push mode, `kit hook pre-push -- <remote> <location>`, reads what a push sends, from the lines Git gives the
hook, and the whole-repository mode, `kit repository`, every ref's history; both by one judgment of the commits, their files,
messages and identities, the annotated tags and the names, failing closed. Every search runs in the engine (2.3), with the kit's
rules (`rules.py`) and the owner's private terms (`terms.py`); a run with no rule is a configuration error, never a clean result. `kit install` and `kit status` handle the hooks (2.9);
`kit hook <name>` is what each hook runs. A Git that fails, or no Git, ends the run with exit 4 and one line, never a path
nor a traceback (PLAN.md, 3).
"""
import argparse
import io
import os
import re
import stat
import sys
import tomllib
from dataclasses import dataclass
from typing import Callable

import privacy_kit
from privacy_kit import engine, gitindex, identities, install, lists, rules, terms
from privacy_kit.engine import SIZE_LIMIT, Engine, decode, unread
from privacy_kit.exceptions import FILE, Malformed, digest, excepted, index, lifts_review, load, plain
from privacy_kit.findings import BLOCKED, CONFIG, REVIEW, Finding, Lines, content_findings, outcome, redact_path, show

RULES = rules.RULES  # the kit's detectors: the secrets, from P4

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
CAUSES = {"size": "over 1 MiB", "binary": "binary", "time": "its search passed {:g} s", "failed": "its search failed", "unreadable": "unreadable",
          "missing": "not there", "folder": "a folder", "conflict": "in conflict", "pdf": "a PDF, whose own text may be compressed, so that a search does not see it",
          "pointer": "a Git LFS pointer, and not the file it stands for, which the kit did not read"}
WAYS = {"unreadable": "make it readable, or leave it out", "missing": "name a file that is there", "folder": "name the files inside it", "conflict": "resolve it and stage it"}  # no exception lifts these
CONFIGURATION = ".privacy-kit/config.toml"
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"
GIT_MISSING = "kit: Git was not found: install it, or put it on the PATH"
CONFLICT = "kit: {}: in conflict in the index, so there is no version of it to read; resolve it and stage it, then run again"
MESSAGE_MISSING = "kit: the message file is missing: the commit-msg hook reads the file Git gives it"
HINT = ("kit: trailer:{}: if that trailer's identity is yours, or the pair of a model you use, add it to "
        ".privacy-kit/identities, as Git records it")
OFF_FLAG = "kit: private terms: off: --no-private-terms"
UNEXPECTED = ("kit: {}: stopped by an unexpected error ({}); nothing passed: run it again, and keep the files as they are if "
              "it stays")  # the root (decision 69): the mode and the error's type, never its message
UNPLACED = "message: review: a trailer Git reads is not one the kit can place; write each trailer as Key: value on a line of its own"
SHALLOW = "kit: a shallow repository: its history is not all here; fetch it whole (git fetch --unshallow), then run again"
BAD_LINE = "kit: pre-push: a line Git gave the hook is not four fields of refs and objects; run the push again"
GRAFTS = "kit: a grafts file: Git's walk of this repository is not the history a push sends; take .git/info/grafts out, then run again"
REWRITTEN = ("kit: pre-push: Git's configuration rewrites the push's destination for git ls-remote (url.<base>.insteadOf); push "
             "without that setting, then run again")  # decision 79: the destination itself is never printed
WAITING = ("kit: pre-push: waiting for the remote to say what it already has; if a key asks for its touch or its password, it is "
           "for this")  # P13a, A
SILENT = f"kit: pre-push: the remote did not say in {gitindex.WHOLE} s what it already has; push again"
UNANSWERED = "kit: pre-push: what the remote already has could not be learned, so what it may have was read again"
UNFETCHED = ("kit: pre-push: a branch of the remote moved after this clone's last fetch, so commits that came from there were read "
             "again; a git fetch before the push avoids it")  # P13a, C
NAMED = "review: it names a {}, which the kit does not read; point it at a commit"
LONG, READING = 1000, "kit: reading {} and {} before anything else is said"  # past LONG files (decision 185)
BYTES, TAKEN = 256 << 20, "kit: {}: its whole-file exception's sha256: {}"  # what is read, in all, only to say a sha256: past it, how to take it
PUSH_LINE = re.compile(r"(.*) ([0-9a-f]{40}|[0-9a-f]{64}) ([^ ]+) ([0-9a-f]{40}|[0-9a-f]{64})")  # read from the right (decision 79)
PAST = 1000  # the generated history's limit (PLAN.md, 2.3): past it, a push whose remote does not say what it has stops (decision 76)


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
    why: str = "unreadable"  # the cause, when it has no size
    oid: str = ""  # its blob's id, in the index and in the history


def relative(path):
    """A typed path as the rules read it: an absolute one relative to the current folder, so that the folders above a
    file, a home folder among them, never block it by themselves (the expectation of P5, its note of 16:18); a relative one
    without its `./`, as its exception's."""
    if not os.path.isabs(path):
        return plain(path)
    real = os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path))
    return os.path.relpath(real, os.path.realpath(os.getcwd()))


def on_disk(path):
    def read():
        with open(path, "rb") as handle:
            return handle.read()
    size, why = None, "unreadable"
    try:
        there = os.stat(path)
        size, why = there.st_size if stat.S_ISREG(there.st_mode) else None, "folder" if stat.S_ISDIR(there.st_mode) else why
    except OSError as error:
        why = "missing" if lists.absent(path, error) else why
    return Entry(relative(path), size, read, why=why)


def list_on_disk(name=FILE):
    """A list of the current folder, read in the scan mode: its bytes, or None if it is missing; unreadable, the run stops
    with the line that names it (R-05; decision 69)."""
    try:
        return lists.found(name)
    except lists.Unreadable:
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
        raise Stop(f"{install.NOWHERE}: the {mode} mode reads the index") from None


def from_blob(root, loaded, oid):
    """How an entry reads its bytes: from the blobs read together, or by itself when it was too big to be among them."""
    return lambda: loaded[oid] if oid in loaded else gitindex.blob(root, oid)


def in_index(root):
    """The staged entries, their contents read by blob id."""
    staged = gitindex.staged(root)
    oids = [oid for _, mode, oid in staged if mode != gitindex.SUBMODULE and not gitindex.zero(oid)]  # all zeros: in conflict, nothing to ask for
    size_of = dict(zip(oids, gitindex.sizes(root, oids)))
    loaded = gitindex.blobs(root, [oid for oid, size in size_of.items() if size is not None and size <= SIZE_LIMIT])
    return [Entry(path, size_of.get(oid), from_blob(root, loaded, oid),
                  content=mode != gitindex.SUBMODULE, oid=oid, why="conflict" if gitindex.zero(oid) else "unreadable") for path, mode, oid in staged]


def review_line(shown, why):
    return f"{shown}: review: {CAUSES[why].format(engine.TIMEOUT)}; {WAYS.get(why, WAY)}"


def content_of(entry, searcher):
    """The content's text, its hits and the cause of its review, or None: a file in review is not searched, but for one that was
    searched and stands for more than its search saw (`unread`; decision 170), whose hits count too."""
    if entry.size is None:
        return "", [], entry.why
    if entry.size > SIZE_LIMIT:
        return "", [], "size"
    try:
        data = entry.read()
    except OSError:
        return "", [], "unreadable"
    text = decode(data)
    if text is None:
        return "", [], "binary"
    hits, why = searcher.search(text, "content", entry.path)
    return ("", [], why) if why else (text, hits, unread(data, text))


def lifted(path, text, hits, named, own=False, people=None):
    """The hits left once the exceptions of now lift theirs, by one function in every mode (decision 79): the exceptions list's,
    the index's, by path, type and excerpt; and, in the identities list's own text (`own`), its lines whose identity is on the
    list of now, the index's (`people`), every well-formed line in the scan mode, which has no index (decision 66)."""
    if own:
        hits = identities.excepted(hits, identities.spans(text, people))
    return [hit for hit in hits if not excepted(named, path, hit.type, text[hit.start:hit.end])]


def check(entry, searcher, exceptions, named, people=None, held=None):
    """One file's output lines, its number of findings, and 1 if it went to review; `named` is the exceptions' index, `people`
    the identities list of now; `held` takes each file in review that an exception would lift, for `taken`."""
    hits, why = searcher.search(entry.path, "path", entry.path)
    if why:  # a path not searched is never printed
        what = f"search passed {engine.TIMEOUT:g} s" if why == "time" else "search failed"
        return [f"[a path whose {what}]: review: its path's {what}; rename it"], 0, 1
    hits = lifted(entry.path, entry.path, hits, named)
    shown = show(redact_path(entry.path, hits))
    found = [Finding("path", shown, None, tuple(sorted({hit.type for hit in hits})))] if hits else []
    if entry.content:
        text, hits, why = content_of(entry, searcher)
        found += content_findings(shown, text, lifted(entry.path, text, hits, named, identities.is_list(entry.path), people))
        if why and (why in WAYS or not lifts_review(exceptions, entry.path, entry.read)):  # a whole-file exception lifts the review, and never a finding
            if held is not None and why not in WAYS:
                held.append((shown, entry))
            return [str(f) for f in found] + [review_line(shown, why)], len(found), 1
    return [str(f) for f in found], len(found), 0


def taken(held, note=None):
    """What each file in review asks of its exception, once everything else is printed (N-03): its bytes' sha256, each with its commit in the
    history; past BYTES read for this alone, the command that gives it, by the blob's id, which holds no path; and last, the push's own note."""
    if held or note:
        print(end="", flush=True)  # and not sys.stdout's own flush: with the output closed, there is none
    left = BYTES
    for shown, entry in held:
        left -= entry.size if entry.size > SIZE_LIMIT else 0  # the others were read already
        try:
            said = digest(entry.read()) if left >= 0 else None
        except OSError:
            said = None
        way = f"git cat-file blob {entry.oid} | shasum -a 256" if entry.oid else "shasum -a 256, of the file itself"
        print(TAKEN.format(shown, said or way), file=sys.stderr)
    if note:
        print(note, file=sys.stderr)


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def main(argv=None, detectors=None):
    """The `kit` command. The tests pass detectors of their own, which never go into the kit."""
    sys.excepthook = privacy_kit.interrupted
    if isinstance(sys.stdout, io.TextIOWrapper):  # a sign that the terminal's encoding lacks comes out escaped, and no finding is lost with it
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(prog="kit", description="Blocks secrets and personal data before they reach a repository.")
    parser.add_argument("--version", action="version", version=f"kit {privacy_kit.__version__}")
    listing = parser.add_mutually_exclusive_group()
    listing.add_argument("--terms", metavar="FILE", help=f"read the private terms from FILE, not from {terms.SHOWN}")
    listing.add_argument("--no-private-terms", action="store_true", help="check no private term, and say so")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("scan", help="check the named files, as they are on disk").add_argument("paths", nargs="+", metavar="path")
    modes.add_parser("commit", help="check what the next commit holds: the index's paths and contents, and its identities")
    modes.add_parser("install", help="install the kit's three hooks in this repository, never over a hook")
    modes.add_parser("status", help="say whether the kit's three hooks are installed and would run")
    modes.add_parser("repository", help="check the whole repository: every ref's history, each content once, its messages, "
                                        "identities, tags and names; then print the exceptions and the identities lists")
    hook = modes.add_parser("hook", help="what each of the kit's hooks runs")
    hook.add_argument("name", choices=install.NAMES)
    hook.add_argument("--read-list", metavar="FILE", help="the push mode: write the ids of the commits and tags it read to FILE")
    hook.add_argument("arguments", nargs="*", help="the hook's own, from Git")
    args = parser.parse_args(argv)
    try:
        return run(args, detectors)
    except Stop as stop:
        print(stop.args[0], file=sys.stderr)
    except gitindex.GitMissing:
        print(GIT_MISSING, file=sys.stderr)
    except gitindex.NotARepository:  # `kit install` and `kit status`; the other modes say their own
        print(f"{install.NOWHERE}: the kit's hooks live in a repository's hooks folder", file=sys.stderr)
    except gitindex.Conflicted as error:
        print(CONFLICT.format(error.args[0]), file=sys.stderr)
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
    if args.mode == "hook":  # each hook's mode; P7 brings the last, the push's (decision 50: no mark is left)
        args.mode = {"pre-commit": "commit", "commit-msg": "message", "pre-push": "push"}[args.name]
    gitindex.KEPT[0] = args.mode in ("commit", "message")  # the commit's own variables, in its modes alone (decision 79)
    detectors = RULES if detectors is None else detectors
    if not detectors:
        print("kit: no rule to check with: a run with no rule is never clean", file=sys.stderr)
        return CONFIG
    if args.mode in ("push", "repository"):
        return history(args, list(detectors))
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
    held: list[tuple[str, Entry]] = []
    with Engine(detectors + ([rule] if rule else [])) as searcher:
        for entry in entries:
            out, found, review_ = check(entry, searcher, exceptions, named, people, held)
            lines, findings, reviews = lines + out, findings + found, reviews + review_
    for role, ident in who:  # never printed: only the role (PLAN.md, 2.4)
        if ident not in (people or ()):
            lines.append(f"{role}: identity")
            findings += 1
    code = summary(lines, findings, reviews, plural(len(entries), "file"))
    taken(held)
    return code


def message(args, detectors):
    """The message mode (PLAN.md, 2.6): the message by every rule and the terms, and each identity trailer by the list."""
    path = args.arguments[0] if args.arguments else ""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError:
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
        return summary(lines + [BINARY], 0, reviews + 1, "the message")
    with Engine(detectors + ([rule] if rule else [])) as searcher:
        more, findings, in_review, off_list = judged(text, root, people, searcher, making=True)
    for n in off_list:  # the hint names the line, never the identity
        print(HINT.format(n), file=sys.stderr)
    return summary(lines + more, findings, reviews + in_review, "the message")


BINARY = "message: review: binary; write the message as text"


def identity_trailers(text, root, making, tag):
    """The identity trailers of a message by each reading of it, joined, so that no reading takes away what another finds: with
    no configuration (decision 79); of a message being made, with its comment character too, since the file that Git gives the
    hook still holds the lines Git takes out after it (P13a, E); of a tag's, up to its signature too, where Git ends its
    trailers (P13a, F). What the rules search is never cut."""
    if not identities.keyed(text):
        return [], 0
    readings = [(text,)] + [(text, comment) for comment in (gitindex.comments(root, text) if making else [])]
    if tag and identities.unsigned(text) != text:
        readings.append((identities.unsigned(text),))
    read = [identities.trailers(reading[0], gitindex.parsed_trailers(root, *reading)) for reading in readings]
    return sorted({trailer for found, _ in read for trailer in found}), sum(unplaced for _, unplaced in read)


def judged(text, root, people, searcher, making=False, tag=False):
    """One judgment of a message, the message mode's, a commit's and a tag's (P7, B): its lines, its findings, its places in
    review and the lines of its trailers off the list. Every rule and the terms; each identity trailer by the list; a trailer
    Git reads and the kit cannot place, and a search that fails or passes its limit, to review (decision 69)."""
    lines, reviews = [], 0
    found, unplaced = identity_trailers(text, root, making, tag)
    if unplaced:  # a trailer that Git reads and the kit cannot place goes to review, never away (decision 69)
        lines, reviews = [UNPLACED], 1
    hits, why = searcher.search(text, "message", "")
    if why:
        return lines + [f"message: review: its search {'passed ' + format(engine.TIMEOUT, 'g') + ' s' if why == 'time' else 'failed'}"], 0, reviews + 1, []
    hits = identities.excepted(hits, [span for _, value, span in found if value in people])
    numbers = Lines(text)
    grouped: dict[int, set[str]] = {}
    for hit in hits:
        grouped.setdefault(numbers.number(hit.start), set()).add(hit.type)
    off_list = [n for n, value, _ in found if value not in people]
    for n in off_list:
        grouped.setdefault(n, set()).add("identity")
    trailer_lines = {n for n, _, _ in found}
    lines += [f"{'trailer' if n in trailer_lines else 'message'}:{n}: {', '.join(sorted(types))}" for n, types in sorted(grouped.items())]
    return lines, len(grouped), reviews, off_list


def short(ref):
    """A ref's name as it is read and shown: a branch's, a tag's or a remote-tracking ref's after its prefix, any other's after
    `refs/` (decision 72)."""
    for prefix in ("refs/heads/", "refs/tags/", "refs/remotes/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref[len("refs/"):] if ref.startswith("refs/") else ref


def peeled(root, oid, kind, tags):
    """An object followed through its annotated tags, a tag of a tag included, to what they name: (that object, its type);
    each tag's bytes kept in `tags`, by its id."""
    while kind == "tag":
        data = tags[oid] if oid in tags else gitindex.objects(root, [oid])[oid]
        tags[oid] = data
        head, _ = gitindex.headers(data)
        oid, kind = head.get("object", ""), head.get("type", "")
    return oid, kind


def behind(root, remote, listed, tips, held):
    """Of the branches this clone follows that have moved there since its last fetch, when what they were would shorten the reading:
    what a partial clone's Git brings of them, and the line on `git fetch` when some are still missing, or None. It serves the
    reading's length and that line alone, so an object of theirs that is damaged here refuses nothing."""
    try:
        old, have = {f"refs/heads/{name}": oid for name, oid in gitindex.tracked(root, remote).items()}, set(held)
        moved = [(oid, old[ref]) for oid, ref in listed if ref in old and oid not in have]  # in pairs, since two may meet there at one commit
        shorter = lambda got: moved and gitindex.count(root, tips, held + got + [was for oid, was in moved if oid not in got]) < gitindex.count(root, tips, held + got)
        if not shorter([]):
            return [], None
        brought = gitindex.present(root, [oid for oid, _ in moved])
        return brought, UNFETCHED if shorter(brought) else None
    except gitindex.GitError:
        return [], None


def asked(root, arguments, tips, sent, new):
    """What the push's destination has besides `sent`, asked of it at that moment (decision 169): the objects its refs name that
    this clone holds; and the line that says why the whole history, or a part of it, was read again, or None. A remote that
    fails or keeps quiet, or a destination that Git would rewrite, leaves things as they were: the whole history read, and a
    stop past PAST commits when a ref is `new` (decision 76)."""
    remote, destination = arguments[0] if arguments else "", (arguments or [""])[-1]  # as Git gives it, after its own rewriting (decision 79)
    try:
        listed = gitindex.remote_objects(root, destination, lambda: print(WAITING, file=sys.stderr, flush=True))
        held = gitindex.here(root, [oid for oid, _ in listed])
        brought, note = behind(root, remote, listed, tips, sent + held)
        held += brought
        if gitindex.count(root, tips, sent + held) > PAST:  # and, as before, every other (decision 76)
            held += gitindex.present(root, [oid for oid, _ in listed])
        if note and gitindex.count(root, tips, sent + held) > PAST:  # a long reading: said before it too, while there is time to stop it
            print(note, file=sys.stderr, flush=True)
        return held, note
    except (gitindex.GitError, gitindex.Rewritten, gitindex.Silent) as error:
        if not new or gitindex.count(root, tips, sent) <= PAST:
            return [], UNANSWERED
        if isinstance(error, gitindex.GitError):
            raise
        raise Stop(REWRITTEN if isinstance(error, gitindex.Rewritten) else SILENT) from None


def pushed(root, args, tags):
    """The push mode's reading (PLAN.md, 2.6 and 2.8; decisions 72, 76 and 169): each line Git gives the hook that is not a
    deletion, its local object and the name it pushes to; what the remote has comes from the lines alone, each the remote's of
    that moment, and, for a ref it does not have or whose object this clone lacks, from the remote asked: never from the
    remote-tracking refs, which may be stale. The commits' tips and what they leave out, the names, the refs that name no
    commit, and what to say of the reading at its end, or None."""
    updates = []
    for raw in gitindex.lines_of(sys.stdin.buffer.read()):
        raw = raw.decode("utf-8", "surrogateescape")
        if not raw:
            continue
        found = PUSH_LINE.fullmatch(raw)
        if found is None:
            raise Stop(BAD_LINE)
        _, local, remote_ref, remote = found.groups()
        if not gitindex.zero(local):  # a deletion: nothing leaves, and its name is never read (decision 72, (b))
            updates.append((local, short(remote_ref), remote))
    kinds = gitindex.kinds(root, [local for local, _, _ in updates])
    tips, names, unread = [], [("ref", name) for _, name, _ in updates], []
    for local, name, _ in updates:
        oid, kind = peeled(root, local, kinds[local], tags)
        if kind == "commit":
            tips.append(oid)
        else:
            unread.append((name, kind))
    there = [remote for _, _, remote in updates if not gitindex.zero(remote)]
    sent, note = gitindex.present(root, there), None
    if len(there) < len(updates) or len(sent) < len(there):
        more, note = asked(root, args.arguments, tips, sent, len(there) < len(updates))
        sent += more
    return tips, sent, names, unread, note


def every_ref(root, tags):
    """The whole-repository mode's reading: every ref and a detached HEAD, every ref's name (decision 72)."""
    tips, names, unread = [], [], []
    for oid, kind, name in gitindex.refs(root):
        shown = short(name) if name is not None else "HEAD"
        if name is not None:
            names.append(("ref", shown))
        oid, kind = peeled(root, oid, kind, tags)
        if kind == "commit":
            tips.append(oid)
        else:
            unread.append((shown, kind))
    return tips, [], names, unread, None


def history(args, detectors):
    """The push and whole-repository modes (P7): the commits that leave, or every ref's, each (path, blob) pair searched once
    and each blob read once; each commit's message, author and committer; each annotated tag's tagger, message and name; each
    name; by one engine, with the index's lists. The whole-repository mode prints the exceptions and the identities lists whole
    (PLAN.md, 2.7). A shallow repository is refused, since its history is not all there."""
    whole = args.mode == "repository"
    root = repository("whole-repository" if whole else "push")
    if gitindex.shallow(root):
        raise Stop(SHALLOW)
    if gitindex.grafted(root):
        raise Stop(GRAFTS)
    tags: dict[str, bytes] = {}
    tips, sent, names, unread, note = every_ref(root, tags) if whole else pushed(root, args, tags)
    listed, configuration = gitindex.indexed(root, FILE), gitindex.indexed(root, CONFIGURATION)
    try:
        exceptions = load(listed)
    except Malformed as error:
        raise Stop(f"kit: {FILE}: {error}") from None
    named = index(exceptions)
    required = required_by(configuration)
    people_data = gitindex.indexed(root, identities.FILE)
    people = listed_in(people_data)
    rule, off, review = terms_of(args, required)
    if off:
        print(off, file=sys.stderr)
    walked = gitindex.commits(root, tips, sent)
    brought, seen = [], set()
    for commit, path, mode, oid in gitindex.pairs(root, walked):  # each pair once, by the oldest commit that brought it
        if (path, oid) not in seen:
            seen.add((path, oid))
            brought.append((commit, path, mode, oid))
    if len(brought) > LONG:
        print(READING.format(plural(len(walked), "commit"), plural(len(brought), "file")), file=sys.stderr, flush=True)
    blobs = sorted({oid for _, _, mode, oid in brought if mode != gitindex.SUBMODULE})
    size_of = dict(zip(blobs, gitindex.sizes(root, blobs)))
    loaded = gitindex.blobs(root, [oid for oid, size in size_of.items() if size is not None and size <= SIZE_LIMIT])
    messages = gitindex.objects(root, walked)
    names += [("tag", gitindex.headers(data)[0].get("tag", "")) for data in tags.values()]
    first: dict[str, str] = {}
    for role, name in names:  # each name once, by its first role
        first.setdefault(name, role)
    distinct = list(first.items())
    lines, findings, reviews = ([review], 0, 1) if review else ([], 0, 0)
    shown, said = {}, []
    held: list[tuple[str, Entry]] = []
    with Engine(detectors + ([rule] if rule else [])) as searcher:
        for name, role in distinct:
            hits, why = searcher.search(name, "path", name)
            if why:
                shown[name] = "[a name not searched]"
                said.append(f"{role} {shown[name]}: review: its search {'passed ' + format(engine.TIMEOUT, 'g') + ' s' if why == 'time' else 'failed'}; rename it")
                reviews += 1
                continue
            shown[name] = show(redact_path(name, hits))
            if hits:
                said.append(f"{role} {shown[name]}: in the name: {', '.join(sorted({hit.type for hit in hits}))}")
                findings += 1
        for commit, path, mode, oid in brought:
            entry = Entry(path, size_of.get(oid), from_blob(root, loaded, oid),
                          content=mode != gitindex.SUBMODULE, oid=oid)
            its: list[tuple[str, Entry]] = []
            out, found, in_review = check(entry, searcher, exceptions, named, people, its)
            held += [(f"{commit[:12]} {place}", one) for place, one in its]
            lines, findings, reviews = lines + [f"{commit[:12]} {line}" for line in out], findings + found, reviews + in_review
        for commit in walked:
            head, data = gitindex.headers(messages[commit])
            out, found, in_review = one_message(data, root, people, searcher)
            lines, findings, reviews = lines + [f"{commit[:12]} {line}" for line in out], findings + found, reviews + in_review
            for role in ("author", "committer"):  # never printed: only the role (PLAN.md, 2.4)
                if identities.undated(head.get(role, "")) not in people:
                    lines.append(f"{commit[:12]} {role}: identity")
                    findings += 1
        for data in tags.values():
            head, message_data = gitindex.headers(data)
            where = f"tag {shown.get(head.get('tag', ''), '[a name not searched]')}"
            out, found, in_review = one_message(message_data, root, people, searcher, tag=True)
            lines, findings, reviews = lines + [f"{where}: {line}" for line in out], findings + found, reviews + in_review
            if identities.undated(head.get("tagger", "")) not in people:
                lines.append(f"{where}: tagger: identity")
                findings += 1
        printed = [f"kit: exception: {hidden(searcher, e['path'], 'path')}: {hidden(searcher, e['type'], 'message')}: {e['sha256']}: "
                   f"{hidden(searcher, e['reason'], 'message')}" for e in exceptions] if whole else []
    lines += said + [f"ref {shown.get(name, show(name))}: {NAMED.format(kind)}" for name, kind in unread]
    reviews += len(unread)
    if getattr(args, "read_list", None):
        with open(args.read_list, "w") as handle:
            handle.write("".join(f"{oid}\n" for oid in walked + list(tags)))
    if whole:
        lines += [f"kit: exceptions: {len(exceptions)}"] + printed
        order = identities.in_order(people_data)
        lines += [f"kit: identities: {len(order)}"] + [f"kit: identity: {show(line)}" for line in order]
    code = told(lines, findings, reviews, (len(walked), len(brought), len(tags), len(distinct)))
    taken(held, note)
    return code


def hidden(searcher, text, place):
    """A field of an exception as the list is printed: what the rules and the terms find in it hidden, as in a path (PLAN.md, 2.7); and one whose
    search did not end, never shown."""
    hits, why = searcher.search(text, place, text if place == "path" else "")
    return "[not searched]" if why else show(redact_path(text, hits))


def one_message(data, root, people, searcher, tag=False):
    """A commit's or a tag's message, from its object's bytes: its lines, findings and places in review."""
    text = decode(data)
    if text is None:
        return [BINARY], 0, 1
    return judged(text, root, people, searcher, tag=tag)[:3]


def told(lines, findings, reviews, counts):
    """The push and whole-repository modes' summary, last: what was read when clean; a place in review is a file, a message
    or a ref."""
    code = outcome(findings, reviews)
    if code == BLOCKED:
        last = f"blocked: {plural(findings, 'finding')}" + (f"; {plural(reviews, 'place')} in review" if reviews else "")
    elif code == REVIEW:
        last = f"review: {plural(reviews, 'place')}"
    else:
        last = "clean: " + ", ".join(plural(n, word) for n, word in zip(counts, ("commit", "file", "tag", "name")))
    print("\n".join(lines + [f"kit: {last}"]))
    return code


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
