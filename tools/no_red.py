"""The tests with no red, each proved by a mutant (decision 78; AGENTS.md, 3.2 and 3.4).

A red run proves that a test can fail; with no red, only a mutant that dies at the test's own assertion proves it. This tool
finds the test functions new or changed since a base commit, by their own body or by a module-level constant of their file
that they read; takes out those that failed in the step's red record (its `FAILED` and `ERROR` lines, a parametrized test by
its function); asks the list of mutants for one that names each of the rest; and runs `tools/mutants.py --reasons` on every
mutant that names them, each of which must die at an assertion of its own case. A test with no mutant, a mutant that dies
elsewhere, or a red record with no failure fails it, with exit 1, and so does a test that pytest collects and this tool does not
read, one in a class, in a subfolder of tests/ or in another form, by its file (P11's expectation, D). Prints test names and counts, never a value.
Several red records count as one, an earlier step's ended at its own commit, `--head` (decision 78, (b)).
Usage: python tools/no_red.py <base commit> <red record>... [--head COMMIT] [--root DIR]
"""
import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.mutants import collected  # noqa: E402

FAILED = re.compile(r"^FAILED (tests/[^\s:]+\.py)::([A-Za-z0-9_]+)(?:\[[^\]]*\])?(?: - (?P<reason>.*))?$", re.M)
ASSERTION = re.compile(r"AssertionError(?::.*)?")  # the class whole: no other class, and no reason pytest cut, is a red (decision 86)


def functions(folder):
    """Each test function's AST, by (file, name); each module-level constant's, by (file, name); and, by (file, constant),
    the test functions that read it."""
    bodies, constants, readers = {}, {}, {}
    for path in sorted((Path(folder) / "tests").glob("test_*.py")):
        name = f"tests/{path.name}"
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        constants[(name, target.id)] = ast.dump(node.value)
            elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                bodies[(name, node.name)] = ast.dump(node)
                for read in {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}:
                    readers.setdefault((name, read), set()).add(node.name)
    return bodies, constants, readers


def unread(folder):
    """The test files that `functions` does not read whole, each with its why, by what pytest itself collects; None when it could not."""
    ids, found = collected(Path(folder)), set()
    if ids is None:
        return None
    for case in {i.split("[", 1)[0] for i in ids} - {"::".join(key) for key in functions(folder)[0]}:
        name = case.split("::", 1)[0]
        found.add(f"{name}: in " + ("a subfolder" if name.count("/") > 1 else "a class" if case.count("::") > 1 else "another form"))
    return sorted(found)


def at(root, commit, read=functions, paths=("tests",)):
    """The tests' functions, constants and readers, or what another reader of the folder gives, as a commit holds them; its whole tree with no path."""
    with tempfile.TemporaryDirectory() as folder:
        archive = subprocess.run(["git", "-C", str(root), "archive", commit, *paths], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", folder], input=archive, check=True)
        return read(folder)


def touched(root, base, head=None):
    """The test functions new or changed from the base to the head (a commit, or the working tree): by their own body, or by a
    constant of their file they read."""
    old_bodies, old_constants, _ = at(root, base)
    bodies, constants, readers = at(root, head) if head else functions(root)
    found = {key for key, body in bodies.items() if old_bodies.get(key) != body}
    for (file, constant), value in constants.items():
        if old_constants.get((file, constant)) != value:
            found |= {(file, test) for test in readers.get((file, constant), set())}
    return found


def red(record):
    """The test functions that failed at their assertion in a red record: a `FAILED` line, never an `ERROR` one, a fixture's or
    a teardown's (decision 96), whose reason is `AssertionError`, whole; a
    line with no reason, a cut one or another class proves nothing (decision 86), its test then needing a mutant. A
    parametrized test counts by its function (decision 78)."""
    return {(m.group(1), m.group(2)) for m in FAILED.finditer(record)
            if m.group("reason") is not None and ASSERTION.fullmatch(m.group("reason").rstrip())}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="no_red")
    parser.add_argument("base")
    parser.add_argument("records", type=Path, nargs="+")
    parser.add_argument("--head", help="the step's end, when it is not the working tree")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    reds = [(record, red(record.read_text())) for record in args.records]
    empty = [record.name for record, found in reds if not found]  # each record, never their union alone (decision 79)
    if empty:
        print("\n".join(f"no_red: a red record lists no failure: {name}" for name in empty))
        return 1
    hidden = at(args.root, args.head, unread, ()) if args.head else unread(args.root)
    if hidden is None:
        print("no_red: pytest could not collect the tests: none is judged")
        return 1
    if hidden:
        print("\n".join(f"no_red: tests this tool does not read: {name}" for name in hidden))
        return 1
    failed = set().union(*(found for _, found in reds))
    changed = touched(args.root, args.base, args.head)
    no_red = sorted(changed - failed)
    listed = json.loads((args.root / "tools" / "mutants.json").read_text())
    naming = {test: [m["id"] for m in listed if tuple(re.sub(r"\[.*\]$", "", m["kills"]).split("::")) == test] for test in no_red}
    missing = [test for test in no_red if not naming[test]]
    print(f"no_red: {len(changed)} tests new or changed since the base; with no red: {len(no_red)}; with no mutant: {len(missing)}")
    if missing:
        print("\n".join(f"no_red: no mutant names {file}::{test}" for file, test in missing))
        return 1
    ids = [mutant for test in no_red for mutant in naming[test]]
    if not ids:
        return 0
    done = subprocess.run([sys.executable, str(args.root / "tools" / "mutants.py"), "--root", str(args.root), "--reasons", "--only", *ids])
    return done.returncode


if __name__ == "__main__":
    sys.exit(main())
