"""AF2: item 18 (decision 94) and the instrument's items from AF's close (6, 7, 8, 9, 11, 12, 14, 15 and 17): the guard against
a warning's test-name line, the clock read by pytest's own collection, the unmutated suite past its limit, the group's end after
the child's, the tree still by construction, the clock's confirmation inside the one judgement, a death counted only when its
case passes alone and unmutated, the watched handlers by one function, the form check's four folders by rule, and the door's
note with builtins alone.

The cases run tools/mutants.py and tools/broad_except.py on stand-in projects, AF's own (tests/test_af_instrument.py) with
the cases these items need, each list holding only the mutants a case names; none holds a value.
"""
import importlib
import json
import os
import subprocess
import sys

import pytest

from caught import caught
from ready import ready_first
from test_af_instrument import CLI, FILES, GIT, MUTANTS, ROOT, TESTS

EXTRA_TESTS = '''

@pytest.mark.parametrize("text", ["g"], ids=["a.py:1: X"])
def test_a_label_by_id(text):
    __import__("warnings").warn("a warning of the case")
    assert label(text) == text.upper()


class TestClock:
    @pytest.mark.clock
    def test_in_time_in_a_class(self):
        start = time.monotonic()
        work()
        assert time.monotonic() - start < 0.5


@pytest.mark.clock()
def test_in_time_by_a_call():
    start = time.monotonic()
    work()
    assert time.monotonic() - start < 0.5


def test_in_time_unmarked():
    start = time.monotonic()
    work()
    assert time.monotonic() - start < 0.5


STATE = {}


def test_sets_state():
    STATE["n"] = 1
    assert label("s") == "S"


def test_needs_state():
    assert STATE.get("n") == 1


def test_deep_measured():
    from evaluation.sub.deep import measured as deep
    assert deep("3") == {"outcome": "pass", "n": 3}
'''
DEEP = '''def measured(value):
    try:
        return {"outcome": "pass", "n": int(value)}
    except Exception:
        return {"outcome": "not_measured"}
'''
SLOW_OLD = "    time.sleep(1.0 if os.path.exists(SLOW) else 0.0)\n"
SLOW_NEW = "    open(SLOW, 'w').close()\n    time.sleep(1.0)\n"
MORE = {  # id: (its case, its file, old, new, declared)
    "warns-by-id": ("test_a_label_by_id", "src/privacy_kit/personal.py", "text.upper()", "text.lower()", None),
    "slow-in-a-class": ("TestClock::test_in_time_in_a_class", "src/privacy_kit/slow.py", SLOW_OLD, SLOW_NEW, None),
    "slow-by-a-call": ("test_in_time_by_a_call", "src/privacy_kit/slow.py", SLOW_OLD, SLOW_NEW, None),
    "slow-unmarked": ("test_in_time_unmarked", "src/privacy_kit/slow.py", SLOW_OLD, SLOW_NEW, None),
    "slow-declared": ("test_in_time", "src/privacy_kit/slow.py", SLOW_OLD,
                      "    open(SLOW, 'w').close()\n    raise KeyError('slow')\n", ["KeyError at src/privacy_kit/slow.py"]),
    "needs-nothing": ("test_needs_state", "src/privacy_kit/personal.py", "return text.upper()", "return text.upper()  # the same",
                      None),
    "deep-crash": ("test_deep_measured", "evaluation/sub/deep.py", '"n": int(value)}', '"n": int(value[5])}', None),
}


def stand_in(folder, chosen, extra_files=None):
    """AF's stand-in project with this file's cases, its list holding only the chosen mutants."""
    subprocess.run([*GIT, "init", "-q", str(folder)], check=True)
    files = {**FILES, "test_kit.py": TESTS + EXTRA_TESTS, "evaluation/sub/__init__.py": "", "evaluation/sub/deep.py": DEEP,
             **(extra_files or {})}
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    table = {**MUTANTS, **MORE}
    listed = []
    for name in chosen:
        case, file, old, new, declared = table[name]
        entry = {"id": name, "kills": f"test_kit.py::{case}", "file": file, "old": old, "new": new}
        listed.append({**entry, "declared": declared} if declared else entry)
    (folder / "mutants.json").write_text(json.dumps(listed))
    return folder


def mutants(project, *args):
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "mutants.py"), "--root", str(project), "--list",
                           str(project / "mutants.json"), *args], cwd=project, capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines()


def instrument():
    return importlib.import_module("tools.mutants")


# item 18 (decision 94): a parameter's id shaped as a crash line, printed at a line's start in the warnings' section


def test_a_warning_s_test_name_is_no_failure_line(tmp_path):  # WN1
    project = stand_in(tmp_path / "p", ["warns-by-id"])
    assert mutants(project, "--only", "warns-by-id") == (0, ["warns-by-id: killed", "mutants: 1; killed by their case: 1"])


# item 6: the clock read by pytest's own collection


def test_a_clock_s_test_in_a_class_is_confirmed(tmp_path):  # CK1
    project = stand_in(tmp_path / "p", ["slow-in-a-class"])
    assert mutants(project, "--only", "slow-in-a-class") == (1, [
        "slow-in-a-class: error (the clock)", "mutants: 1; killed by their case: 0"])


def test_a_clock_s_mark_written_as_a_call_is_confirmed(tmp_path):  # CK2
    project = stand_in(tmp_path / "p", ["slow-by-a-call"])
    assert mutants(project, "--only", "slow-by-a-call") == (1, [
        "slow-by-a-call: error (the clock)", "mutants: 1; killed by their case: 0"])


def test_a_test_with_no_mark_is_not_confirmed(tmp_path):  # CK3
    project = stand_in(tmp_path / "p", ["slow-unmarked"])
    assert mutants(project, "--only", "slow-unmarked") == (0, ["slow-unmarked: killed", "mutants: 1; killed by their case: 1"])


# item 7: the unmutated suite past its limit, said as such


def test_the_unmutated_suite_past_its_limit_is_said_as_such(tmp_path):  # SL1
    project = stand_in(tmp_path / "p", ["ordinary"])
    assert mutants(project, "--suite-limit", "0.01", "--only", "ordinary") == (1, [
        "the suite ran past its limit unmutated: no mutant can be judged"])


# item 8: the group's end, after the child's own end


def ending(error):
    """os.killpg as it goes on macOS when the group's leader alone is left, ended and not reaped: the group ended, then the
    error raised."""
    real = os.killpg

    def kill(pid, sig):
        real(pid, sig)
        raise error(1, "the group's end")
    return kill


SLEEPER = "#!/bin/sh\necho $$ > \"$(dirname \"$0\")/pid\"\nsleep 30\n"  # its own id written first, so that its end can be checked


def ended(pid_file):
    """Whether the stand-in's process was started and is gone: its id written, and no such process left."""
    if not pid_file.is_file():
        return "never started"
    try:
        os.kill(int(pid_file.read_text()), 0)
    except ProcessLookupError:
        return "gone"
    return "still running"


@pytest.mark.parametrize("error", [PermissionError, ProcessLookupError])
def test_the_runner_s_call_past_its_limit_survives_the_group_s_end(tmp_path, monkeypatch, error):  # KG1, KG3
    from evaluation import runner
    python = tmp_path / "sleeper"
    python.write_text(SLEEPER)
    python.chmod(0o755)
    monkeypatch.setattr(os, "killpg", ending(error))
    ready_first(monkeypatch, runner, tmp_path / "pid")  # the limit from the sleeper's own word (decision 108)
    got = caught((PermissionError, ProcessLookupError),
                 lambda: runner.kit(str(python), str(tmp_path), dict(os.environ), "ships", "commit", limit=0.3))
    assert (got, ended(tmp_path / "pid")) == (None, "gone")


@pytest.mark.parametrize("error", [PermissionError, ProcessLookupError])
def test_the_instrument_s_run_past_its_limit_survives_the_group_s_end(tmp_path, monkeypatch, error):  # KG2, KG3
    tool = instrument()
    monkeypatch.setattr(os, "killpg", ending(error))
    got = caught((PermissionError, ProcessLookupError),
                 lambda: tool.limited(["sh", "-c", "sleep 30"], str(tmp_path), dict(os.environ), 0.3))
    assert got == (None, "")


# item 9: the tree still by construction, each verdict written as it comes


class Halt(Exception):
    """The run stopped from outside, after its first verdict."""


def test_the_root_edited_during_the_run_reaches_no_copy(tmp_path, monkeypatch, capsys):  # TS1
    project = stand_in(tmp_path / "p", ["ordinary", "labels-lower"])
    tool = instrument()
    real, calls = tool.verdict, []

    def edited_after_the_first(root, mutant, *args, **kwargs):
        calls.append(mutant["id"])
        if len(calls) == 2:
            personal = project / "src" / "privacy_kit" / "personal.py"
            personal.write_text(personal.read_text().replace("text.upper()", "text.upper( )"))
        return real(root, mutant, *args, **kwargs)
    monkeypatch.setattr(tool, "verdict", edited_after_the_first)
    code = tool.main(["--root", str(project), "--list", str(project / "mutants.json")])
    assert (code, capsys.readouterr().out.splitlines()) == (0, [
        "ordinary: killed", "labels-lower: killed", "mutants: 2; killed by their case: 2"])


def test_each_verdict_is_written_as_it_comes(tmp_path, monkeypatch, capsys):  # TS2
    project = stand_in(tmp_path / "p", ["ordinary", "labels-lower"])
    tool = instrument()
    real, calls = tool.verdict, []

    def halted_at_the_second(root, mutant, *args, **kwargs):
        calls.append(mutant["id"])
        if len(calls) == 2:
            raise Halt("stopped from outside")
        return real(root, mutant, *args, **kwargs)
    monkeypatch.setattr(tool, "verdict", halted_at_the_second)
    got = caught((Halt,), lambda: tool.main(["--root", str(project), "--list", str(project / "mutants.json")]))
    assert (got, capsys.readouterr().out.splitlines()) == ("Halt: stopped from outside", ["ordinary: killed"])


def test_the_still_copy_holds_the_kit_s_files_alone(tmp_path):  # TS3
    project = stand_in(tmp_path / "p", ["ordinary"], {
        ".gitignore": "ignored.txt\n", "ignored.txt": "not the kit's\n",
        "test_ignored.py": "from pathlib import Path\n\n\ndef test_no_ignored_file():\n"
                           "    assert not (Path(__file__).parent / 'ignored.txt').exists()\n"})
    assert mutants(project, "--only", "ordinary") == (0, ["ordinary: killed", "mutants: 1; killed by their case: 1"])


# item 11: the clock's confirmation inside the one judgement


def test_reasons_confirms_the_clock_at_a_declared_fall(tmp_path):  # CC1
    project = stand_in(tmp_path / "p", ["slow-declared"])
    assert mutants(project, "--reasons", "--only", "slow-declared") == (1, [
        "slow-declared: not at its own assertion (the clock)", "mutants: 1; each at an assertion of its own case: 0"])


def test_the_verdict_confirms_the_clock_at_a_declared_fall(tmp_path):  # CC2
    project = stand_in(tmp_path / "p", ["slow-declared"])
    assert mutants(project, "--only", "slow-declared") == (1, ["slow-declared: error (the clock)", "mutants: 1; killed by their case: 0"])


# item 12: a death counts only when the same case, alone and unmutated, passes


def test_a_case_that_fails_alone_unmutated_kills_nothing(tmp_path):  # UB1
    project = stand_in(tmp_path / "p", ["needs-nothing"])
    assert mutants(project, "--only", "needs-nothing") == (1, [
        "needs-nothing: error (its case fails unmutated, alone)", "mutants: 1; killed by their case: 0"])


def test_reasons_says_the_case_fails_alone_unmutated(tmp_path):  # UB2
    project = stand_in(tmp_path / "p", ["needs-nothing"])
    assert mutants(project, "--reasons", "--only", "needs-nothing") == (1, [
        "needs-nothing: not at its own assertion (its case fails unmutated, alone)",
        "mutants: 1; each at an assertion of its own case: 0"])


def test_an_ordinary_mutant_s_unmutated_run_passes(tmp_path):  # UB3
    project = stand_in(tmp_path / "p", ["ordinary"])
    assert mutants(project, "--only", "ordinary") == (0, ["ordinary: killed", "mutants: 1; killed by their case: 1"])


# item 14: the watched handlers, by one function, each a handler


def test_a_door_one_folder_down_is_watched(tmp_path):  # WH1
    project = stand_in(tmp_path / "p", ["deep-crash"])
    assert mutants(project, "--only", "deep-crash") == (1, [
        "deep-crash: error (a door made it a value: IndexError at deep.measured)", "mutants: 1; killed by their case: 0"])


TWO_DOORS = CLI.replace("def main(argv):\n", "def main(argv):\n    try:\n        os.getcwd()\n    except Exception:\n        pass\n")


def form_on(root, files, targets):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    (root / "tools").mkdir(exist_ok=True)
    (root / "tools" / "mutants.json").write_text(json.dumps(
        [{"id": f"m{n}", "kills": "t", "file": name, "old": "a", "new": "b"} for n, name in enumerate(targets)]))
    tool = importlib.import_module("tools.broad_except")
    return tool.main(["--root", str(root)])


def test_a_second_generic_except_in_a_door_s_function_is_named(tmp_path, capsys):  # WH2
    code = form_on(tmp_path, {"src/privacy_kit/cli.py": TWO_DOORS}, ["src/privacy_kit/cli.py"])
    line = TWO_DOORS.split("\n").index("    except Exception:") + 1
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        f"src/privacy_kit/cli.py:{line}: main: a generic except", "broad_except: 1 files read; generic excepts: 1"])


# item 15: the four folders read by rule


def test_tests_are_read_when_the_list_targets_none_of_them(tmp_path, capsys):  # FR1
    generic = "def test_x():\n    try:\n        pass\n    except Exception:\n        pass\n"
    code = form_on(tmp_path, {"src/privacy_kit/personal.py": "def label(text):\n    return text\n", "tests/test_x.py": generic},
                   ["src/privacy_kit/personal.py"])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "tests/test_x.py:4: test_x: a generic except", "broad_except: 2 files read; generic excepts: 1"])


# item 17: the door's note with builtins alone


SHADOWED_CHILD = """import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen"))  # as the generator's child puts its folder

try:
    print(int(sys.argv[1]) * 2)
except Exception:
    print("unmeasured")
"""


def test_a_child_s_door_is_noted_beside_its_own_traceback_and_pathlib(tmp_path):  # DB1
    project = stand_in(tmp_path / "p", ["child-crash"], {"evaluation/child.py": SHADOWED_CHILD, "evaluation/gen/traceback.py": "",
                                                       "evaluation/gen/pathlib.py": ""})
    assert mutants(project, "--only", "child-crash") == (1, [
        "child-crash: error (a door made it a value: IndexError at child.<module>)", "mutants: 1; killed by their case: 0"])
