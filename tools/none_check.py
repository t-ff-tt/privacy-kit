"""The test that cannot fail (AGENTS.md, 3.4; decision 28): which tests pass with every
imported function returning None.

Copies the repository's files, as the mutants' script does, into a throwaway folder;
rewrites every module-level function of the code under test to `return None`; runs the
suite there, with a fresh bytecode folder; and prints the tests that still pass. The code
under test, by default: every .py under src/, evaluation/ and tools/, and the helper
modules directly under tests/, whose names start neither with test_ nor with conftest.
Methods inside classes stay as they are. The suite runs in the mutants' instrument's own
environment, so that no switch of the machine's shortens it; and each test that pytest
collects before the rewrite has to come out judged after it, or it is named: one whose
module fails at its import, or after a stop of the project's own. Exits 1 when a test still
passes, or was never judged, and when nothing was rewritten, no test ran or pytest did not
reach its end, since nothing to check is a failure. Prints only counts and test ids.
Usage: python tools/none_check.py [--root DIR] [--stub PATH ...]
"""
import argparse
import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from mutants import ROOT, collected, copy_repository, environment, own_files


def under_test(copy):
    found = [copy / name for name in sorted(own_files(copy))  # the one source of the kit's own files (decision 77)
             if name.endswith(".py") and name.split("/", 1)[0] in ("src", "evaluation", "tools")]
    return found + [path for path in sorted((copy / "tests").glob("*.py")) if not path.name.startswith(("test_", "conftest"))]


def rewrite(path):
    """Each module-level function of the file returns None; the count of those rewritten."""
    tree = ast.parse(path.read_text())
    functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for node in functions:
        node.body = [ast.Return(ast.Constant(None))]
    path.write_text(ast.unparse(tree))
    return len(functions)


def judged(whole, lines):
    """The tests of `whole` that a line of pytest's summary gives an outcome, a skip's none: `FAILED <id> - <reason>`, where an id may hold ` - ` too."""
    said = [line.partition(" ")[2] for line in lines if line.startswith(("PASSED ", "FAILED ", "ERROR ", "XFAIL ", "XPASS "))]
    return whole & {text[:end] for text in said for end in [len(text), *(m.start() for m in re.finditer(" - ", text))]}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="none_check")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--stub", nargs="+", help="the files to rewrite, relative to the root, in place of the default")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
        copy = Path(folder)
        copy_repository(args.root, copy)
        whole = collected(copy) or set()  # what has to come out judged, by pytest's own collection, before the rewrite
        rewritten = sum(rewrite(path) for path in ([copy / name for name in args.stub] if args.stub else under_test(copy)))
        if not rewritten:
            print("nothing to rewrite: nothing to check is a failure")
            return 1
        # a module that fails at its import under the rewrite is an error, never a pass, and the rest still runs (P5)
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "--continue-on-collection-errors"], cwd=copy,
                              env=environment(cache, home), capture_output=True, text=True)
    lines = done.stdout.splitlines()
    passed, ran = [line.removeprefix("PASSED ") for line in lines if line.startswith("PASSED ")], judged(whole, lines)
    if not ran:
        print("no test ran: nothing to check is a failure")
        return 1
    if done.returncode not in (0, 1):  # interrupted, or an error of its own: the tests it never ran are in no count
        print(f"the suite did not reach its end, pytest's exit {done.returncode}: nothing to check is a failure")
        return 1
    lost = sorted(whole - ran)
    print("\n".join([f"functions rewritten: {rewritten}; tests run: {len(ran)}; tests still passing: {len(passed)}"] + passed
                    + ([f"tests never judged: {len(lost)}"] + lost if lost else [])))
    return 1 if passed or lost else 0


if __name__ == "__main__":
    sys.exit(main())
