"""Decision 112: each mutant's excerpt occurs once in its file, by the instrument's own count (`tools/mutants.py`,
`excerpt_count`), in seconds, so that an excerpt a step's change left at 0 or at 2 is named at that step's acceptance and in the
CI, before any whole list; and, where the root holds its tests, each mutant's case is one of them, by its function's name, so that a test
renamed is named here and not by an error of the whole list (P11's expectation, D). Prints each mutant's id and why, never its excerpt.
Usage: python tools/excerpts.py [--root DIR]   (exit 1 on any)"""
import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.mutants import excerpt_count  # noqa: E402


def names(path):
    """The test functions of a file, those of its classes among them; none where there is no such file."""
    tree = ast.parse(path.read_text()) if path.is_file() else ast.Module([], [])
    return {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def problems(root=ROOT):
    """Each (id, why) of a mutant of the list whose file is missing, whose excerpt occurs other than once, or whose case is no test."""
    listed = json.loads((Path(root) / "tools" / "mutants.json").read_text())
    if not listed:
        return [("the list", "it holds no mutant")]  # an empty list is a failure, as the instrument's own (C-12)
    found, held = [], {}
    for mutant in listed if (Path(root) / "tests").is_dir() else []:
        file, _, case = mutant["kills"].partition("::")
        held.setdefault(file, names(Path(root) / file))
        if case.split("[")[0].split("::")[-1] not in held[file]:
            found.append((mutant["id"], f"its case is no test of {file}"))
    for mutant in listed:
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
    root = parser.parse_args(argv).root
    found = problems(root)
    count = len(json.loads((root / "tools" / "mutants.json").read_text()))
    print("\n".join(f"excerpts: {mutant}: {why}" for mutant, why in found) or f"excerpts: {count} mutants, each occurs once")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
