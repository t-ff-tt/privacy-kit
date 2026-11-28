"""Decision 88: the form the mutants' instrument forbids in tests/ (AX1 to AX5) and the one helper that turns an exception into a
value, only the types a test names (AH1 to AH3). Both names are read at the call, so that a name the code lacks fails there."""
import importlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def form():
    return importlib.import_module("tools.broad_except")


def helper():
    return importlib.import_module("caught").caught


def test_the_suite_s_tests_hold_no_generic_except(capsys):  # AX1
    code = form().main(["--root", str(ROOT)])
    out = capsys.readouterr().out.splitlines()
    files = len(list((ROOT / "tests").glob("*.py")))
    assert (code, out) == (0, [f"broad_except: {files} files read; generic excepts: 0"])


def test_an_except_of_exception_is_named():  # AX2
    assert form().broad("def f():\n    try:\n        pass\n    except Exception:\n        pass\n") == [(4, "f")]


def test_a_bare_except_is_named():  # AX3
    assert form().broad("try:\n    pass\nexcept:\n    pass\n") == [(3, "<module>")]


def test_a_tuple_that_holds_base_exception_is_named():  # AX4
    assert form().broad("try:\n    pass\nexcept (ValueError, BaseException):\n    pass\n") == [(3, "<module>")]


def test_a_named_except_passes():  # AX5
    assert form().broad("try:\n    pass\nexcept ValueError:\n    pass\nexcept reader.NotFaithful:\n    pass\n") == []


def test_the_helper_gives_a_named_exception_as_a_value():  # AH1
    try:
        got = helper()((KeyError,), lambda: {}["x"])
    except KeyError:
        got = "rose"
    assert got == "KeyError: 'x'"


def test_the_helper_lets_any_other_exception_rise():  # AH2
    caught = helper()
    with pytest.raises(ZeroDivisionError):
        caught((KeyError,), lambda: 1 / 0)


def test_the_helper_reads_its_types_only_when_an_exception_comes():  # AH3
    caught = helper()

    def types():
        raise AttributeError("a name the code lacks")
    try:
        got = caught(types, lambda: 5)
    except AttributeError:
        got = "read before"
    assert got == 5
