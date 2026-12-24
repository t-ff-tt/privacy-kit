"""P10b's F: the README's drawing and its table of the pieces, read from the kit's source by its syntax tree, never by running it
(P10b's expectation; decision 154). AR1 reads this repository's source; each other case changes one thing in a copy of it and
of the CI's script, so that a drawing that outlives what it draws fails here. The tool is reached at the call (decision 86)."""
import importlib
import shutil
import sys
from pathlib import Path

import pytest

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
MISSING = (ModuleNotFoundError, AttributeError, ImportError)


def tool():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module("tools.architecture")


def errors():
    try:
        return MISSING + (tool().SourceError,)
    except MISSING:
        return MISSING


def drawn(root):
    return caught(errors, lambda: tool().block(root))


@pytest.fixture
def copy(tmp_path):
    """The kit's source and the CI's script, copied, with a function that changes one text of one of them, once."""
    shutil.copytree(ROOT / "src" / "privacy_kit", tmp_path / "src" / "privacy_kit", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "tools").mkdir()
    shutil.copy(ROOT / "tools" / "ci.sh", tmp_path / "tools" / "ci.sh")

    def change(name, old, new):
        path = tmp_path / name
        text = path.read_text()
        assert text.count(old) == 1, f"{name}: the text to change is not there once"
        path.write_text(text.replace(old, new))
        return tmp_path
    return change


def test_this_repository_s_drawing(tmp_path):  # AR1
    text = drawn(ROOT)
    hooks = [text.find(f'"{name}<br/>') for name in ("pre-commit", "commit-msg", "pre-push")]
    assert (sorted(hooks) == hooks and -1 not in hooks, "with 13 rules" in text, "passes 2 s" in text,
            "0 clean: goes on" in text and "1 blocked, 2 usage error, 3 review," in text and "4 configuration error: stops" in text,
            "Two more lists a person writes:<br/>who may commit; and, in files alone," in text, text.count("\n| `")) == (
                True, True, True, True, True, 6)


def test_the_last_box_stands_under_the_lanes():  # AR8 (decision 159): GitHub's own buttons cover the drawing's bottom right corner
    lines = drawn(ROOT).split("```")[1].splitlines()
    inside = [line for line in lines if line.startswith("    ")]  # what a lane holds
    assert (any('out["' in line for line in inside), lines[-1].startswith('  C -->|"what is left"| out["Prints the place')) == (False, True)


def test_a_module_with_no_row_is_named(copy):  # AR2
    root = copy("tools/ci.sh", "kit --version\n", "kit --version\n")
    (root / "src" / "privacy_kit" / "extra.py").write_text("X = 1\n")
    assert drawn(root) == "SourceError: the table of the pieces: no row, or a row too many, for: extra"


def test_a_row_with_no_module_is_named(copy):  # AR3
    root = copy("tools/ci.sh", "kit --version\n", "kit --version\n")
    (root / "src" / "privacy_kit" / "lists.py").unlink()
    assert drawn(root) == "SourceError: the table of the pieces: no row, or a row too many, for: lists"


def test_a_mode_with_no_words_is_refused(copy):  # AR4
    root = copy("src/privacy_kit/cli.py", '"pre-push": "push"}', '"pre-push": "history"}')
    assert drawn(root) == "SourceError: cli.py: a hook runs a mode this drawing has no words for: history"


def test_an_exit_code_with_no_words_is_refused(copy):  # AR7 (decision 158)
    root = copy("src/privacy_kit/findings.py", "CLEAN, BLOCKED, USAGE, REVIEW, CONFIG = 0, 1, 2, 3, 4\n",
                "CLEAN, BLOCKED, USAGE, REVIEW, CONFIG = 0, 1, 2, 3, 4\nSTALE = 5\n")
    assert drawn(root) == "SourceError: findings.py: an exit code with no words, or words with no code: STALE"


def test_the_time_limit_is_read(copy):  # AR5
    root = copy("src/privacy_kit/engine.py", "TIMEOUT = 2.0", "TIMEOUT = 3.0")
    text = drawn(root)
    assert ("passes 3 s" in text, "passes 2 s" in text) == (True, False)


def test_a_ci_with_the_private_terms_is_refused(copy):  # AR6
    root = copy("tools/ci.sh", "kit --no-private-terms repository", "kit repository")
    assert drawn(root) == "SourceError: tools/ci.sh: not one `kit --no-private-terms repository`"
