"""The check of deleted tests (AGENTS.md, 4.7): compares the test functions of two commits.

Names the tests deleted; the tests changed, with their assertions and their lines,
before and after; and the new skip or xfail marks. Exits 1 on a deleted test, a test
with fewer assertions, a new mark, or a later commit with no test, since nothing to
compare is a failure. A renamed test shows as deleted: its record goes in the step's
expectation, with its replacement.
Usage: python tools/check_tests.py <base> [<head>]    (head: HEAD)
"""
import ast
import subprocess
import sys

MARKS = {"skip", "skipif", "xfail", "importorskip"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def tests(rev):
    """Each test function of a commit, by its id: (its code, its lines, its assertions, its marks)."""
    found = {}
    for path in git("ls-tree", "-r", "--name-only", rev, "--", "tests").split("\n"):
        if not (path.endswith(".py") and path.rsplit("/", 1)[-1].startswith("test_")):
            continue
        tree = ast.parse(git("show", f"{rev}:{path}"))
        scopes = [(path, tree)] + [(f"{path}::{c.name}", c) for c in tree.body
                                   if isinstance(c, ast.ClassDef) and c.name.startswith("Test")]
        for prefix, scope in scopes:
            for f in scope.body:
                if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test"):
                    nodes = list(ast.walk(f))
                    attrs = [n.attr for n in nodes if isinstance(n, ast.Attribute)]
                    asserts = sum(isinstance(n, ast.Assert) for n in nodes) + attrs.count("raises")
                    found[f"{prefix}::{f.name}"] = (ast.dump(f), f.end_lineno - f.lineno + 1, asserts,
                                                    sum(a in MARKS for a in attrs))
    return found


def main(argv):
    base, head = argv[0], argv[1] if len(argv) > 1 else "HEAD"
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
        if after[name][3] > before.get(name, (None, 0, 0, 0))[3]:
            lines.append(f"new skip: {name}")
            bad = True
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
