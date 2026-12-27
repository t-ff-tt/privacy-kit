"""The ordinary lines' runner (P14's expectation, O; decision 191): two versions over the same lines, by counts, kinds and classes; a stopped line with no class is a problem, and so is a version that does not answer. Each of the two
roots is a throwaway copy of this one, the other's shortest password of 6 characters, so that one line stops there alone; the frozen set itself is never read here. The tool is reached by a process of its own, or at the call, so that the
red is an assertion's (decision 86)."""
import hashlib
import importlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from caught import caught
from tools import measured

ROOT = Path(__file__).resolve().parent.parent
KEY = "pass" + "word"
SET = [{"file": "a.php", "kind": "rules", "line": ["'pass", "word' => 'required|string',"]}, {"file": "a.json", "kind": "screens", "line": ['{"title": "Sign in"}']},
       {"file": "b.json", "kind": "screens", "line": ['{"pass', 'word": "Senha"}']}, {"file": "c.json", "kind": "screens", "line": ['{"pass', 'word": "Senhas:"}']}]  # in pieces, since the kit's own hooks read the real one
COUNTS = ["the ordinary lines: 4, in 2 kinds; stopped for nothing: 1 here, 2 by the other kit", "stopped here alone: none; there alone: [4]", "  rules: 1 lines; here 1, there 1", "  screens: 3 lines; here 0, there 1"]


@pytest.fixture
def roots(tmp_path):
    for name in ("now", "other"):
        for part in ("src", "tools", "evaluation"):
            shutil.copytree(ROOT / part, tmp_path / name / part, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    rules = tmp_path / "other/src/privacy_kit/rules.py"
    rules.write_text(rules.read_text().replace("\nMINIMUM = 8", "\nMINIMUM = 6"))
    (tmp_path / "now/evaluation/ordinary.json").write_text(json.dumps(SET))
    return tmp_path


def run(roots, *flags):
    done = subprocess.run([sys.executable, "-B", str(roots / "now/tools/ordinary.py"), "--before", str(roots / "other/src"), *flags], capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines()


def test_two_versions_are_counted_over_the_same_lines(roots):  # and the output names both kits, and the set
    kits = [measured.line(roots / "now"), measured.line(roots / "other").replace("the kit:", "the other kit:")]
    sha = hashlib.sha256((roots / "now/evaluation/ordinary.json").read_bytes()).hexdigest()
    assert run(roots, "--unclassed") == (0, [*kits, f"the set's sha256: {sha}", *COUNTS, "  line 1: here ['password_assignment'], there ['password_assignment']", "  line 4: here passes, there ['password_assignment']"])


@pytest.mark.parametrize("classes, code, tail", [({"1": "a rule", "4": "a screen"}, 0, ["class, a rule: here 1, there 1", "class, a screen: here 0, there 1"]), ({"1": "a rule"}, 1, ["class, a rule: here 1, there 1", "line 4: no class"]),
                                                 ({"1": "a", "2": "a", "4": "a"}, 1, ["class, a: here 1, there 2", "line 2: a class, and neither stops it"])], ids=["each", "one with none", "one too many"])
def test_each_stopped_line_has_its_class(roots, classes, code, tail):
    (roots / "now/evaluation/ordinary-classes.json").write_text(json.dumps(classes))
    got, said = run(roots)
    assert (got, said[3:]) == (code, [*COUNTS, *tail])


@pytest.mark.parametrize("old, new", [("", ""), ("\nTIMEOUT = 2", "\nTIMEOUT = 0")], ids=["no kit there", "a line not searched"])
def test_a_version_that_does_not_answer_is_refused(roots, monkeypatch, old, new):  # never this repository's own in its place, nor a line that no search read as one that passes
    monkeypatch.setenv("PYTHONPATH", str(ROOT / "src"))
    engine = roots / "other/src/privacy_kit/engine.py"
    engine.write_text(engine.read_text().replace(old, new))
    listed = [("b.json", "screens", f'{{"{KEY}": "Senha"}}\n')]
    asked = lambda src: caught((ImportError, ValueError), lambda: importlib.import_module("tools.ordinary").stopped(src, listed))
    assert (asked(ROOT / "src"), asked(roots / "other/src" if old else roots)) == ([[]], "ValueError: a version did not answer")
