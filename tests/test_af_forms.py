"""Decision 88: the form the mutants' instrument forbids in tests/ (AX1 to AX5) and the one helper that turns an exception into a
value, only the types a test names (AH1 to AH3). Both names are read at the call, so that a name the code lacks fails there."""
import importlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def form():
    return importlib.import_module("tools.broad_except")


def helper():
    return importlib.import_module("caught").caught


def listed_folders(root):
    """The folders of the Python files the mutants' list targets, read here from the list itself."""
    return sorted({str(Path(m["file"]).parent) for m in json.loads((root / "tools" / "mutants.json").read_text())
                   if m["file"].endswith(".py")})


def test_the_suite_s_tests_hold_no_generic_except(capsys):  # AX1; DR8 (decision 89): every folder the list targets
    code = form().main(["--root", str(ROOT)])
    out = capsys.readouterr().out.splitlines()
    files = sum(len([p for p in ((ROOT / folder).rglob("*.py") if folder == "evaluation" else (ROOT / folder).glob("*.py"))
                     if p.relative_to(ROOT).as_posix() != "evaluation/sandbox_watch.py"]) for folder in listed_folders(ROOT))
    # the observed folder at any depth (decision 89; P9 adds its probes/), R's watcher apart (P9, IS2)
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


# decision 89: the form check reads every folder the mutants' list targets; a generic except passes only at a watched door

GENERIC = "def {}():\n    try:\n        pass\n    except Exception:\n        pass\n"
DOOR = "def {}():\n    try:\n        {}()\n    except Exception:\n        pass\n"  # a door's try calls what its observer wraps (AF2's item 14)


def project(root, files, targets):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    (root / "tools").mkdir(exist_ok=True)
    (root / "tools" / "mutants.json").write_text(json.dumps(
        [{"id": f"m{n}", "kills": "t", "file": name, "old": "a", "new": "b"} for n, name in enumerate(targets)]))
    return root


def test_a_generic_except_in_tools_is_named(tmp_path, capsys):  # DR5: tools/, which the list targets
    root = project(tmp_path, {"tools/x.py": GENERIC.format("f")}, ["tools/x.py"])
    assert (form().main(["--root", str(root)]), capsys.readouterr().out.splitlines()) == (
        1, ["tools/x.py:4: f: a generic except", "broad_except: 1 files read; generic excepts: 1"])


def test_a_generic_except_in_the_kit_outside_its_two_doors_is_named(tmp_path, capsys):  # DR6
    root = project(tmp_path, {"src/privacy_kit/cli.py": DOOR.format("main", "run"), "src/privacy_kit/other.py": GENERIC.format("g")},
                   ["src/privacy_kit/cli.py"])
    assert (form().main(["--root", str(root)]), capsys.readouterr().out.splitlines()) == (
        1, ["src/privacy_kit/other.py:4: g: a generic except", "broad_except: 2 files read; generic excepts: 1"])


def test_the_kit_s_two_doors_and_evaluation_s_are_not_named(tmp_path, capsys):  # DR7: each watched by the observer
    root = project(tmp_path, {"src/privacy_kit/cli.py": DOOR.format("main", "run"), "src/privacy_kit/engine.py": DOOR.format("serve", "detect"),
                              "evaluation/x.py": GENERIC.format("h")}, ["src/privacy_kit/cli.py", "evaluation/x.py"])
    code = form().main(["--root", str(root)])
    named = [line for line in capsys.readouterr().out.splitlines() if line.endswith("a generic except")]
    assert (code, named) == (0, [])


def test_the_instrument_s_observers_hold_no_generic_except():  # DR10: a copy's code, the observers appended, passes the check
    observers = importlib.import_module("tools.mutants").OBSERVERS
    assert {name: form().broad(text) for name, text in observers.items()} == {name: [] for name in observers}
