"""The runner (P4; PLAN.md, 2.12 and 4.1): one for the planted, the clean and, in P9, the blind sets.

run() writes each case's files under a folder of its own, runs the kit once, as a process, over all of
them, and reads its output back into each case's outcome, in the planted set's form. The output is never
printed nor stored, since a path may hold a value. match() finds a shown path's file: each [<types>] in
it stands for any characters, and the rest must be the file's path as the kit shows it; a shown path that
matches no file of its case, or more than one, stops the run, never guessed: two paths that print alike,
such as a byte that is not UTF-8 and a character of the same code point, are refused so (P2's reviewer, R-09).
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent / "src")
sys.path.insert(0, SRC)
from privacy_kit.findings import show  # noqa: E402

RUN = ("import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit import rules; from privacy_kit.cli import main; "
       "word = {'ships': None, 'with': True, 'without': False}[sys.argv[2]]; "
       "sys.exit(main(['--no-private-terms', 'scan', *sys.argv[3:]], detectors=None if word is None else rules.build(word)))")  # R-09: a flag, always
TYPES = r"[a-z0-9_]+(?:, [a-z0-9_]+)*"
FINDING = re.compile(rf"(?P<shown>.+?)(?::(?P<line>[1-9][0-9]*)|: in the path): (?P<types>{TYPES})")
REVIEW = re.compile(r"(?P<shown>.+?): review: .*")
BRACKET = re.compile(rf"\[{TYPES}\]")
CASE = re.compile(r"c([0-9]+)/(.*)", re.S)


class RunnerError(Exception):
    """The kit's output could not be read back: why, with a case's index, never a path nor a value."""


def match(shown, raws, case):
    """The index of the one raw path that the shown path stands for."""
    pattern = re.compile(".+?".join(re.escape(part) for part in BRACKET.split(shown)), re.S)
    found = [n for n, raw in enumerate(raws) if pattern.fullmatch(show(raw))]
    if len(found) != 1:
        raise RunnerError(f"case {case}: a shown path matches {len(found)} of its files")
    return found[0]


def run(cases, python=sys.executable, word_required=None):
    """Each case, a list of (raw path, bytes): its outcome, in the planted set's form. With word_required None, the kit
    runs as it ships, as P9 runs it; True or False runs that branch of the context word (the expectation of P5)."""
    branch = {None: "ships", True: "with", False: "without"}[word_required]
    with tempfile.TemporaryDirectory() as work:
        paths = []
        for n, files in enumerate(cases):
            for raw, data in files:
                target = Path(work, f"c{n}", raw)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                paths.append(f"c{n}/{raw}")
        done = subprocess.run([python, "-I", "-c", RUN, SRC, branch, *paths], cwd=work, capture_output=True)  # -I: no PYTHON* variable read
    if done.returncode not in (0, 1, 3):
        raise RunnerError(f"the kit exited {done.returncode}")
    findings, reviews = [[] for _ in cases], [[] for _ in cases]
    for line in done.stdout.decode("utf-8", "surrogateescape").split("\n")[:-2]:
        read = REVIEW.fullmatch(line) or FINDING.fullmatch(line)
        where = CASE.fullmatch(read.group("shown")) if read else None
        if where is None or int(where.group(1)) >= len(cases):
            raise RunnerError("a line of the kit's output was not read")
        n = int(where.group(1))
        index = match(where.group(2), [raw for raw, _ in cases[n]], n)
        if read.re is REVIEW:
            reviews[n].append(index)
        else:
            line_number = int(read.group("line")) if read.group("line") else None
            findings[n].append({"types": read.group("types").split(", "), "place": "content" if line_number else "path",
                                "file": index, "line": line_number})
    return [{"outcome": "block", "findings": found} if found else {"outcome": "review", "files": reviewed} if reviewed
            else {"outcome": "pass"} for found, reviewed in zip(findings, reviews)]


# P6: the runner of the places that are not a file (the expectation of P6, J), the one P9 uses for the blind reserve;
# from P7, the tag's places too (the expectation of P7, I)

PLACES_RUN = ("import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit import rules; from privacy_kit.cli import main; "
              "word = {'ships': None, 'with': True, 'without': False}[sys.argv[2]]; "
              "sys.exit(main(sys.argv[3:], detectors=None if word is None else rules.build(word)))")
IDENTITY_LINE = re.compile(r"(author|committer): (identity)")
MESSAGE_LINE = re.compile(rf"(message|trailer):([1-9][0-9]*): ({TYPES})")
TAG_LINE = re.compile(rf"tag .+?: (?:tagger: identity|(?:message|trailer):(?P<line>[1-9][0-9]*): (?P<types>{TYPES}))")
NAME_LINE = re.compile(rf"(?:ref|tag) .+?: in the name: (?P<types>{TYPES})")


def kit_flags(terms):
    """The terms flag of a case: its own fake list by --terms, or --no-private-terms; always one of the two, so that no run
    of the runner reads the owner's list (the expectation of P6, RN2)."""
    return ["--no-private-terms"] if terms is None else ["--terms", str(terms)]


def kit(python, folder, env, branch, *args, given=None):
    done = subprocess.run([python, "-I", "-c", PLACES_RUN, SRC, branch, *args], cwd=folder, env=env, capture_output=True,
                          input=given)
    if done.returncode not in (0, 1, 3):
        raise RunnerError(f"the kit exited {done.returncode}")
    return done.stdout.decode("utf-8", "surrogateescape").split("\n")[:-2]


def run_places(cases, python=sys.executable, word_required=None):
    """Each case, in the planted set's form: its outcome, by place. Each case is a repository of its own, built by the
    reserve reader's rule (`reader.commit`'s): its files staged; its identities list its own, or the reader's default
    identity's; its author and committer its own, or that default, as Git's environment; its message in a file beside it,
    the reader's default when it has none. The kit runs as the hooks run it, its commit mode and its message mode, with the
    case's own terms list or --no-private-terms; the outputs never printed nor stored."""
    from evaluation import reader
    branch = {None: "ships", True: "with", False: "without"}[word_required]
    outcomes = []
    with tempfile.TemporaryDirectory() as work:
        for n, case in enumerate(cases):
            files = [(entry["path"].reveal(), entry["data"].reveal()) for entry in case["files"]]
            raws = [path for path, _ in files]  # the case's own files: a shown path is matched among them alone
            if reader.IDENTITIES not in {path for path, _ in files}:
                files.append((reader.IDENTITIES, (reader.DEFAULT_IDENTITY + "\n").encode()))
            folder = Path(work, f"c{n}")
            for path, data in files:
                target = folder / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            named = {key: reader.DEFAULT_IDENTITY if case[key] is None else case[key].reveal() for key in ("author", "committer")}
            env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", **reader.person(named["author"], "AUTHOR"),
                       **reader.person(named["committer"], "COMMITTER"))
            for args in (["-c", "init.defaultBranch=main", "init", "-q"], ["add", "--all"]):
                subprocess.run(["git", "-C", str(folder), *args], env=env, capture_output=True, check=True)
            message = Path(work, f"c{n}.message")
            message.write_bytes((reader.DEFAULT_MESSAGE if case["message"] is None else case["message"].reveal()).encode())
            terms = None
            if case["terms"] is not None:
                terms = Path(work, f"c{n}.terms")
                terms.write_bytes(case["terms"].reveal().encode())
            found, reviewed = [], []
            for line in kit(python, folder, env, branch, *kit_flags(terms), "commit"):
                read = IDENTITY_LINE.fullmatch(line)
                if read:
                    found.append({"types": ["identity"], "place": read.group(1), "file": None, "line": None})
                    continue
                read = REVIEW.fullmatch(line) or FINDING.fullmatch(line)
                if read is None:
                    raise RunnerError(f"case {n}: a line of the kit's output was not read")
                index = match(read.group("shown"), raws, n)
                if read.re is REVIEW:
                    reviewed.append(index)
                else:
                    number = int(read.group("line")) if read.group("line") else None
                    found.append({"types": read.group("types").split(", "), "place": "content" if number else "path",
                                  "file": index, "line": number})
            for line in kit(python, folder, env, branch, *kit_flags(terms), "hook", "commit-msg", "--", str(message)):
                read = MESSAGE_LINE.fullmatch(line)
                if read is None:
                    raise RunnerError(f"case {n}: a line of the message mode's output was not read")
                found.append({"types": read.group(3).split(", "), "place": read.group(1), "file": None, "line": int(read.group(2))})
            if case["tag"] is not None:
                found += tag_places(python, branch, case, terms, Path(work, f"t{n}"), n)
            outcomes.append({"outcome": "block", "findings": found} if found else {"outcome": "review", "files": reviewed} if reviewed
                            else {"outcome": "pass"})
    return outcomes


def tag_places(python, branch, case, terms, folder, n):
    """A case's tag, by the push mode, as the hook runs it (the expectation of P7, I): `reader.commit` makes the case's commit
    and its annotated tag (one source); the push mode is given the tag's line and a branch's line whose remote object is the
    commit, so that the commit counts as sent and the tag alone leaves (decision 76: what the remote has comes from the lines).
    The tagger's finding goes to the place `tagger`; a message's or a trailer's line to `tag_message`; a name's to `name`,
    which the reserve's interface does not hold, so it is never dropped and never guessed; any other line stops the run."""
    from evaluation import reader
    reader.commit(case, folder)
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    rev = lambda name: subprocess.run(["git", "-C", str(folder), "rev-parse", name], env=env, capture_output=True,
                                      check=True).stdout.decode().strip()
    commit, name = rev("HEAD"), case["tag"]["name"].reveal()
    given = (f"refs/heads/main {commit} refs/heads/main {commit}\n"
             f"refs/tags/{name} {rev('refs/tags/' + name)} refs/tags/{name} {'0' * len(commit)}\n").encode()
    found = []
    for line in kit(python, folder, env, branch, *kit_flags(terms), "hook", "pre-push", "--", "origin", "origin", given=given):
        read = TAG_LINE.fullmatch(line)
        if read and read.group("types") is None:
            found.append({"types": ["identity"], "place": "tagger", "file": None, "line": None})
        elif read:
            found.append({"types": read.group("types").split(", "), "place": "tag_message", "file": None, "line": int(read.group("line"))})
        elif NAME_LINE.fullmatch(line):
            found.append({"types": NAME_LINE.fullmatch(line).group("types").split(", "), "place": "name", "file": None, "line": None})
        else:
            raise RunnerError(f"case {n}: a line of the push mode's output was not read")
    return found
