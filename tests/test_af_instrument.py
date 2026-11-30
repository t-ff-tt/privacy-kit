"""The mutants' instrument (AF's expectation, A; the triage's 1.1): a mutant counts as killed only when its case fails at its
own test's assertions and nothing died on the way that the unmutated run does not die of, beyond what the mutant declares.

Each case runs tools/mutants.py, as a process, on a stand-in project that has the kit's shape where the observer looks
(`src/privacy_kit/cli.py` with a `run`, `src/privacy_kit/engine.py` with an `Engine.search`) and a stand-in reader, so that each
verdict is proved in seconds, with no copy of the kit; every mutant is fabricated for its case, and none holds a value.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GIT = ["git", "-c", "user.name=Kit Test", "-c", "user.email=kit@example.invalid", "-c", "commit.gpgsign=false",
       "-c", "core.hooksPath=/dev/null"]
CLI = '''"""A stand-in kit's command."""
import os


class Stop(Exception):
    """A refusal the kit means."""


FIXED = "kit: stopped by an unexpected error ({})"


def where():
    return os.path.dirname(__file__)


def run(args):
    if args == ["stop"]:
        raise Stop("kit: a refusal")
    if args == ["boom"]:
        raise RuntimeError("the kit's own")
    return 1 if args == ["x"] else 0


def main(argv):
    try:
        return run(argv)
    except Stop:
        return 4
    except Exception as error:
        print(FIXED.format(type(error).__name__))
        return 4
'''
ENGINE = '''class Engine:
    def rule(self, text):
        return ["hit"] if "x" in text else []

    def search(self, text):
        try:
            return self.rule(text), None
        except Exception:
            return None, "failed"
'''
TESTS = '''import json
import time
from pathlib import Path

import pytest

from evaluation.harness import from_child, measured
from evaluation.reader import validate
from privacy_kit.cli import main, where
from privacy_kit.engine import Engine
from privacy_kit.personal import label
from privacy_kit.slow import work


def caught(types, call):
    try:
        return call()
    except types as error:
        return f"{type(error).__name__}: {error}"


def test_validate_named():
    assert caught((KeyError,), lambda: validate(1)) is True


@pytest.mark.clock
def test_in_time():
    start = time.monotonic()
    work()
    assert time.monotonic() - start < 0.5


def test_x_blocks():
    assert main(["x"]) == 1


def test_a_refusal_is_four():
    assert main(["stop"]) == 4


def test_the_unexpected_line(capsys):
    assert (main(["boom"]), capsys.readouterr().out) == (4, "kit: stopped by an unexpected error (RuntimeError)\\n")


def test_the_engine_finds():
    assert Engine().search("x") == (["hit"], None)


def test_a_label():
    assert label("a") == "A"


def test_a_label_by_raise():
    if label("b") != "B":
        raise RuntimeError("the label is not B")


def test_validate():
    assert validate(1) is True


def test_the_data():
    assert json.loads((Path(__file__).parent / "data.json").read_text())["n"] == 1


def test_where():
    assert where()


@pytest.fixture
def labelled():
    return label("c")


def test_a_label_in_a_fixture(labelled):
    assert labelled == "C"


def test_a_label_said():
    assert label("d") == "D", "the label\\nsecond.py:3: Fake"


@pytest.mark.parametrize("text", ["e", "f"])
def test_labels(text):
    assert label(text) == text.upper()


def test_measured():
    assert measured("3") == {"outcome": "pass", "n": 3}


def test_unmeasured():
    assert measured("x") == {"outcome": "not_measured"}


def test_from_child():
    assert from_child("4") == "8"
'''
HARNESS = '''"""A stand-in harness: a door that turns any exception into a value, and a child run as a process from another folder."""
import subprocess
import sys
import tempfile
from pathlib import Path

CHILD = str(Path(__file__).with_name("child.py"))


def measured(value):
    try:
        return {"outcome": "pass", "n": int(value)}
    except Exception:
        return {"outcome": "not_measured"}


def from_child(value):
    done = subprocess.run([sys.executable, "-I", "-B", CHILD, value], capture_output=True, text=True,
                          cwd=tempfile.gettempdir())
    return done.stdout.strip()
'''
CHILD = '''import sys

try:
    print(int(sys.argv[1]) * 2)
except Exception:
    print("unmeasured")
'''
FILES = {"conftest.py": ("import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).parent / 'src'))\n\n\n"
                         "def pytest_configure(config):\n    config.addinivalue_line('markers', 'clock: a test of the time')\n"),
         "src/privacy_kit/__init__.py": "", "src/privacy_kit/cli.py": CLI, "src/privacy_kit/engine.py": ENGINE,
         "src/privacy_kit/personal.py": "def label(text):\n    return text.upper()\n",
         "evaluation/__init__.py": "", "evaluation/reader.py": "def validate(value):\n    return value > 0\n",
         "src/privacy_kit/slow.py": ("import os\nimport time\n\nSLOW = os.path.join(os.path.dirname(__file__), 'slow')\n\n\n"
                                     "def work():\n    time.sleep(1.0 if os.path.exists(SLOW) else 0.0)\n    return True\n"),
         "data.json": '{"n": 1}\n', "test_kit.py": TESTS,
         "evaluation/harness.py": HARNESS, "evaluation/child.py": CHILD}
X = 'return 1 if args == ["x"] else 0'
MUTANTS = {  # id: (its case, its file, old, new, declared)
    "crash-in-run": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return (1 if args == ["x"] else 0) + None', None),
    "crash-in-engine": ("test_the_engine_finds", "src/privacy_kit/engine.py", 'if "x" in text else', 'if "x" in text.gone else',
                        None),
    "reader-raises": ("test_validate", "evaluation/reader.py", "value > 0", "value > None", None),
    "personal-raises": ("test_a_label", "src/privacy_kit/personal.py", "text.upper()", "text.upper(1)", None),
    "fixed-line": ("test_the_unexpected_line", "src/privacy_kit/cli.py", "kit: stopped by an unexpected error ({})",
                   "kit: stopped ({})", None),
    "ordinary": ("test_a_refusal_is_four", "src/privacy_kit/cli.py", "    except Stop:\n        return 4",
                 "    except Stop:\n        return 5", None),
    "declared-stop": ("test_x_blocks", "src/privacy_kit/cli.py", 'if args == ["stop"]:', 'if args in (["stop"], ["x"]):',
                      ["Stop at cli.run"]),
    "undeclared-stop": ("test_x_blocks", "src/privacy_kit/cli.py", 'if args == ["stop"]:', 'if args in (["stop"], ["x"]):', None),
    "declared-absent": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return 2 if args == ["x"] else 0', ["Stop at cli.run"]),
    "slow": ("test_a_label", "src/privacy_kit/personal.py", "    return text.upper()",
             "    __import__('time').sleep(4)\n    return text.upper()", None),
    "undefined-name": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return undefined_flag if args == ["x"] else 0', None),
    "builtin": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return len("ab") if args == ["x"] else 0', None),
    "module-name": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return len(FIXED[:2]) if args == ["x"] else 0', None),
    "import": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return len(os.sep) + 1 if args == ["x"] else 0', None),
    "parameter": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return len(args) + 1 if args == ["x"] else 0', None),
    "local-later": ("test_x_blocks", "src/privacy_kit/cli.py", "    " + X, '    value = 2\n    return value if args == ["x"] else 0',
                    None),
    "comprehension": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return sum(n for n in (1, 1)) if args == ["x"] else 0', None),
    "file-in-function": ("test_x_blocks", "src/privacy_kit/cli.py", X, 'return 2 if args == ["x"] else 0', None),
    "json-mutant": ("test_the_data", "data.json", '"n": 1', '"n": null', None),  # a name, so that a sweep of it would flag one
    "label-lower": ("test_a_label_by_raise", "src/privacy_kit/personal.py", "text.upper()", "text.lower()", None),
    "reader-raises-unnamed": ("test_validate_named", "evaluation/reader.py", "value > 0", "value > None", None),
    "declared-fall": ("test_validate", "evaluation/reader.py", "value > 0", "value > None", ["TypeError at evaluation/reader.py"]),
    "makes-slow": ("test_in_time", "src/privacy_kit/slow.py", "    time.sleep(1.0 if os.path.exists(SLOW) else 0.0)\n",
                   "    open(SLOW, 'w').close()\n    time.sleep(1.0)\n", None),
    "slow-once": ("test_in_time", "src/privacy_kit/slow.py", "    time.sleep(1.0 if os.path.exists(SLOW) else 0.0)\n",
                  "    time.sleep(1.0)\n", None),
    "warns": ("test_a_label", "src/privacy_kit/personal.py", "    return text.upper()\n",
              "    __import__('warnings').warn('a warning of the mutant alone')\n    return text.lower()\n", None),
    "raises-qualified": ("test_validate", "evaluation/reader.py", "value > 0", "__import__('subprocess').run(['false'], check=True)",
                         ["CalledProcessError at subprocess.py"]),
    "frozen": ("test_a_label", "src/privacy_kit/personal.py", "text.upper()", "__import__('os').environ['KIT_STAND_IN_NO_SUCH_NAME']",
               None),
    "fixture-raises": ("test_a_label_in_a_fixture", "src/privacy_kit/personal.py", "text.upper()", "text.upper(1)", None),
    "said-lower": ("test_a_label_said", "src/privacy_kit/personal.py", "text.upper()", "text.lower()", None),
    "labels-lower": ("test_labels", "src/privacy_kit/personal.py", "text.upper()", "text.lower()", None),
    "exit-one": ("test_x_blocks", "conftest.py", "def pytest_configure(config):",
                 "def pytest_sessionfinish(session, exitstatus):\n    session.exitstatus = 1\n\n\ndef pytest_configure(config):", None),
    "door-crash": ("test_measured", "evaluation/harness.py", '"n": int(value)}', '"n": int(value[5])}', None),
    "door-crash-declared": ("test_measured", "evaluation/harness.py", '"n": int(value)}', '"n": int(value[5])}',
                            ["door: IndexError at harness.measured"]),
    "door-unmutated": ("test_unmeasured", "evaluation/harness.py", 'return {"outcome": "not_measured"}',
                      'return {"outcome": "unmeasured"}', None),
    "child-crash": ("test_from_child", "evaluation/child.py", "int(sys.argv[1]) * 2", "int(sys.argv[2]) * 2", None),
}


def stand_in(folder, files):
    subprocess.run([*GIT, "init", "-q", str(folder)], check=True)
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    listed = []
    for name, (case, file, old, new, declared) in MUTANTS.items():
        entry = {"id": name, "kills": f"test_kit.py::{case}", "file": file, "old": old, "new": new}
        listed.append({**entry, "declared": declared} if declared else entry)
    (folder / "mutants.json").write_text(json.dumps(listed))
    return folder


@pytest.fixture
def kit_project(tmp_path):
    return stand_in(tmp_path / "project", FILES)


def mutants(project, *args, env=None):  # env: switches added to the instrument's own environment (decision 91)
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "mutants.py"), "--root", str(project), "--list",
                           str(project / "mutants.json"), *args], cwd=project, capture_output=True, text=True,
                          env={**os.environ, **(env or {})})
    return done.returncode, done.stdout.splitlines()


def test_a_crash_inside_the_kit_s_run_is_an_error(kit_project):  # AO1
    assert mutants(kit_project, "--only", "crash-in-run") == (1, [
        "crash-in-run: error (the kit stopped: TypeError at cli.run)", "mutants: 1; killed by their case: 0"])


def test_a_crash_in_the_reader_that_reaches_the_test_is_an_error(kit_project):  # AO1b
    assert mutants(kit_project, "--only", "reader-raises") == (1, [
        "reader-raises: error (the case fell by TypeError at evaluation/reader.py)", "mutants: 1; killed by their case: 0"])


def test_a_crash_in_a_kit_module_called_directly_is_an_error(kit_project):  # AO1c
    assert mutants(kit_project, "--only", "personal-raises") == (1, [
        "personal-raises: error (the case fell by TypeError at src/privacy_kit/personal.py)",
        "mutants: 1; killed by their case: 0"])


def test_a_failed_search_in_the_engine_is_an_error(kit_project):  # AO2
    assert mutants(kit_project, "--only", "crash-in-engine") == (1, [
        "crash-in-engine: error (the kit stopped: failed search)", "mutants: 1; killed by their case: 0"])


def test_a_note_the_unmutated_run_has_too_is_no_error(kit_project):  # AO3
    assert mutants(kit_project, "--only", "fixed-line") == (0, ["fixed-line: killed", "mutants: 1; killed by their case: 1"])


def test_an_ordinary_mutant_is_killed(kit_project):  # AO4
    assert mutants(kit_project, "--only", "ordinary") == (0, ["ordinary: killed", "mutants: 1; killed by their case: 1"])


def test_reasons_names_the_kit_s_stop(kit_project):  # AO5
    assert mutants(kit_project, "--reasons", "--only", "crash-in-run") == (1, [
        "crash-in-run: not at its own assertion (the kit stopped: TypeError at cli.run)",
        "mutants: 1; each at an assertion of its own case: 0"])


def test_the_first_check_runs_in_an_observed_copy(tmp_path):  # AO6
    files = {**FILES, "test_kit.py": TESTS + ("\n\ndef test_nothing_appended():\n"
                                              "    assert (Path(__file__).parent / 'src/privacy_kit/cli.py').read_text().endswith"
                                              "('        return 4\\n')\n")}
    project = stand_in(tmp_path / "project", files)
    assert mutants(project, "--only", "ordinary") == (1, ["the suite fails unmutated: no mutant can be judged"])


def test_a_declared_stop_that_happens_is_killed(kit_project):  # AO7
    assert mutants(kit_project, "--only", "declared-stop") == (0, ["declared-stop: killed", "mutants: 1; killed by their case: 1"])


def test_a_stop_not_declared_is_an_error(kit_project):  # AO8
    assert mutants(kit_project, "--only", "undeclared-stop") == (1, [
        "undeclared-stop: error (the kit stopped: Stop at cli.run)", "mutants: 1; killed by their case: 0"])


def test_a_declared_death_that_does_not_happen_is_an_error(kit_project):  # AO9
    assert mutants(kit_project, "--only", "declared-absent") == (1, [
        "declared-absent: error (a declared death did not happen)", "mutants: 1; killed by their case: 0"])


def test_a_run_past_its_limit_is_an_error(kit_project):  # AO10
    assert mutants(kit_project, "--case-limit", "2", "--only", "slow") == (1, [
        "slow: error (past its limit)", "mutants: 1; killed by their case: 0"])


def test_a_new_text_that_names_an_undefined_name_is_an_error(kit_project):  # AW1
    assert mutants(kit_project, "--only", "undefined-name") == (1, [
        "undefined-name: error (its new text names an undefined name: undefined_flag)", "mutants: 1; killed by their case: 0"])


@pytest.mark.parametrize("name", ["builtin", "module-name", "import", "parameter", "local-later", "comprehension",
                                  "file-in-function"])
def test_a_new_text_that_names_a_bound_name_is_no_error(kit_project, name):  # AW2
    assert mutants(kit_project, "--only", name) == (0, [f"{name}: killed", "mutants: 1; killed by their case: 1"])


def test_a_mutant_of_a_file_that_is_not_python_is_not_swept(kit_project):  # AW3
    assert mutants(kit_project, "--only", "json-mutant") == (0, ["json-mutant: killed", "mutants: 1; killed by their case: 1"])


def test_reasons_names_a_failure_at_a_line_that_is_no_assertion(kit_project):  # KR5
    assert mutants(kit_project, "--reasons", "--only", "label-lower") == (1, [
        "label-lower: not at its own assertion (exit 1)", "mutants: 1; each at an assertion of its own case: 0"])


# decision 88: an exception the test does not name, a declared fall, and the clock confirmed

def test_an_exception_the_helper_does_not_name_is_an_error(kit_project):  # AO11
    assert mutants(kit_project, "--only", "reader-raises-unnamed") == (1, [
        "reader-raises-unnamed: error (the case fell by TypeError at evaluation/reader.py)", "mutants: 1; killed by their case: 0"])


def test_a_declared_fall_is_killed(kit_project):  # AO12
    assert mutants(kit_project, "--only", "declared-fall") == (0, ["declared-fall: killed", "mutants: 1; killed by their case: 1"])


def test_a_death_by_the_clock_that_the_unmutated_case_repeats_is_an_error(kit_project):  # AC1
    assert mutants(kit_project, "--only", "makes-slow") == (1, ["makes-slow: error (the clock)", "mutants: 1; killed by their case: 0"])


def test_a_death_by_the_clock_that_the_unmutated_case_does_not_repeat_is_killed(kit_project):  # AC2
    assert mutants(kit_project, "--only", "slow-once") == (0, ["slow-once: killed", "mutants: 1; killed by their case: 1"])


def test_reasons_takes_a_declared_fall(kit_project):  # AO13
    assert mutants(kit_project, "--reasons", "--only", "declared-fall") == (0, [
        "declared-fall: at its declared fall", "mutants: 1; each at an assertion of its own case: 1"])


def test_a_warning_line_is_no_failure_line(kit_project):  # AO14: a mutant whose case warns, killed at its assertion
    assert mutants(kit_project, "--only", "warns") == (0, ["warns: killed", "mutants: 1; killed by their case: 1"])


def test_a_declared_fall_of_a_module_s_class_is_killed(kit_project):  # AO15: the class read whole, past its module's name
    assert mutants(kit_project, "--only", "raises-qualified") == (0, ["raises-qualified: killed", "mutants: 1; killed by their case: 1"])


# decision 89: every failure pytest reports read, by one function; the doors of evaluation/ watched

def test_a_fall_inside_a_frozen_module_is_an_error(kit_project):  # AL1
    assert mutants(kit_project, "--only", "frozen") == (1, [
        "frozen: error (a failure pytest reported, not read)", "mutants: 1; killed by their case: 0"])


def test_a_fixture_s_error_is_an_error(kit_project):  # AL2: pytest's "1 error", with no crash line
    assert mutants(kit_project, "--only", "fixture-raises") == (1, [
        "fixture-raises: error (a failure pytest reported, not read)", "mutants: 1; killed by their case: 0"])


def test_a_message_s_second_line_is_no_failure_line(kit_project):  # AL3: a crash line is read at a line's start
    assert mutants(kit_project, "--only", "said-lower") == (0, ["said-lower: killed", "mutants: 1; killed by their case: 1"])


def test_two_failures_each_read_are_killed(kit_project):  # AL4: one function of two parametrized ids
    assert mutants(kit_project, "--only", "labels-lower") == (0, ["labels-lower: killed", "mutants: 1; killed by their case: 1"])


def test_reasons_names_a_failure_not_read(kit_project):  # AL5: the same function for --reasons
    assert mutants(kit_project, "--reasons", "--only", "frozen") == (1, [
        "frozen: not at its own assertion (a failure pytest reported, not read)",
        "mutants: 1; each at an assertion of its own case: 0"])


def test_an_exit_of_one_with_nothing_reported_is_an_error(kit_project):  # AL6
    assert mutants(kit_project, "--only", "exit-one") == (1, [
        "exit-one: error (exit 1 with no failure reported)", "mutants: 1; killed by their case: 0"])


def test_an_exception_a_door_makes_a_value_is_an_error(kit_project):  # DR1
    assert mutants(kit_project, "--only", "door-crash") == (1, [
        "door-crash: error (a door made it a value: IndexError at harness.measured)", "mutants: 1; killed by their case: 0"])


def test_a_declared_door_is_killed(kit_project):  # DR2
    assert mutants(kit_project, "--only", "door-crash-declared") == (0, [
        "door-crash-declared: killed", "mutants: 1; killed by their case: 1"])


def test_a_door_the_unmutated_case_passes_too_is_no_error(kit_project):  # DR3
    assert mutants(kit_project, "--only", "door-unmutated") == (0, ["door-unmutated: killed", "mutants: 1; killed by their case: 1"])


def test_a_door_in_a_child_run_from_another_folder_is_an_error(kit_project):  # DR4
    assert mutants(kit_project, "--only", "child-crash") == (1, [
        "child-crash: error (a door made it a value: IndexError at child.<module>)", "mutants: 1; killed by their case: 0"])


# decision 91: the environment of every run of the suite, by an allow-list, from one function

@pytest.mark.parametrize("switch, value, name", [("CI", "true", "said-lower"), ("BUILD_NUMBER", "1", "said-lower"),
                                                 ("PY_COLORS", "1", "ordinary"), ("FORCE_COLOR", "1", "ordinary")],
                         ids=["ci", "build-number", "py-colors", "force-color"])
def test_a_switch_of_the_machine_s_environment_changes_no_verdict(kit_project, switch, value, name):  # EN1, EN1b, EN2, EN2b
    assert mutants(kit_project, "--only", name, env={switch: value}) == (0, [f"{name}: killed", "mutants: 1; killed by their case: 1"])


def test_a_variable_the_suite_needs_outside_the_list_stops_the_first_check(tmp_path):  # EN3: at the start, not midway
    files = {**FILES, "test_kit.py": TESTS + ("\n\ndef test_needs_a_variable():\n"
                                              "    assert __import__('os').environ.get('KIT_STAND_IN_NEEDED') == '1'\n")}
    project = stand_in(tmp_path / "project", files)
    assert mutants(project, "--only", "ordinary", env={"KIT_STAND_IN_NEEDED": "1"}) == (
        1, ["the suite fails unmutated: no mutant can be judged"])


def test_the_suite_s_environment_keeps_only_the_list(monkeypatch):  # EN4
    from tools import mutants as instrument
    machine = {"PATH": "/bin", "TMPDIR": "/t", "LANG": "C.UTF-8", "CI": "true", "BUILD_NUMBER": "1", "PY_COLORS": "1",
               "FORCE_COLOR": "1", "KIT_OTHER": "x"}
    monkeypatch.setattr(instrument.os, "environ", machine)
    assert instrument.environment("/c", "/h") == {"PATH": "/bin", "TMPDIR": "/t", "LANG": "C.UTF-8", "PYTHONPYCACHEPREFIX": "/c",
                                                  "HOME": "/h"}
