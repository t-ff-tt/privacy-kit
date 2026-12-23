"""The check of deleted tests (AGENTS.md, 4.7): compares the test functions of two commits.

Names the tests deleted; the tests changed, with their assertions and their lines,
before and after; and the new skip or xfail marks, told by their names, so that a `skipif`
made a `skip` is new: one over a whole file or a whole class is of each of its tests, and
one that an assigned name holds, of the tests that read that name. A skip inside a fixture
or a helper is not seen. Exits 1 on a deleted test, a test with fewer assertions, a
new mark, a later commit with no test, or a commit this clone does not have, as the zeros
that GitHub gives a branch's first push, since nothing to compare is a failure. A renamed
test shows as deleted: its record goes in the step's expectation, with its replacement.
Usage: python tools/check_tests.py <base> [<head>]    (head: HEAD)
"""
import ast
import subprocess
import sys
from collections import Counter

MARKS = {"skip", "skipif", "xfail", "importorskip"}
USAGE = "usage: python tools/check_tests.py <base> [<head>]"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def known(rev):
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"], capture_output=True).returncode == 0


def marks(node, own):
    """The marks in a piece of code, each by its name: an attribute, as `pytest.mark.skip`, or a name of `own`, the file's imports from pytest."""
    return Counter(n.attr if isinstance(n, ast.Attribute) else own[n.id] for n in ast.walk(node)
                   if isinstance(n, ast.Attribute) and n.attr in MARKS or isinstance(n, ast.Name) and n.id in own)


def over(scope, own):
    """The marks over every test of a file or a class; and those of each other name assigned there, which are of the tests that read it."""
    every, held = sum((marks(node, own) for node in getattr(scope, "decorator_list", [])), Counter()), {}
    for node in scope.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        names = [target.id for target in node.targets if isinstance(target, ast.Name)] if isinstance(node, ast.Assign) else []
        if names and "pytestmark" not in names:
            held.update({name: marks(node, own) for name in names})
        else:
            every += marks(node, own)
    return every, held


def tests(rev):
    """Each test function of a commit, by its id: (its code, its lines, its assertions, its marks)."""
    found = {}
    for path in git("ls-tree", "-r", "--name-only", rev, "--", "tests").split("\n"):
        if not (path.endswith(".py") and path.rsplit("/", 1)[-1].startswith("test_")):
            continue
        tree = ast.parse(git("show", f"{rev}:{path}"))
        own = {alias.asname or alias.name: alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module == "pytest"
               for alias in node.names if alias.name in MARKS}
        everywhere, held = over(tree, own)
        scopes = [(path, tree)] + [(f"{path}::{c.name}", c) for c in tree.body
                                   if isinstance(c, ast.ClassDef) and c.name.startswith("Test")]
        for prefix, scope in scopes:
            here, named = over(scope, own) if scope is not tree else (Counter(), {})
            for f in scope.body:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test"):
                    nodes = list(ast.walk(f))
                    attrs = [n.attr for n in nodes if isinstance(n, ast.Attribute)]
                    asserts = sum(isinstance(n, ast.Assert) for n in nodes) + attrs.count("raises")
                    read = {n.id for n in nodes if isinstance(n, ast.Name)}
                    of_names = sum((found_in for name, found_in in {**held, **named}.items() if name in read), Counter())
                    found[f"{prefix}::{f.name}"] = (ast.dump(f), f.end_lineno - f.lineno + 1, asserts, marks(f, own) + everywhere + here + of_names)
    return found


def main(argv):
    if len(argv) not in (1, 2) or argv[0].startswith("-"):
        print(USAGE, file=sys.stderr)
        return 2
    base, head = argv[0], argv[1] if len(argv) > 1 else "HEAD"
    for rev in (base, head):
        if not known(rev):
            print(f"no commit {rev} in this clone: nothing to compare is a failure")
            return 1
    before, after = tests(base), tests(head)
    lines, bad = [f"tests: {len(before)} before, {len(after)} after"], not after
    if not after:
        lines.append(f"no test in {head}: nothing to compare is a failure")
    for name in sorted(before):
        if name not in after:
            lines.append(f"deleted: {name}")
            bad = True
            continue
        (code0, size0, n0, _), (code1, size1, n1, _) = before[name], after[name]
        if code0 != code1:
            weaker = n1 < n0
            lines.append(f"{'weakened' if weaker else 'changed'}: {name} (assertions {n0} -> {n1}, lines {size0} -> {size1})")
            bad = bad or weaker
    for name in sorted(after):
        if after[name][3] - before.get(name, (None, 0, 0, Counter()))[3]:
            lines.append(f"new skip: {name}")
            bad = True
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
