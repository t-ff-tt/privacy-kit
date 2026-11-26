"""The mutants' script (AGENTS.md, 3.4; PLAN.md, 2.12): no mutant ever lives in the code.

Each mutant of the list switches off or swaps one rule, as a patch to a throwaway copy,
and names the case that must kill it. The script copies the repository's files (tracked,
and untracked but not ignored) into a temporary folder; checks that the list is not
empty and that the suite passes there, unmutated; then, for each mutant, in a fresh copy of
its own, made for it and removed after it, so that nothing a run writes there, bytecode or
anything else, reaches another mutant's (decision 51), checks that its excerpt occurs
exactly once in its file and, in a .py file, that the mutant compiles; applies it and runs
its named case: exit 1 is "killed"; exit 0 runs the whole suite, where a failure is "killed
by another case" (a finding) and none is "survived"; any other exit is an error. Only
verdicts are printed.
Usage: python tools/mutants.py [--root DIR] [--list FILE] [--only ID ...]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def environment(cache, home):
    """A copy's suite's environment: its bytecode in a fresh, empty folder of its own, never in a __pycache__ beside the
    code, where a mutant of the same size and the same time of change would run from the unmutated file's bytecode and
    survive unseen; and a home folder of its own, so that a mutant of the suite's own conftest never runs the kit in the
    machine's home folder, where the owner's terms list lives (the expectation of P6, O)."""
    return {**os.environ, "PYTHONPYCACHEPREFIX": cache, "HOME": home}


def pytest(copy, *args):
    with tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args],
                              cwd=copy, env=environment(cache, home), capture_output=True).returncode


def copy_repository(root, copy):
    """The repository's files, tracked and untracked but not ignored, copied into a folder."""
    names = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, check=True).stdout.decode().split("\0")
    for name in names:
        if name and (root / name).is_file():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / name, copy / name)


def verdict(root, mutant):
    """A mutant's verdict, in a fresh copy of its own (decision 51): a child that ignores the
    environment's variables, as the kit run with -I does, writes its bytecode beside the source,
    and in a shared copy the next mutant of the same size would run it."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        copy_repository(root, copy)
        return judged(copy, mutant)


def judged(copy, mutant):
    target = copy / mutant["file"]
    text = target.read_text()
    if text.count(mutant["old"]) != 1:
        return f"error (its excerpt occurs {text.count(mutant['old'])} times)"
    mutated = text.replace(mutant["old"], mutant["new"])
    if target.suffix == ".py":  # a mutant that does not compile would be killed by a syntax error, not by its rule
        try:
            compile(mutated, str(target), "exec")
        except SyntaxError:
            return "error (the mutant does not compile)"
    target.write_text(mutated)
    try:
        code = pytest(copy, mutant["kills"])
        if code == 1:
            return "killed"
        if code != 0:
            return f"error (its case exited {code})"
        return "killed by another case" if pytest(copy) == 1 else "survived"
    finally:
        target.write_text(text)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mutants")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--list", type=Path)
    parser.add_argument("--only", nargs="+")
    args = parser.parse_args(argv)
    listed = json.loads((args.list or args.root / "tools" / "mutants.json").read_text())
    chosen = [m for m in listed if not args.only or m["id"] in args.only]
    if not chosen:
        print("no mutant to run: an empty list is a failure")
        return 1
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder)
        copy_repository(args.root, copy)
        if pytest(copy) != 0:
            print("the suite fails unmutated: no mutant can be judged")
            return 1
        results = [(m["id"], verdict(args.root, m)) for m in chosen]
    killed = sum(result == "killed" for _, result in results)
    print("\n".join([f"{name}: {result}" for name, result in results] + [f"mutants: {len(results)}; killed by their case: {killed}"]))
    return 0 if killed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
