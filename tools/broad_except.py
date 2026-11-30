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
DOORS = {("src/privacy_kit/cli.py", "main"): "run",  # the kit's root handler: the observer of `run` notes what reaches it
         ("src/privacy_kit/engine.py", "serve"): "detect"}  # the engine's failed search: the observer of `search` notes it
OBSERVED = ("evaluation",)  # the folders whose every generic `except`, at any depth, the observer of tools/mutants.py notes (decision 89)
FOLDERS = ("tests", "src/privacy_kit", "tools", "evaluation")  # read by rule; the list's folders only add (AF2's item 15)
APART = ("evaluation/sandbox_watch.py",)  # R's watcher, byte for byte (decision 115; P9): only the probes' wrapper runs it,
#                                          never the kit, the harness or a test; its own handlers neither watched nor read


def broad(source):
    """Each generic `except` of a module's source, as (its line, the function that holds it, or "<module>")."""
    return [(handler.lineno, function) for handler, function in handlers(source)]


def calls(node, name):
    """Whether a node's code calls a function of this name by its bare name, as the door's observer wraps it, never as an
    attribute (`subprocess.run`) and never inside a nested function or lambda, which may never run (decision 96)."""
    nested = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
    todo = [] if isinstance(node, nested) else [node]
    while todo:
        n = todo.pop()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name:
            return True
        todo += [c for c in ast.iter_child_nodes(n) if not isinstance(c, nested)]
    return False


def watched(root):
    """The handlers the instrument watches, as {(the file's name from the root, the handler's line)}: one function for the form
    check and the observer (AF2's item 14). At each door of the kit, the one generic `except` whose `try` calls what the door's
    observer wraps, never its whole function; in an observed folder, every generic `except` of every `.py`, at any depth."""
    found = set()
    for folder in OBSERVED:
        for path in sorted(p for p in (root / folder).rglob("*.py") if p.relative_to(root).as_posix() not in APART):
            found |= {(path.relative_to(root).as_posix(), handler.lineno) for handler, _ in handlers(path.read_text(encoding="utf-8"))}
    for (name, function), call in DOORS.items():
        if (root / name).is_file():
            for node in ast.walk(ast.parse((root / name).read_text(encoding="utf-8"))):
                if isinstance(node, ast.FunctionDef) and node.name == function:
                    for tried in (n for n in ast.walk(node) if isinstance(n, ast.Try)):
                        if any(calls(statement, call) for statement in tried.body):
                            found |= {(name, h.lineno) for h in tried.handlers if generic(h)}
    return found


def generic(handler):
    """Whether an `except` names no type, `Exception` or `BaseException`, alone or in a tuple."""
    named = set() if handler.type is None else {n.id for n in ast.walk(handler.type) if isinstance(n, ast.Name)} | {
        n.attr for n in ast.walk(handler.type) if isinstance(n, ast.Attribute)}
    return handler.type is None or bool(BROAD & named)


def handlers(source):
    """Each generic `except` of a module's source, as its node and the function that holds it, or "<module>"."""
    found = []

    def visit(node, function):
        for child in ast.iter_child_nodes(node):
            name = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else function
            if isinstance(child, ast.ExceptHandler) and generic(child):
                found.append((child, function))
            visit(child, name)

    visit(ast.parse(source), "<module>")
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(prog="broad_except")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    listed = json.loads((args.root / "tools" / "mutants.json").read_text(encoding="utf-8"))
    folders = sorted(set(FOLDERS) | {str(Path(m["file"]).parent) for m in listed if m["file"].endswith(".py")})
    files = sorted({path for folder in folders
                    for path in ((args.root / folder).rglob("*.py") if folder in OBSERVED else (args.root / folder).glob("*.py"))
                    if path.relative_to(args.root).as_posix() not in APART})
    allowed = watched(args.root)
    lines = [f"{name}:{line}: {function}: a generic except" for path in files
             for name in [path.relative_to(args.root).as_posix()] for line, function in broad(path.read_text(encoding="utf-8"))
             if (name, line) not in allowed]
    print("\n".join(lines + [f"broad_except: {len(files)} files read; generic excepts: {len(lines)}"]))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
