"""The form the mutants' instrument forbids (decisions 88 and 89): an `except` that names no type, `Exception` or
`BaseException`, alone or in a tuple, turns any fall into a value that a failure line does not show, so that a mutant could
count as killed by what its test does not check. The check reads every folder whose Python files the mutants' list targets,
read from the list itself; such an `except` passes only at a door the instrument watches: the kit's two doors, each watched
by its observer in tools/mutants.py, and every one in an observed folder, where the observer notes each exception it handles
(decision 89). Lists every other, by file, line and function; exit 1 on any. Prints names and lines only.
Usage: python tools/broad_except.py [--root DIR]
"""
import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROAD = {"Exception", "BaseException"}
DOORS = {("src/privacy_kit/cli.py", "main"): "the kit's root handler: the observer of `run` notes what reaches it",
         ("src/privacy_kit/engine.py", "serve"): "the engine's failed search: the observer of `search` notes it"}
OBSERVED = ("evaluation",)  # the folders whose every generic `except` the observer of tools/mutants.py notes (decision 89)


def broad(source):
    """Each generic `except` of a module's source, as (its line, the function that holds it, or "<module>")."""
    return [(handler.lineno, function) for handler, function in handlers(source)]


def handlers(source):
    """Each generic `except` of a module's source, as its node and the function that holds it, or "<module>"."""
    found = []

    def visit(node, function):
        for child in ast.iter_child_nodes(node):
            name = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else function
            if isinstance(child, ast.ExceptHandler):
                named = set() if child.type is None else {n.id for n in ast.walk(child.type) if isinstance(n, ast.Name)} | {
                    n.attr for n in ast.walk(child.type) if isinstance(n, ast.Attribute)}
                if child.type is None or BROAD & named:
                    found.append((child, function))
            visit(child, name)

    visit(ast.parse(source), "<module>")
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="broad_except")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    listed = json.loads((args.root / "tools" / "mutants.json").read_text(encoding="utf-8"))
    folders = sorted({str(Path(m["file"]).parent) for m in listed if m["file"].endswith(".py")})
    files = sorted(path for folder in folders for path in (args.root / folder).glob("*.py"))
    lines = [f"{name}:{line}: {function}: a generic except" for path in files
             for name in [path.relative_to(args.root).as_posix()] for line, function in broad(path.read_text(encoding="utf-8"))
             if (name, function) not in DOORS and not name.startswith(tuple(f"{folder}/" for folder in OBSERVED))]
    print("\n".join(lines + [f"broad_except: {len(files)} files read; generic excepts: {len(lines)}"]))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
