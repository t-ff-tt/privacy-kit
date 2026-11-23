"""The freeze of the generators (P1; PLAN.md, 2.12; decision 14): written by a command, and
checked by this suite, so that a changed generator fails it.
"""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIVE = ["evaluation/clean.py", "evaluation/digits.py", "evaluation/filler.py", "evaluation/masked.py", "evaluation/planted.py"]


def freeze(root, *args):
    return subprocess.run([sys.executable, str(ROOT / "tools" / "freeze.py"), "--root", str(root), *args],
                          capture_output=True, text=True)


def copy_of(folder):
    for name in FIVE + ["evaluation/frozen.sha256"]:
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, folder / name)
    return folder


def test_generators_are_frozen():
    done = freeze(ROOT, "--check")
    lines = [line.split("  ") for line in (ROOT / "evaluation" / "frozen.sha256").read_text().splitlines()]
    assert done.returncode == 0 and done.stdout == "frozen: 5 files; all match\n"
    assert [name for _, name in lines] == FIVE
    assert [digest for digest, _ in lines] == [hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in FIVE]


def test_freeze_refuses_a_changed_file(tmp_path):
    root = copy_of(tmp_path)
    (root / "evaluation" / "digits.py").write_text("# changed\n")
    done = freeze(root, "--check")
    assert done.returncode == 1 and done.stdout == "changed: evaluation/digits.py\nfrozen: 5 files; 1 differs\n"


def test_freeze_refuses_a_missing_file(tmp_path):
    root = copy_of(tmp_path)
    (root / "evaluation" / "planted.py").unlink()
    done = freeze(root, "--check")
    assert done.returncode == 1 and done.stdout == "missing: evaluation/planted.py\nfrozen: 5 files; 1 differs\n"


def test_freeze_refuses_an_empty_list(tmp_path):
    root = copy_of(tmp_path)
    (root / "evaluation" / "frozen.sha256").write_text("")
    done = freeze(root, "--check")
    assert done.returncode == 1 and done.stdout == "nothing frozen: an empty list is a failure\n"


def test_freeze_writes_by_command(tmp_path):
    root = copy_of(tmp_path)
    (root / "evaluation" / "frozen.sha256").unlink()
    wrote, checked = freeze(root), freeze(root, "--check")
    command = ["shasum", "-a", "256", "-c"] if shutil.which("shasum") else ["sha256sum", "-c"]
    read = subprocess.run(command + ["evaluation/frozen.sha256"], cwd=root, capture_output=True, text=True)
    assert (wrote.returncode, checked.returncode, read.returncode) == (0, 0, 0)
    assert wrote.stdout == "wrote evaluation/frozen.sha256: 5 files\n" and read.stdout.count(": OK\n") == 5


def test_freeze_refuses_a_list_of_other_files(tmp_path):
    root = copy_of(tmp_path)
    frozen = root / "evaluation" / "frozen.sha256"
    frozen.write_text("".join(line + "\n" for line in frozen.read_text().splitlines() if "planted.py" not in line))
    done = freeze(root, "--check")
    assert done.returncode == 1 and done.stdout == ("the list is not the frozen files: evaluation/clean.py, evaluation/digits.py, "
                                                    "evaluation/filler.py, evaluation/masked.py\nfrozen: 5 files; 1 differs\n")
