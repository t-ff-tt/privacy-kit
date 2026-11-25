"""The counts' script (P1; PLAN.md, 2.12): what the two sets hold, by script, with the seed and
the freeze said; only counts, never a value.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

from evaluation import clean, planted

ROOT = Path(__file__).resolve().parent.parent
RUNS = {}


def counts(*args, hash_seed="0"):
    if (args, hash_seed) not in RUNS:
        RUNS[args, hash_seed] = subprocess.run([sys.executable, str(ROOT / "tools" / "counts.py"), *args], cwd=ROOT,
                                               env={**os.environ, "PYTHONHASHSEED": hash_seed}, capture_output=True, text=True)
    return RUNS[args, hash_seed]


def test_counts_print_the_totals():
    done = counts()
    lines = done.stdout.splitlines()
    assert done.returncode == 0 and lines[0] == "seed: 2026"
    assert [line.split(";")[0] for line in lines if line.startswith(("planted:", "clean:"))] == [
        "planted: 191 cases, 7 near misses", "clean: 26 files, 288 traps"]
    for line in ("planted bare_11_digits content md: 9", "planted token message -: 2", "planted identity trailer -: 4",
                 "planted review content bin: 3", "planted env_file path -: 10", "planted private_key content pem: 5",
                 "planted private_key content json: 6", "clean hash content: 50",
                 "clean env_example path: 3", "clean timestamp14_valid content: 11"):
        assert line in lines


def test_counts_never_print_a_value():
    out = counts().stdout
    values = [value.reveal() for case_id in planted.cases() for value in planted.build(case_id)["values"]]
    values += [trap["value"].reveal() for f in clean.files() for trap in f["traps"]]
    assert len(values) == 186 + 288 and out
    assert not [value for value in values if value in out]


def test_counts_name_the_freeze():
    frozen = hashlib.sha256((ROOT / "evaluation" / "frozen.sha256").read_bytes()).hexdigest()
    assert f"the freeze: evaluation/frozen.sha256, sha256 {frozen}; it holds" in counts().stdout.splitlines()


def test_counts_are_the_same_in_two_processes():
    one, two, other = counts(hash_seed="1"), counts(hash_seed="2"), counts("--seed", "7")
    digests = [[line for line in run.stdout.splitlines() if "bytes' sha256" in line] for run in (one, two, other)]
    assert one.stdout == two.stdout and len(digests[0]) == 2
    assert digests[0] != digests[2] and digests[0][0] != digests[2][0] and digests[0][1] != digests[2][1]
    assert [line for line in one.stdout.splitlines() if "sha256" not in line][1:] == [
        line for line in other.stdout.splitlines() if "sha256" not in line][1:]


def test_counts_with_the_kit():  # CT1, the expectation of P4: the kit on both sets, by the runner
    done = counts("--kit")
    assert done.returncode == 0
    assert [line for line in done.stdout.splitlines() if line.startswith("kit")] == [
        "kit, planted env_file path: 10 of 10 as expected", "kit, planted password_assignment content: 12 of 12 as expected",
        "kit, planted private_key content: 16 of 16 as expected", "kit, planted token content: 14 of 14 as expected",
        "kit, planted url_credentials content: 10 of 10 as expected",
        "kit: the planted set's other cases: 129; with a finding of P4's types: 0", "kit: the clean set: 26 files; hits: 0"]
    values = [value.reveal() for case_id in planted.cases() for value in planted.build(case_id)["values"]]
    values += [trap["value"].reveal() for f in clean.files() for trap in f["traps"]]
    assert len(values) == 186 + 288 and not [value for value in values if value in done.stdout]


def test_counts_report_a_miss_and_a_clean_hit():  # CT2, in process: the report's lines from outcomes made by hand
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    case = {"id": "token-01", "rule": "token", "expected": {"without_word": {"outcome": "block", "findings": [
        {"types": ["token"], "place": "content", "file": 0, "line": 2}]}}}
    made = [{"traps": [{"trap": "uuid", "place": "content", "line": 3}]}]
    hit = {"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 3}]}
    assert tool.kit_report([case], [{"outcome": "pass"}], made, hit) == ([
        "kit, not as expected: token-01", "kit, planted token content: 0 of 1 as expected",
        "kit: the planted set's other cases: 0; with a finding of P4's types: 0",
        "kit, a clean hit: file 0, line 3: token; on the trap uuid", "kit: the clean set: 1 file; hits: 1"], 1)
