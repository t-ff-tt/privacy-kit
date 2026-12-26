"""The kit run once, as a process, over many cases' files in the scan mode, its output read back into each case's outcome in the planted set's
form, never printed nor stored: the tests' own, since the evaluation runs every set by the hooks' places (`evaluation/runner.py`, `run_places`),
whose placement of a line and whose check of the summary this uses."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from evaluation.runner import FINDING, INCOHERENT, REVIEW, SRC, RunnerError, coherent, placed

RUN = ("import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit import rules; from privacy_kit.cli import main; "
       "word = {'ships': None, 'with': True, 'without': False}[sys.argv[2]]; "
       "sys.exit(main(['--no-private-terms', 'scan', *sys.argv[3:]], detectors=None if word is None else rules.build(word)))")  # R-09: a flag, always
CASE = re.compile(r"c([0-9]+)/(.*)", re.S)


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
    findings, reviews, read_lines = [[] for _ in cases], [[] for _ in cases], [[] for _ in cases]
    lines = done.stdout.decode("utf-8", "surrogateescape").split("\n")
    summary = lines[-2] if len(lines) >= 2 else None
    for line in lines[:-2]:
        read = REVIEW.fullmatch(line) or FINDING.fullmatch(line)
        where = CASE.fullmatch(read.group("shown")) if read else None
        if where is None or int(where.group(1)) >= len(cases):
            raise RunnerError("a line of the kit's output was not read")
        place = "review" if read.re is REVIEW else int(read.group("line")) if read.group("line") else "path"
        read_lines[int(where.group(1))].append((where.group(2), place, None if read.re is REVIEW else read.group("types")))
    for n, got in enumerate(read_lines):  # the scan mode reads a case's files in its arguments' order, the case's own
        for (_, place, types), index in zip(got, placed([(shown, place) for shown, place, _ in got], [raw for raw, _ in cases[n]], n)):
            if place == "review":
                reviews[n].append(index)
            else:
                findings[n].append({"types": types.split(", "), "place": "path" if place == "path" else "content",
                                    "file": index, "line": None if place == "path" else place})
    if not coherent(done.returncode, summary, sum(map(len, findings)), sum(map(len, reviews))):
        raise RunnerError(INCOHERENT)  # an exit with no coherent summary is never pass, as in the places' run (AF2's item 16)
    return [{"outcome": "block", "findings": found} if found else {"outcome": "review", "files": reviewed} if reviewed
            else {"outcome": "pass"} for found, reviewed in zip(findings, reviews)]
