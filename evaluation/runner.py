"""The runner (P4; PLAN.md, 2.12 and 4.1): one for the planted, the clean and, in P9, the blind sets.

run() writes each case's files under a folder of its own, runs the kit once, as a process, over all of
them, and reads its output back into each case's outcome, in the planted set's form. The output is never
printed nor stored, since a path may hold a value. match() finds a shown path's file: each [<types>] in
it stands for any characters, and the rest must be the file's path as the kit shows it; a shown path that
matches no file of its case, or more than one, stops the run, never guessed: two paths that print alike,
such as a byte that is not UTF-8 and a character of the same code point, are refused so (P2's reviewer, R-09).
"""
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
       "sys.exit(main(['scan', *sys.argv[3:]], detectors=None if word is None else rules.build(word)))")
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
