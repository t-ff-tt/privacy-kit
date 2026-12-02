"""P10's I: the blind reserve in the repository, `reserve/`, byte for byte the frozen one: each file's sha256 against decision
16's block, read from docs/DECISIONS.md itself, so that the record and the check are one source (PLAN.md, 4.1, "After the run,
in P10"; P10's expectation, I). RS1 reads the repository's folder; RS2 to RS4 read folders and blocks of the test's own,
through this module's two functions, so that the suite never writes into `reserve/`; having no red, each is proved by its
mutant (decision 78)."""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def block(decisions):
    """Decision 16's lines, (sha256, path), from its indented block of `<sha256>  <path>` lines."""
    if "\n16. **" not in decisions or "\n17. **" not in decisions:
        return []
    part = decisions[decisions.index("\n16. **"):decisions.index("\n17. **")]
    return re.findall(r"^  ([0-9a-f]{64})  (\S+)$", part, re.M)


def differences(folder, lines):
    """Each listed file whose sha256 differs, each listed file missing, and each file the block does not list."""
    if not lines:
        return ["the block: empty"]
    want = {path: digest for digest, path in lines}
    have = ({p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(folder.rglob("*")) if p.is_file()} if folder.is_dir() else {})
    found = [f"{p}: differs" for p in sorted(want) if p in have and have[p] != want[p]]
    found += [f"{p}: missing" for p in sorted(want) if p not in have]
    found += [f"{p}: not in the block" for p in sorted(have) if p not in want]
    return found


def test_the_reserve_is_decision_16_s():  # RS1
    lines = block((ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
    assert (len(lines), differences(ROOT / "reserve", lines)) == (27, [])


def made(folder, files):
    for name, data in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
    return [(hashlib.sha256(data).hexdigest(), name) for name, data in files.items()]


def test_a_changed_byte_is_named(tmp_path):  # RS2
    lines = made(tmp_path, {"a.py": b"one\n", "lib/b.py": b"two\n"})
    (tmp_path / "lib" / "b.py").write_bytes(b"twO\n")
    assert differences(tmp_path, lines) == ["lib/b.py: differs"]


def test_an_extra_file_and_a_missing_one_are_named(tmp_path):  # RS3
    lines = made(tmp_path / "x", {"a.py": b"one\n"})
    (tmp_path / "x" / "c.py").write_bytes(b"three\n")
    made(tmp_path / "y", {"a.py": b"one\n"})
    gone = lines + [(hashlib.sha256(b"two\n").hexdigest(), "b.py")]
    assert (differences(tmp_path / "x", lines), differences(tmp_path / "y", gone)) == (["c.py: not in the block"], ["b.py: missing"])


def test_the_block_parses_to_27_lines_and_an_empty_one_fails():  # RS4
    lines = block((ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
    assert (len(lines), all(len(d) == 64 for d, _ in lines), block(""), differences(ROOT, [])) == (
        27, True, [], ["the block: empty"])
