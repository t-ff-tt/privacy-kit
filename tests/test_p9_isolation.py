"""R's isolation, byte for byte, in evaluation/ (PLAN.md, 4.1; decision 16, its note of 2026-11-22; decision 115; P9's
expectation, D6): the sandbox's profile, its wrapper and its watcher, by the sha256 PLAN.md, 4.1 records, and the four probes
with their expected outputs, by the planning folder's SHA256SUMS, each held by the launcher's table; the probes run before the
reserve's run, outside the suite. The name the code before lacks is reached at the call, by `caught`.
"""
import importlib
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent


def test_r_s_isolation_is_in_evaluation_byte_for_byte():  # IS1
    launch = lambda: importlib.import_module("evaluation.launch")
    assert caught((ModuleNotFoundError, AttributeError), lambda: (len(launch().R), launch().isolation(ROOT))) == (8, {})


GENERIC = "def {}():\n    try:\n        pass\n    except Exception:\n        pass\n"


def test_r_s_watcher_is_neither_observed_nor_read_by_the_form_check(tmp_path, capsys):  # IS2
    """R's watcher, byte for byte, holds R's own generic excepts; only the probes' wrapper runs it, never the kit, the harness
    or a test, so the instrument's observer leaves it unchanged in a copy (IS1 there) and the form check does not read it."""
    for name, text in {"evaluation/sandbox_watch.py": GENERIC.format("w"), "evaluation/x.py": GENERIC.format("h")}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text('[{"id": "m", "kills": "t", "file": "evaluation/x.py", "old": "a", "new": "b"}]')
    form = importlib.import_module("tools.broad_except")
    code = form.main(["--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()[-1:], sorted({name for name, _ in form.watched(tmp_path)})) == (
        0, ["broad_except: 1 files read; generic excepts: 0"], ["evaluation/x.py"])
