"""The form the mutants' instrument forbids in tests/ (decision 88): an `except` that names no type, `Exception` or
`BaseException`, alone or in a tuple, turns any fall into a value that neither a failure line nor the observer of
tools/mutants.py sees, so that a mutant could count as killed by what its test does not check. Lists each, by file, line and
function, but those on the short list below, each with its reason; exit 1 on any. Prints names and lines only.
Usage: python tools/broad_except.py [--root DIR]
"""
import argparse
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROAD = {"Exception", "BaseException"}
ALLOWED = {}  # (file, function): its reason; none at decision 88, each of the eleven narrowed


def broad(source):
    """Each generic `except` of a module's source, as (its line, the function that holds it, or "<module>")."""
    found = []

    def visit(node, function):
        for child in ast.iter_child_nodes(node):
            name = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else function
            if isinstance(child, ast.ExceptHandler):
                named = set() if child.type is None else {n.id for n in ast.walk(child.type) if isinstance(n, ast.Name)} | {
                    n.attr for n in ast.walk(child.type) if isinstance(n, ast.Attribute)}
                if child.type is None or BROAD & named:
                    found.append((child.lineno, function))
            visit(child, name)

    visit(ast.parse(source), "<module>")
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="broad_except")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    files = sorted((args.root / "tests").glob("*.py"))
    lines = [f"tests/{path.name}:{line}: {function}: a generic except" for path in files
             for line, function in broad(path.read_text(encoding="utf-8")) if (f"tests/{path.name}", function) not in ALLOWED]
    print("\n".join(lines + [f"broad_except: {len(files)} files read; generic excepts: {len(lines)}"]))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
