"""Decision 112: each mutant's excerpt occurs once in its file, by the instrument's own count (`tools/mutants.py`,
`excerpt_count`), in seconds, so that an excerpt a step's change left at 0 or at 2 is named at that step's acceptance and in the
CI, before any whole list. Prints each mutant's id and why, never its excerpt.
Usage: python tools/excerpts.py [--root DIR]   (exit 1 on any)"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.mutants import excerpt_count  # noqa: E402


def problems(root=ROOT):
    """Each (id, why) of a mutant of the list whose file is missing or whose excerpt occurs other than once."""
    found = []
    for mutant in json.loads((Path(root) / "tools" / "mutants.json").read_text()):
        path = Path(root) / mutant["file"]
        if not path.is_file():
            found.append((mutant["id"], "its file is missing"))
            continue
        n = excerpt_count(path.read_text(), mutant)
        if n != 1:
            found.append((mutant["id"], f"its excerpt occurs {n} times"))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="excerpts")
    parser.add_argument("--root", type=Path, default=ROOT)
    found = problems(parser.parse_args(argv).root)
    print("\n".join(f"excerpts: {mutant}: {why}" for mutant, why in found) or "excerpts: each occurs once")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
