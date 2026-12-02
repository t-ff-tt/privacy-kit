"""P10's I: the blind reserve in the repository, `reserve/`, byte for byte the frozen one: each file's sha256 against decision
16's block, read from docs/DECISIONS.md itself, so that the record and the check are one source (PLAN.md, 4.1, "After the run,
in P10"; P10's expectation, I). The check is tools/reserve_check.py's, which the None-check rewrites, so that every case here
can fail (decision 139). RS1 reads the repository's folder; RS2 to RS4 read folders and blocks of the test's own, so that the
suite never writes into `reserve/`. The tool is reached at the call, by `caught` (decision 86)."""
import hashlib
import importlib
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
MISSING = (ModuleNotFoundError, AttributeError, ImportError)


def call(name, *args):
    def run():
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        return getattr(importlib.import_module("tools.reserve_check"), name)(*args)
    return caught(MISSING, run)


def test_the_reserve_is_decision_16_s():  # RS1
    lines = call("block", (ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
    count = len(lines) if isinstance(lines, list) else lines
    assert (count, call("differences", ROOT / "reserve", lines)) == (27, [])


def made(folder, files):
    for name, data in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
    return [(hashlib.sha256(data).hexdigest(), name) for name, data in files.items()]


def test_a_changed_byte_is_named(tmp_path):  # RS2
    lines = made(tmp_path, {"a.py": b"one\n", "lib/b.py": b"two\n"})
    (tmp_path / "lib" / "b.py").write_bytes(b"twO\n")
    assert call("differences", tmp_path, lines) == ["lib/b.py: differs"]


def test_an_extra_file_and_a_missing_one_are_named(tmp_path):  # RS3
    lines = made(tmp_path / "x", {"a.py": b"one\n"})
    (tmp_path / "x" / "c.py").write_bytes(b"three\n")
    made(tmp_path / "y", {"a.py": b"one\n"})
    gone = lines + [(hashlib.sha256(b"two\n").hexdigest(), "b.py")]
    assert (call("differences", tmp_path / "x", lines), call("differences", tmp_path / "y", gone)) == (
        ["c.py: not in the block"], ["b.py: missing"])


def test_the_block_parses_to_27_lines_and_an_empty_one_fails():  # RS4
    lines = call("block", (ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
    whole = isinstance(lines, list) and len(lines) == 27 and all(len(d) == 64 for d, _ in lines)
    assert (whole, call("block", ""), call("differences", ROOT, [])) == (True, [], ["the block: empty"])
