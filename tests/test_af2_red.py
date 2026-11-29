"""AF2, H: the generic red (decision 86): a red line proves its test only when its reason is `AssertionError`, whole; a line
with no reason, a cut one or another class does not, so that the test needs a mutant that dies at its own assertion. The red is
counted by function (decision 78). Each case builds its records and its repository at run time, in the test's own folder.
"""
import json
import subprocess

import pytest


def tool():
    """The tool, imported in each case, so that the red run gives each case its own reason."""
    from tools import no_red
    return no_red


def repository(folder):
    """A repository whose base holds one test, its working tree three: the base's id."""
    (folder / "tests").mkdir(parents=True)
    (folder / "tests" / "test_a.py").write_text("def test_kept():\n    assert 1\n")
    for args in (("init", "-q"), ("add", "tests/test_a.py"), ("-c", "user.name=K", "-c", "user.email=k@example.com",
                                                                 "commit", "-q", "-m", "base")):
        subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True)
    (folder / "tests" / "test_a.py").write_text("def test_kept():\n    assert 1\n\n\ndef test_asserts():\n    assert 2\n\n\n"
                                                "def test_exits():\n    assert 3\n")
    return subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def test_a_missing_subcommand_s_exit_is_no_red(tmp_path, capsys):  # AN1
    base = repository(tmp_path)
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_asserts - AssertionError\n"
                                      "FAILED tests/test_a.py::test_exits - SystemExit: 2\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text(json.dumps([]))
    code = tool().main([base, str(tmp_path / "red.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "no_red: 2 tests new or changed since the base; with no red: 1; with no mutant: 1",
        "no_red: no mutant names tests/test_a.py::test_exits"])


def test_a_reason_pytest_cut_is_no_red():  # AN2
    assert tool().red("FAILED tests/test_a.py::test_x - A...\nFAILED tests/test_a.py::test_y - AssertionErr...\n") == set()


def test_a_failure_line_with_no_reason_is_no_red():  # AN2b
    assert tool().red("FAILED tests/test_a.py::test_x\nERROR tests/test_a.py::test_y\n") == set()


@pytest.mark.parametrize("reason", ["ModuleNotFoundError: No module named 'x'", "ImportError: cannot import name 'x'",
                                    "AttributeError: module has no attribute 'x'", "FileNotFoundError: [Errno 2] x"],
                         ids=["ModuleNotFoundError", "ImportError", "AttributeError", "FileNotFoundError"])
def test_another_class_is_no_red(reason):  # AN3
    assert tool().red(f"FAILED tests/test_a.py::test_x - {reason}\n") == set()


def test_an_assertion_whole_is_a_red():  # AN4
    record = "FAILED tests/test_a.py::test_x - AssertionError\nFAILED tests/test_a.py::test_y - AssertionError: 1 != 2\n"
    assert sorted(tool().red(record)) == [("tests/test_a.py", "test_x"), ("tests/test_a.py", "test_y")]


def test_one_parameter_by_assertion_proves_its_function():  # AN5 (decision 78: the red by function)
    record = "FAILED tests/test_a.py::test_x[one] - AssertionError\nFAILED tests/test_a.py::test_x[two] - SystemExit: 2\n"
    assert tool().red(record) == {("tests/test_a.py", "test_x")}
