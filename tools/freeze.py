"""The freeze of the generators (P1; PLAN.md, 2.12; decision 14).

The sha256 of the five files that make the planted and the clean sets, in
evaluation/frozen.sha256, in shasum's format, so that `shasum -a 256 -c` reads it too.
Without --check, it writes the list, from the files as they are: never by hand. With
--check, it prints each file that changed or is missing, and a list that is not the five
files, and exits 1 on any, and on an empty list, since nothing frozen is a failure. A
re-freeze after P1 is a recorded step of its own, before any detector it would favour.
Usage: python tools/freeze.py [--root DIR] [--check]
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FROZEN = ("evaluation/clean.py", "evaluation/digits.py", "evaluation/filler.py", "evaluation/masked.py", "evaluation/planted.py")
LIST = "evaluation/frozen.sha256"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def problems(root):
    """What differs from the freeze, one line each; None when nothing is frozen."""
    listed = [line.split("  ", 1) for line in (root / LIST).read_text().splitlines()] if (root / LIST).is_file() else []
    if not listed:
        return None
    found = [f"missing: {name}" if not (root / name).is_file() else f"changed: {name}"
             for digest, name in listed if not (root / name).is_file() or sha256(root / name) != digest]
    if [name for _, name in listed] != list(FROZEN):
        found.append("the list is not the frozen files: " + ", ".join(name for _, name in listed))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="freeze")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if not args.check:
        (args.root / LIST).write_text("".join(f"{sha256(args.root / name)}  {name}\n" for name in FROZEN))
        print(f"wrote {LIST}: {len(FROZEN)} files")
        return 0
    found = problems(args.root)
    if found is None:
        print("nothing frozen: an empty list is a failure")
        return 1
    print("\n".join(found + [f"frozen: {len(FROZEN)} files; " + (f"{len(found)} differ{'s' * (len(found) == 1)}" if found else "all match")]))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
