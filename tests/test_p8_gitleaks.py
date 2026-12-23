"""The gitleaks side (P8's expectation, D, E and F; decisions 15, 84, 99 and 102): gitleaks run as the owner's notes fix it,
its report checked to carry no value before it is read, read back by case and file, its catch by file and line, the places it
does not read counted apart, decision 84's rule on its side, and the sha256 of what a table measured. The tests never call the
binary: a fake gitleaks, written at run time, records its arguments, its folder and its environment's names, and reports a
finding on each line that holds a trigger word of its plan, built at run time.
"""
import importlib
import json
import random
import re
import string
import sys

import pytest

from caught import caught
from evaluation.masked import MaskedValue

FAKE = '''#!{python}
import json, os, re, sys
from pathlib import Path
here = Path(sys.argv[0])
plan = json.loads(here.with_suffix(".json").read_text())
args = sys.argv[1:]
ignore = next((a.split("=", 1)[1] for a in args if a.startswith("--gitleaks-ignore-path=")), None)
with open(here.with_suffix(".calls"), "a") as handle:
    handle.write(json.dumps({{"args": args, "cwd": os.getcwd(), "cwd_items": os.listdir("."), "env": sorted(os.environ),
                             "ignore_items": os.listdir(ignore) if ignore and os.path.isdir(ignore) else None}}) + "\\n")
if len(here.with_suffix(".calls").read_text().splitlines()) == 1:  # what the plan says of the first run alone (P11's GK1 to GK3)
    plan.update(plan.get("first", {{}}))
scanned = args[-1]
report = next((a.split("=", 1)[1] for a in args if a.startswith("--report-path=")), None)
found, mark = [], "RED" + "ACTED"
for root, _, names in os.walk(scanned):
    for name in sorted(names):
        path = os.path.join(root, name)
        if any(part in plan.get("skip", []) for part in os.path.relpath(path, scanned).split(os.sep)):
            continue
        for number, line in enumerate(open(path, "rb").read().decode("utf-8", "replace").split("\\n"), 1):
            for trigger in plan["triggers"]:
                if trigger in line:
                    found.append({{"RuleID": "fake-rule", "StartLine": number, "EndLine": number + plan.get("span", 0), "File": path,
                                  "Secret": mark, "Match": re.sub(re.escape(trigger) + r"\\S*", mark, line)}})
found += plan.get("extra", [])
if report and not plan.get("no_report"):
    Path(report).write_text(json.dumps(found))
print(plan.get("stderr", ""), end="", file=sys.stderr)
asked = next((int(a.split("=", 1)[1]) for a in args if a.startswith("--exit-code=")), 1)  # its exit for findings, by the flag
sys.exit(plan.get("exit", asked if found else 0))
'''


def module():
    return importlib.import_module("evaluation.gitleaks")


def attempt(call):
    return caught(lambda: (ModuleNotFoundError, AttributeError), call)


def letters(seed, size=10):
    g = random.Random(f"P8:{seed}")
    return "".join(g.choice(string.ascii_lowercase) for _ in range(size))


TRIGGER = letters("trigger", 12)
HIDDEN = "RED" + "ACTED"  # gitleaks' word for a redacted secret, built so that no key holds it quoted


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """The fake's path, and a function that writes its plan; GITLEAKS_ variables set, so that a run that passed them would show."""
    monkeypatch.setenv("GITLEAKS_CONFIG", str(tmp_path / "elsewhere.toml"))
    monkeypatch.setenv("GITLEAKS_CONFIG_TOML", "title = 'x'")
    path = tmp_path / "fake-gitleaks"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(0o755)
    prefix = attempt(lambda: module().CANARY_PREFIX)

    def plan(**fields):
        fields.setdefault("triggers", [TRIGGER, prefix])
        path.with_suffix(".json").write_text(json.dumps(fields))
    plan()
    return path, plan


def calls(path):
    return [json.loads(line) for line in path.with_suffix(".calls").read_text().splitlines()]


def stand(rule, files, line=None, file=0, near=False, place="content", values=()):
    """A case in the planted set's form: its files (path, bytes), and one expected finding at a file and a line, or none."""
    found = [{"types": [rule], "place": place, "file": file, "line": line if place in ("content", "message", "trailer") else None}]
    return {"id": f"{rule}-x", "rule": rule, "near_miss": near, "message": None, "author": None, "committer": None, "tag": None,
            "terms": None, "files": [{"path": MaskedValue("path", p), "data": MaskedValue("data", d)} for p, d in files],
            "values": [MaskedValue("value", v) for v in values],
            "expected": {"without_word": {"outcome": "block", "findings": found} if (line or place != "content") and not near
                         else {"outcome": "pass"}}}


BLOCK = {"outcome": "block", "findings": []}
CLEAN = {"files": [{"path": MaskedValue("path", "a.md"), "data": MaskedValue("data", b"one\n")}], "message": None, "author": None,
         "committer": None, "tag": None, "terms": None}


def measured(fake, cases, kit=None, clean=CLEAN, values=()):
    return attempt(lambda: module().measured(cases, kit or [BLOCK] * len(cases), clean, str(fake[0]),
                                             [MaskedValue("value", v) for v in values]))


def content(at, size=4):
    return "".join(f"{TRIGGER} here\n" if n == at else "one\n" for n in range(1, size + 1)).encode()


def shapes(args, scanned=None):
    """The arguments with their temporary paths written as marks, so that a test compares their form."""
    out = []
    for arg in args:
        arg = re.sub(r"^(--report-path=|--gitleaks-ignore-path=).+$", r"\1<aside>", arg)
        out.append("<scanned>" if arg == scanned else arg)
    return out


def test_gitleaks_gets_the_owner_s_flags(fake):  # GL1
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2)])
    first = calls(fake[0])[0] if isinstance(got, dict) else {"args": [got]}
    config = attempt(lambda: str(module().CONFIG))
    assert (shapes(first["args"][:-1]) + ["<scanned>"],
            first["args"][-1] not in first["args"][1:-1] and "--report-path=" + first["args"][-1] not in first["args"]) == (
        ["dir", f"--config={config}", "--redact=100", "--report-format=json", "--report-path=<aside>",
         "--gitleaks-ignore-path=<aside>", "--no-banner", "--log-level=error", "--exit-code=9", "<scanned>"], True)


def test_gitleaks_runs_from_an_empty_folder_with_no_gitleaks_variable(fake):  # GL2
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2)])
    first = calls(fake[0])[0] if isinstance(got, dict) else {}
    report = next((a.split("=", 1)[1] for a in first.get("args", []) if a.startswith("--report-path=")), "")
    assert (first.get("cwd_items"), first.get("ignore_items"), first.get("cwd") != first.get("args", [None])[-1],
            [name for name in first.get("env", ["missing"]) if name.startswith("GITLEAKS")],
            report.startswith(first.get("args", [""])[-1])) == ([], [], True, [], False)


def verdicts(got):
    return got["cases"] if isinstance(got, dict) else got


def test_a_finding_at_the_expected_line_is_a_catch(fake):  # GL3
    assert verdicts(measured(fake, [stand("token", [("a.txt", content(2))], line=2)])) == [{"verdict": "caught"}]


def test_a_finding_at_another_line_is_elsewhere(fake):  # GL4
    assert verdicts(measured(fake, [stand("token", [("a.txt", content(3))], line=2)])) == [{"verdict": "missed", "elsewhere": 1}]


def test_a_finding_over_several_lines_holds_each_of_them(fake):  # GL5
    fake[1](span=2)
    got = [verdicts(measured(fake, [stand("private_key", [("k.pem", content(3, 6))], line=line)])) for line in (3, 5)]
    assert got == [[{"verdict": "caught"}], [{"verdict": "caught"}]]


def test_a_near_miss_with_a_finding_is_an_alarm(fake):  # GL6
    assert verdicts(measured(fake, [stand("token", [("a.txt", content(2))], near=True)])) == [{"verdict": "alarm", "findings": 1}]


def test_a_finding_in_another_rule_s_case(fake):  # GL7
    assert verdicts(measured(fake, [stand("cpf", [("a.txt", content(2))], line=2)])) == [{"verdict": "another case", "findings": 1}]


def test_a_clean_finding_by_its_position(fake):  # GL8
    clean = {**CLEAN, "files": [{"path": MaskedValue("path", "a.md"), "data": MaskedValue("data", b"one\n")},
                                {"path": MaskedValue("path", "b.md"), "data": MaskedValue("data", content(3))}]}
    got = measured(fake, [], clean=clean)
    assert (got["clean"] if isinstance(got, dict) else got) == [{"file": 1, "line": 3, "rule": "fake-rule"}]


def test_a_place_that_is_no_file_s_content_is_not_read(fake):  # GL9
    cases = [stand("env_file", [(".env", content(1))], place="path"), stand("token", [("a.txt", b"one\n")], place="message")]
    assert verdicts(measured(fake, cases)) == [{"verdict": "not read", "why": "not a file's content"}] * 2


def test_a_file_gitleaks_does_not_read_is_counted_apart(fake):  # GL10, by the probe
    fake[1](skip=["vendor"])
    cases = [stand("token", [("vendor/a.txt", content(2))], line=2), stand("token", [("src/a.txt", content(2))], line=2)]
    assert verdicts(measured(fake, cases)) == [{"verdict": "not read", "why": "its file"}, {"verdict": "caught"}]


def test_a_case_not_measured_leaves_both_sides(fake):  # GL11, decision 84
    cases = [stand("token", [("a.txt", content(2))], line=2)]
    got = measured(fake, cases, kit=[{"outcome": "not_measured", "why": "build: files"}])
    assert verdicts(got) == [{"verdict": "not measured"}]


@pytest.mark.parametrize("plan, why", [({"exit": 2}, "exit 2"), ({"exit": 9, "no_report": True}, "no report"),
                                       ({"exit": 9, "triggers": []}, "exit 9 with no finding")])
def test_a_failure_of_gitleaks_is_its_side_s_alone(fake, plan, why):  # GL12, GL13, GL15
    fake[1](**plan)
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2)])
    assert (got.get("failed") if isinstance(got, dict) else got, got.get("cases") if isinstance(got, dict) else None) == (
        f"failed: {why}", [])


def test_a_finding_whose_file_is_not_read_back(fake, tmp_path):  # GL14
    fake[1](extra=[{"RuleID": "fake-rule", "StartLine": 1, "EndLine": 1, "File": str(tmp_path / "elsewhere.txt"),
                    "Secret": HIDDEN, "Match": HIDDEN}])
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2)])
    assert (got.get("failed") if isinstance(got, dict) else got) == "failed: a finding not read back"


def test_a_clean_run_with_no_finding(fake):  # GL15's first half
    got = measured(fake, [stand("cpf", [("a.txt", b"one\n")], line=1)])
    assert (got.get("failed") if isinstance(got, dict) else got, verdicts(got)) == (None, [{"verdict": "quiet"}])


def test_an_inline_allow_comment_is_counted(fake):  # GL16
    marked = b"one " + b"gitleaks" + b":allow\n" + content(1, 1)
    got = measured(fake, [stand("token", [("a.txt", marked)], line=2)])
    assert (got.get("allow comments") if isinstance(got, dict) else got) == 1


def counts():
    """tools/counts.py as tests/test_counts.py imports it: tools/ on the path, its `freeze` beside it."""
    from pathlib import Path
    tools = str(Path(__file__).resolve().parent.parent / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import counts as tool
    return tool


def test_counts_prints_both_sides_by_rule():  # GL17
    tool = counts()
    built = [stand("token", [("a.txt", b"one\n")], line=1), stand("token", [("b.txt", b"one\n")], line=1),
             stand("env_file", [(".env", b"one\n")], place="path")]
    kit = [{"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 1}]}, {"outcome": "pass"},
           {"outcome": "block", "findings": [{"types": ["env_file"], "place": "path", "file": 0, "line": None}]}]
    side = {"failed": None, "cases": [{"verdict": "missed", "elsewhere": 0}, {"verdict": "caught"},
                                      {"verdict": "not read", "why": "not a file's content"}],
            "clean": [{"file": 2, "line": 4, "rule": "fake-rule"}], "allow comments": 0}
    assert attempt(lambda: tool.gitleaks_lines(built, kit, side)) == [
        "gitleaks, planted token content: 1 of 2 caught; elsewhere 0",
        "kit, planted token content: 1 of 2 as expected",
        "both, planted token content: 2 of 2",
        "gitleaks, not read: not a file's content 1, its file 0",
        "gitleaks, the planted set's near misses: alarms 0; other rules' cases with a finding: 0",
        "gitleaks, a clean hit: file 2, line 4: fake-rule",
        "gitleaks, the clean set: hits 1; inline allow comments: 0"]


def test_gitleaks_without_the_kit_is_refused(capsys):  # GL18
    tool = counts()
    code = caught((SystemExit,), lambda: tool.main(["--gitleaks", "x"]))
    assert (code, "--gitleaks" in capsys.readouterr().err) == ("SystemExit: 2", True)


# E: the value check, on the report's bytes before any field is read

def carried(data, *values):
    return attempt(lambda: module().carries(data, [MaskedValue("value", v) for v in values]))


def test_a_report_with_no_value():  # RV1
    assert carried(json.dumps([{"Secret": HIDDEN}]).encode(), letters("RV1")) == 0


@pytest.mark.parametrize("field", ["Secret", "File"])
def test_a_value_whole_in_a_field(field):  # RV2, RV4
    value = letters(f"RV2{field}")
    assert carried(json.dumps([{field: f"x/{value}/y"}]).encode(), value) == 1


def test_a_run_of_eight_of_a_value_s_core_in_match():  # RV3
    value = letters("RV3", 20)
    assert carried(json.dumps([{"Match": f"key = {value[5:13]}REDACTED"}]).encode(), value) == 1


def test_a_short_value_is_searched_whole():  # RV5
    value = letters("RV5", 7)
    assert (carried(json.dumps([{"Match": value}]).encode(), value), carried(b"[]", value)) == (1, 0)


def test_a_run_of_seven_is_not_a_hit():  # RV6
    value = letters("RV6", 20)
    assert carried(json.dumps([{"Match": value[3:10]}]).encode(), value) == 0


def test_a_url_s_scheme_and_host_are_no_part_of_its_core():  # RV7: the password alone is the core
    scheme, user, password, host = "postgres", letters("RV7u", 6), letters("RV7p", 12), letters("RV7h", 9) + ".example.com"
    value = scheme + "://" + user + ":" + password + "@" + host + ":5432/db"
    shown = json.dumps([{"Match": scheme + "://" + user + ":REDACTED@" + host + ":5432/db"}]).encode()
    leaked = json.dumps([{"Match": "x" + password[2:10] + "x"}]).encode()
    assert (carried(shown, value), carried(leaked, value)) == (0, 1)


def test_a_pem_body_is_its_core():  # RV8
    body, armor = letters("RV8", 40), "-" * 5
    begin, end = armor + "BEGIN RSA PRIVATE" + " KEY" + armor, armor + "END RSA PRIVATE" + " KEY" + armor
    value = begin + "\n" + body + "\n" + end + "\n"
    assert (carried(json.dumps([{"Match": begin}]).encode(), value),
            carried(json.dumps([{"Match": body[10:18]}]).encode(), value)) == (0, 1)


def test_go_s_html_escapes_are_undone():  # RV9
    value = "ab<cd>ef&gh" + letters("RV9", 4)
    assert carried(json.dumps([{"Match": value}]).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").encode(),
                   value) == 1


def test_a_report_carrying_a_value_stops_gitleaks_side(fake):  # RV10
    value = letters("RV10", 16)
    fake[1](extra=[{"RuleID": "fake-rule", "StartLine": 1, "EndLine": 1, "File": "x", "Secret": value, "Match": ""}])
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2, values=[value])], values=[value])
    assert (got.get("failed") if isinstance(got, dict) else got) == "failed: the report carries 1 value"


# F: the same kit, by the sha256 of what a table measured

def copy_of(root):
    for name, data in (("src/privacy_kit/a.py", b"a\n"), ("src/privacy_kit/b.py", b"b\n"), ("evaluation/runner.py", b"r\n"),
                       ("evaluation/reader.py", b"d\n"), ("evaluation/gitleaks.toml", b"c\n"), ("bin/gitleaks", b"g\n")):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(data)
    return root / "bin/gitleaks", root / "evaluation/gitleaks.toml"


def sha_of(root, binary, config):
    tool = counts()
    return attempt(lambda: tool.measured_by(root, binary, config))


def test_the_sha256_of_what_was_measured(tmp_path):  # SK1
    binary, config = copy_of(tmp_path)
    one, two = sha_of(tmp_path, binary, config), sha_of(tmp_path, binary, config)
    assert (bool(re.fullmatch(r"[0-9a-f]{64}", one)), one == two) == (True, True)


@pytest.mark.parametrize("name", ["src/privacy_kit/a.py", "evaluation/runner.py", "evaluation/reader.py", "evaluation/gitleaks.toml",
                                  "bin/gitleaks"])
def test_a_byte_changed_changes_it(tmp_path, name):  # SK2
    binary, config = copy_of(tmp_path)
    before = sha_of(tmp_path, binary, config)
    (tmp_path / name).write_bytes((tmp_path / name).read_bytes() + b"x")
    assert (sha_of(tmp_path, binary, config) != before, len(before)) == (True, 64)


def test_a_file_added_to_the_kit_changes_it(tmp_path):  # SK3
    binary, config = copy_of(tmp_path)
    before = sha_of(tmp_path, binary, config)
    (tmp_path / "src/privacy_kit/c.py").write_bytes(b"c\n")
    assert (sha_of(tmp_path, binary, config) != before, len(before)) == (True, 64)


def test_a_copy_of_a_written_path_is_no_carried_value():  # RV11, decision 109: a path-only finding on a path holding a value
    value = letters("RV11", 11)
    written = "c0/docs/" + value + ".txt"
    path = "/w/" + written
    only_path = json.dumps([{"File": path, "SymlinkFile": "", "Match": path, "Fingerprint": path + ":file-rule:0"}]).encode()
    outside = json.dumps([{"File": path, "Match": "see " + value + " here"}]).encode()
    got = [caught(lambda: (ModuleNotFoundError, AttributeError, TypeError),
                  lambda data=data: module().carries(data, [MaskedValue("value", value)], ["/w/" + written, written]))
           for data in (only_path, outside)]
    assert got == [0, 1]


# One run gives the verdict and the proof that each file was read (the expectation of P11, G; decision 160)

def test_a_run_that_read_nothing_is_never_a_miss(fake):  # GK1: nor a quiet near miss, nor another rule's quiet case, nor a clean file
    fake[1](first={"triggers": [], "exit": 0})
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2), stand("token", [("a.txt", content(2))], near=True), stand("cpf", [("a.txt", b"one\n")], line=1)])
    assert (verdicts(got), got.get("clean not read")) == ([{"verdict": "not read", "why": why} for why in ("its file", "its file, expected quiet", "its file, expected quiet")], [0])


def test_counts_say_what_gitleaks_never_read():  # GK1, in the table: a near miss is no row of the secrets, and the clean set's zero says of how many
    built = [stand("token", [("a.txt", b"one\n")], line=1), stand("token", [("a.txt", b"one\n")], near=True)]
    kit = [{"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 1}]}, {"outcome": "pass"}]
    side = {"failed": None, "cases": [{"verdict": "not read", "why": why} for why in ("its file", "its file, expected quiet")], "clean": [], "clean not read": [0, 3], "allow comments": 0}
    assert counts().gitleaks_lines(built, kit, side) == [
        "gitleaks, planted token content: 0 of 0 caught; elsewhere 0", "kit, planted token content: 1 of 1 as expected", "both, planted token content: 1 of 1",
        "gitleaks, not read: not a file's content 0, its file 1",
        "gitleaks, the planted set's near misses: alarms 0; other rules' cases with a finding: 0",
        "gitleaks, not read where quiet was expected: its file 1",
        "gitleaks, the clean set: hits 0; files not read: 2; inline allow comments: 0"]


def test_the_planted_line_is_no_value_of_the_file_s_last_key():  # GK4: by what gitleaks' generic rule lets stand between an operator and its value
    data = b"one\nkey ="
    written = attempt(lambda: module().with_canary(data, 3, 1))
    assert (written.startswith(data), re.search(rb"[=:][\x60'\"\s=]{0,5}gh", written), written.split(b"\n")[-2]) == (True, None, module().canary(3, 1).encode())


def test_a_finding_that_runs_into_the_planted_line_fails_its_side(fake):  # GK5: neither the file's own nor the proof that it was read
    fake[1](span=2)
    got = measured(fake, [stand("token", [("a.txt", f"one\n{TRIGGER} here".encode())], line=2)])
    assert (got["failed"], got["cases"]) == ("failed: a finding that runs into the planted line", [])


def test_a_run_that_stops_halfway_fails_its_side(fake):  # GK2: with the exit it gives to an error, once some of its findings are written
    fake[1](first={"skip": ["late.txt"], "exit": 1})
    got = measured(fake, [stand("token", [(name, content(2))], line=2) for name in ("a.txt", "late.txt")])
    assert (got["failed"], got["cases"]) == ("failed: exit 1", [])


def test_a_word_on_its_standard_error_fails_its_side(fake):  # GK3: its zero is not a clean set's
    fake[1](first={"triggers": [], "exit": 0, "stderr": "a word"})
    got = measured(fake, [stand("token", [("a.txt", content(2))], line=2)])
    assert (got["failed"], got["cases"]) == ("failed: a word on its standard error", [])


def test_a_tree_with_no_reader_gives_no_sha256(tmp_path):  # SK4 (the expectation of P11, E): an error, never the sha256 of less
    binary, config = copy_of(tmp_path)
    (tmp_path / "evaluation/reader.py").unlink()
    assert caught((FileNotFoundError,), lambda: counts().measured_by(tmp_path, binary, config)).split(":")[0] == "FileNotFoundError"
