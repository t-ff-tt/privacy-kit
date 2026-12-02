"""The blind reserve in the repository against decision 16 (PLAN.md, 4.1, "After the run, in P10"; P10's expectation, I;
decision 139): each file of `reserve/` against decision 16's block of `<sha256>  <path>` lines, read from docs/DECISIONS.md
itself, so that the record and the check are one source. Prints each problem by the file's name and why, and the counts;
never a byte of the reserve, not in a failure either.
Usage: python tools/reserve_check.py [--root DIR]   (exit 1 on any difference)"""
import argparse
import hashlib
import re
import sys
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


def main(argv=None):
    parser = argparse.ArgumentParser(description="the reserve against decision 16's sha256")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    lines = block((args.root / "docs" / "DECISIONS.md").read_text(encoding="utf-8"))
    found = differences(args.root / "reserve", lines)
    for problem in found:
        print(f"reserve_check: {problem}")
    print(f"reserve_check: decision 16's lines {len(lines)}; problems {len(found)}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
