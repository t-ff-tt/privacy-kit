"""gitleaks' side on the blind reserve (P9's expectation, D3; decisions 84 and 114): only the measured cases of the four content
rules that have files, each with its needles; a case not measured at the read or at the build, and one whose line its type's
rule cannot read, kept out of the scanned folder and counted on this side alone; P8's verdicts by the same function. The tests
never call the binary: a fake gitleaks, P8's with the scanned files' names recorded, reports a finding on each line that holds
a trigger word, built at run time, its match redacted to the line's end.
"""
import importlib
import json
import os
import random
import string
import sys
import tempfile
import unicodedata

import pytest

from caught import caught
from evaluation.masked import MaskedValue

FAKE = '''#!{python}
import json, os, re, sys
from pathlib import Path
here = Path(sys.argv[0])
plan = json.loads(here.with_suffix(".json").read_text())
args = sys.argv[1:]
scanned = args[-1]
names = sorted(os.path.relpath(os.path.join(r, n), scanned) for r, _, ns in os.walk(scanned) for n in ns)
with open(here.with_suffix(".calls"), "a") as handle:
    handle.write(json.dumps({{"scanned": names}}) + "\\n")
if len(here.with_suffix(".calls").read_text().splitlines()) == 1:  # what the plan says of the first run alone (P11's GK1)
    plan.update(plan.get("first", {{}}))
report = next((a.split("=", 1)[1] for a in args if a.startswith("--report-path=")), None)
found, mark = [], "RED" + "ACTED"
for name in names:
    path = os.path.join(scanned, name)
    for number, line in enumerate(open(path, "rb").read().decode("utf-8", "replace").split("\\n"), 1):
        for trigger in plan["triggers"]:
            if trigger in line:
                found.append({{"RuleID": "fake-rule", "StartLine": number, "EndLine": number, "File": path, "Secret": mark,
                              "Match": re.sub(re.escape(trigger) + r"\\S*", mark, line)}})
Path(report).write_text(json.dumps(found))
asked = next((int(a.split("=", 1)[1]) for a in args if a.startswith("--exit-code=")), 1)  # its exit for findings, by the flag
sys.exit(plan.get("exit", asked if found else 0))
'''
G = random.Random("P9:gitleaks")


def word(size):
    return "".join(G.choice(string.ascii_lowercase) for _ in range(size))


TRIGGER = word(12)


def module():
    return importlib.import_module("evaluation.gitleaks")


@pytest.fixture
def fake(tmp_path):
    path = tmp_path / "fake-gitleaks"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(0o755)
    canary = caught((ModuleNotFoundError, AttributeError), lambda: module().CANARY_PREFIX)
    path.with_suffix(".json").write_text(json.dumps({"triggers": [TRIGGER, canary]}))
    return path


def scanned(fake):
    """The files the first scan read, by the names written under the scanned folder."""
    calls = fake.with_suffix(".calls")
    return json.loads(calls.read_text().splitlines()[0])["scanned"] if calls.exists() else None


def token():
    """Slack's prefix, which the rule reads and the canary's does not share: the fake reports the canary's prefix too."""
    return "xo" + "xb-" + "".join(G.choice(string.ascii_letters + string.digits) for _ in range(30))


def secret(name, rule="token", line=None, text=None, near=False, at=2):
    """A reserve case in the reader's form: one file whose line `at` holds the trigger glued to a value its rule reads."""
    text = text or "one\n" + f"{TRIGGER}:{token()}\n" + "two\n"
    found = [{"types": [rule], "place": "content", "file": 0, "line": line or at}]
    expected = {"outcome": "pass"} if near else {"outcome": "block", "findings": found}
    return {"id": name, "rule": rule, "near_miss": near, "message": None, "author": None, "committer": None, "tag": None,
            "terms": None, "files": [{"path": MaskedValue("path", f"{name}.txt"), "data": MaskedValue("data", text.encode())}],
            "expected": {"without_word": expected, "with_word": expected}}


BLOCK = {"outcome": "block", "findings": []}


def side(fake, cases, kit=None):
    got = caught((ModuleNotFoundError, AttributeError),
                 lambda: module().reserve_measured(cases, kit or [BLOCK] * len(cases), str(fake)))
    return got["cases"] if isinstance(got, dict) else got


def test_a_case_not_measured_at_the_read_or_the_build_stays_out(fake):  # GS1
    cases = [{"id": "r-read", "not_measured": "interface: files"}, secret("r-good"), secret("r-build")]
    kit = [{"outcome": "not_measured", "why": "interface: files"}, BLOCK, {"outcome": "not_measured", "why": "build: files"}]
    assert (side(fake, cases, kit), scanned(fake)) == (
        [{"verdict": "not measured"}, {"verdict": "caught"}, {"verdict": "not measured"}], ["c0/r-good.txt"])


def test_a_case_its_rule_cannot_read_is_not_measured_and_not_scanned(fake):  # GS2
    cases = [secret("r-none", text="one\n" + f"{TRIGGER}:{word(30)}\n"), secret("r-good")]
    assert (side(fake, cases), scanned(fake)) == (
        [{"verdict": "not measured", "why": "value: token"}, {"verdict": "caught"}], ["c0/r-good.txt"])


def test_the_verdicts_are_p8_s(fake):  # GS3
    cases = [secret("r-caught"), secret("r-missed", at=3), secret("r-near", near=True),
             secret("r-quiet", text="one\n", near=True)]
    cases[1]["expected"]["without_word"]["findings"][0]["line"] = 1
    cases[1]["files"][0]["data"] = MaskedValue("data", (f"{token()} first\n" + "one\n" + f"{TRIGGER}:{token()}\n").encode())
    assert side(fake, cases) == [{"verdict": "caught"}, {"verdict": "missed", "elsewhere": 1},
                                 {"verdict": "alarm", "findings": 1}, {"verdict": "quiet"}]


def test_another_rule_s_case_is_not_this_side_s(fake):  # GS4
    cases = [secret("r-cpf", rule="cpf"), secret("r-good")]
    assert (side(fake, cases), scanned(fake)) == ([{"verdict": "not this side"}, {"verdict": "caught"}], ["c0/r-good.txt"])


# The review's fixes (decision 121, R3 and R4; decision 122)

def full_side(fake, cases, kit=None):
    return caught((ModuleNotFoundError, AttributeError, IndexError, OSError),
                  lambda: module().reserve_measured(cases, kit or [BLOCK] * len(cases), str(fake)))


def test_another_type_s_finding_beside_the_secret_does_not_make_it_missed(fake):  # GS5
    case = secret("r-two", text="one\n" + f"{TRIGGER}:{token()}\n" + "two\n" + "three\n")
    case["expected"]["without_word"]["findings"].append({"types": ["cpf"], "place": "content", "file": 0, "line": 4})
    assert side(fake, [case]) == [{"verdict": "caught"}]


def test_a_path_s_finding_beside_the_secret_does_not_make_it_unread(fake):  # GS6
    value = TRIGGER + word(14)
    case = secret("r-env", rule="password_assignment", text="one\n" + "pass" + "word=" + value + "\n")
    case["expected"]["without_word"]["findings"].append({"types": ["env_file"], "place": "path", "file": 0, "line": None})
    assert side(fake, [case]) == [{"verdict": "caught"}]


@pytest.mark.parametrize("outcome, verdict", [("block", {"verdict": "caught"}), ("pass", {"verdict": "alarm", "findings": 1})],
                         ids=["near-block", "near-pass"])
def test_a_near_miss_is_judged_by_its_expected_outcome(fake, outcome, verdict):  # GS7
    case = secret("r-near")
    case["near_miss"] = True
    if outcome == "pass":
        case["expected"]["without_word"] = {"outcome": "pass"}
    assert side(fake, [case]) == [verdict]


def test_the_cases_scanned_with_no_needle_are_counted(fake):  # GS8
    got = full_side(fake, [secret("r-p1", near=True), secret("r-p2", near=True), secret("r-good")])
    assert (got.get("no needle") if isinstance(got, dict) else got) == {"token": 2}


def test_one_case_s_line_past_its_file_s_end_is_its_own(fake):  # GS9
    got = full_side(fake, [secret("r-past", line=9), secret("r-good")])
    assert (got["cases"] if isinstance(got, dict) else got) == [
        {"verdict": "not measured", "why": "case: IndexError"}, {"verdict": "caught"}]


def test_one_case_s_file_the_disk_refuses_is_its_own(fake):  # GS10
    case = secret("r-long")
    case["files"][0]["path"] = MaskedValue("path", "a" * 300 + ".txt")
    got = full_side(fake, [case, secret("r-good")])
    assert (got["cases"] if isinstance(got, dict) else got) == [
        {"verdict": "not measured", "why": "file: OSError"}, {"verdict": "caught"}]


def test_a_secret_expected_only_outside_a_file_s_content_is_not_read(fake):  # GS11
    case = secret("r-message")
    case["expected"]["without_word"]["findings"][0].update({"place": "message", "file": None})
    assert side(fake, [case]) == [{"verdict": "not read", "why": "not a file's content"}]


def twins(first, second, token_first):
    """A token's case whose two files sit under folders spelled `first` and `second` (the pre-mortem's PM-H-01)."""
    case = secret("r-twins")
    found = [{"path": MaskedValue("path", f"{first}/r-twins.txt"), "data": case["files"][0]["data"]},
             {"path": MaskedValue("path", f"{second}/other.txt"), "data": MaskedValue("data", b"plain\n")}]
    case["files"] = found if token_first else found[::-1]
    case["expected"]["without_word"]["findings"][0]["file"] = 0 if token_first else 1
    return case


def merged(first, second):
    """The expected by the disk itself, measured at the test and never supposed, in a temporary folder made as gitleaks' side
    makes its own: whether this disk takes `second` for `first` once `first` exists (this Mac's APFS does, by case and by
    normalization; the CI's Linux disk does not). A disk that merges them makes the case "not measured: file: collision"; one
    that does not keeps both files apart, and the case is read."""
    with tempfile.TemporaryDirectory() as probe:
        os.mkdir(os.path.join(probe, first))
        return os.path.exists(os.path.join(probe, second))


def expected_twins(merges):
    return [{"verdict": "not measured", "why": "file: collision"} if merges else {"verdict": "caught"}, {"verdict": "caught"}]


@pytest.mark.parametrize("token_first", [True, False], ids=["the-token-s-folder-first", "the-silent-file-s-first"])
def test_folders_that_differ_only_in_case_are_the_case_s_own(fake, token_first):  # GS12 (decision 128, PM-H-01)
    got = full_side(fake, [twins("Conf", "conf", token_first), secret("r-good")])
    assert (got["cases"] if isinstance(got, dict) else got) == expected_twins(merged("Conf", "conf"))


def test_folders_that_differ_only_in_normalization_are_the_case_s_own(fake):  # GS13 (decision 128, PM-H-01)
    composed = unicodedata.normalize("NFC", "Cafe\u0301")
    decomposed = unicodedata.normalize("NFD", composed)
    got = full_side(fake, [twins(composed, decomposed, True), secret("r-good")])
    assert (got["cases"] if isinstance(got, dict) else got) == expected_twins(merged(composed, decomposed))


def test_a_run_that_read_nothing_is_never_the_reserve_s_miss(fake):  # GK1 (the expectation of P11, G), on this side
    plan = json.loads(fake.with_suffix(".json").read_text())
    fake.with_suffix(".json").write_text(json.dumps({**plan, "first": {"triggers": [], "exit": 0}}))
    assert side(fake, [secret("r-one"), secret("r-near", near=True)]) == [{"verdict": "not read", "why": why} for why in ("its file", "its file, expected quiet")]
