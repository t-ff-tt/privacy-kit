"""Decision 112: each excerpt of tools/mutants.json occurs once in its file, by the instrument's own count, in seconds, before
any whole list (P9's expectation, B). The cases here, in the suite, so in the CI and in every acceptance, build lists of their
own; the check of this repository's own list is a step of tools/ci.sh (CI3), not of the suite, since a mutant's observed copy
changes the files it reads. The names the code before lacks are reached at the call, by `caught`.
"""
import importlib
import json
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent


def problems(root):
    def call():
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        return importlib.import_module("tools.excerpts").problems(root)
    return caught((ModuleNotFoundError, AttributeError, ImportError), call)


def tool_main(root):
    """The tool's own exit, its line read by the test (EX5)."""
    def call():
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        return importlib.import_module("tools.excerpts").main(["--root", str(root)])
    return caught((ModuleNotFoundError, AttributeError, ImportError), call)


def listed(root, files, mutants):
    """A root of the test's own: its files, and its list of mutants."""
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    (root / "tools").mkdir(parents=True, exist_ok=True)
    (root / "tools" / "mutants.json").write_text(json.dumps([{"id": i, "kills": "tests/x.py::t", "file": f, "old": o, "new": "x"}
                                                             for i, f, o in mutants]))
    return root


def test_an_excerpt_that_occurs_nowhere_is_named(tmp_path):  # EX1
    root = listed(tmp_path, {"a.py": "one\n"}, [("m-gone", "a.py", "two\n")])
    assert problems(root) == [("m-gone", "its excerpt occurs 0 times")]


def test_an_excerpt_that_occurs_twice_is_named(tmp_path):  # EX2
    root = listed(tmp_path, {"a.py": "one\none\n"}, [("m-twice", "a.py", "one\n")])
    assert problems(root) == [("m-twice", "its excerpt occurs 2 times")]


def test_an_excerpt_whose_file_is_missing_is_named(tmp_path):  # EX3
    root = listed(tmp_path, {"a.py": "one\n"}, [("m-file", "b.py", "one\n"), ("m-once", "a.py", "one\n")])
    assert problems(root) == [("m-file", "its file is missing")]


def test_an_empty_list_is_named(tmp_path, capsys):  # EX5 (decision 121, C-12)
    root = listed(tmp_path / "empty", {"a.py": "one\n"}, [])
    one = listed(tmp_path / "one", {"a.py": "one\n"}, [("m", "a.py", "one")])
    codes = (tool_main(root), tool_main(one))
    assert (problems(root), codes, capsys.readouterr().out.splitlines()) == (
        [("the list", "it holds no mutant")], (1, 0),
        ["excerpts: the list: it holds no mutant", "excerpts: 1 mutants, each occurs once"])


TESTS = """import pytest


@pytest.fixture
def made():
    return 1


@pytest.mark.parametrize("x", ["one"])
def test_kept(x, made):
    assert x


class TestGroup:
    def test_moved(self):
        assert 1
"""


def test_a_mutant_whose_case_no_test_holds_is_named(tmp_path):  # NE6 (the expectation of P11, D): a root with its tests, as this one, by pytest's own collection
    root = listed(tmp_path, {"a.py": "one\n", "tests/test_a.py": TESTS}, [])
    cases = {"m-kept": "test_a.py::test_kept[one]", "m-whole": "test_a.py::test_kept", "m-gone": "test_a.py::test_gone", "m-file": "test_b.py::test_kept",
             "m-parameter": "test_a.py::test_kept[two]", "m-fixture": "test_a.py::made", "m-moved": "test_a.py::test_moved"}
    (root / "tools" / "mutants.json").write_text(json.dumps([{"id": i, "kills": f"tests/{case}", "file": "a.py", "old": "one", "new": "x"}
                                                             for i, case in cases.items()]))
    assert (problems(root), tool_main(root)) == (
        [(name, f"its case is no test of tests/{cases[name].split('::')[0]}") for name in ("m-gone", "m-file", "m-parameter", "m-fixture", "m-moved")], 1)
