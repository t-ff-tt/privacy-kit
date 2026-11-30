"""The amendments' form (decision 107): an amendment of an expectation carries no time, its commit holding it, so "amended at"
followed by a time is refused in the expectations from P8 on; the older ones keep their amendments as written, on a short list.
Prints each offender's file and line, never its text. Usage: python tools/amendments.py   (exit 1 on an offender)"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMED = re.compile(r"amended at [0-9]{1,2}:[0-9]{2}", re.I)
OLDER = ("P0", "P1", "P1b", "P1c", "P2", "P3", "P4", "P5", "P6", "P7", "AF", "AF2")  # written before decision 107


def timed(text):
    """The numbers of the lines that hold an amendment with a time."""
    return [n for n, line in enumerate(text.splitlines(), 1) if TIMED.search(line)]


def offenders(root=ROOT):
    """Each (file, line) of an expectation from P8 on that holds an amendment with a time."""
    folder = Path(root) / "docs" / "method" / "expectations"
    return [(path.relative_to(root).as_posix(), n) for path in sorted(folder.glob("*.md")) if path.stem not in OLDER
            for n in timed(path.read_text(encoding="utf-8"))]


if __name__ == "__main__":
    found = offenders()
    print("\n".join(f"{name}:{n}: an amendment with a time (decision 107)" for name, n in found)
          or "amendments: none with a time, from P8 on")
    sys.exit(1 if found else 0)
