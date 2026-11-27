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
With --reasons, each chosen mutant's case, run with line tracebacks in a fresh copy, must exit 1 at an assertion of its own
test file. The mutants are chosen by their ids alone; an id not on the list, or an empty choice, stops the run with exit 1
(the expectation of P6, F12).
Usage: python tools/mutants.py [--root DIR] [--list FILE] [--only ID ...] [--reasons]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN_CONFIG = ".privacy-kit/"  # the repository's own configuration, with the owner's identity: no file of the kit's (P6, F11)
OWN_ASSERTION = "at an assertion of its own case"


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


class NoSource(Exception):
    """A folder that is neither a Git repository nor a copy with its list: its files are never listed (decision 77)."""


LISTED = ".kit-files"  # a copy's list of the kit's own files, written by copy_repository, itself no file of the kit's


def own_files(root):
    """The kit's own files, by their names: one set, Git's, the one the step's commit will carry, the files tracked and the
    new ones that `.gitignore` does not ignore, but the repository's own `.privacy-kit/`, which no copy and no measure takes
    (the expectation of P6, F11); in a repository, by Git; in a copy, by the list copy_repository wrote from that same set, so
    that a file a run leaves in the copy is never the kit's; in a folder with neither, nothing, and an error (decision 77)."""
    if (root / ".git").exists():
        names = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                               capture_output=True, check=True).stdout.decode().split("\0")
    elif (root / LISTED).is_file():
        names = (root / LISTED).read_text().split("\0")
    else:
        raise NoSource("neither a Git repository nor a copy with its list of the kit's files: nothing is listed")
    return [name for name in names if name and name != LISTED and not name.startswith(OWN_CONFIG) and (root / name).is_file()]


def copy_repository(root, copy):
    """The kit's own files copied into a folder, and their list beside them (decision 77)."""
    names = own_files(root)
    for name in names:
        (copy / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, copy / name)
    (copy / LISTED).write_text("\0".join(names))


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


def reason(root, mutant):
    """Whether a mutant's case kills it at an assertion of its own test file: in a fresh copy of its own, its case run with
    line tracebacks (decision 51; the expectation of P6, F12)."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve()
        copy_repository(root, copy)
        target = copy / mutant["file"]
        text = target.read_text()
        if text.count(mutant["old"]) != 1:
            return f"error (its excerpt occurs {text.count(mutant['old'])} times)"
        target.write_text(text.replace(mutant["old"], mutant["new"]))
        with tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
            done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--assert=plain", "--tb=line",
                                   mutant["kills"]],  # plain: an assertion's line, never its values
                                  cwd=copy, env=environment(cache, home), capture_output=True, text=True)
        failing = [line.strip().replace(f"{copy}/", "") for line in done.stdout.splitlines()
                   if re.fullmatch(r"\S+\.py:\d+: \w+.*", line.strip())]
    own = mutant["kills"].split("::")[0]
    at_own = done.returncode == 1 and bool(failing) and all(re.fullmatch(rf"{re.escape(own)}:\d+: AssertionError", line) for line in failing)
    return OWN_ASSERTION if at_own else f"not at its own assertion (exit {done.returncode})"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mutants")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--list", type=Path)
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--reasons", action="store_true", help="say whether each chosen mutant dies at an assertion of its own case")
    args = parser.parse_args(argv)
    listed = json.loads((args.list or args.root / "tools" / "mutants.json").read_text())
    unknown = [name for name in args.only or [] if name not in {m["id"] for m in listed}]
    if unknown:  # a choice never smaller in silence (the expectation of P6, F12)
        print("not on the list: " + ", ".join(unknown))
        return 1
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
        if args.reasons:
            results = [(m["id"], reason(args.root, m)) for m in chosen]
            fine = sum(result == OWN_ASSERTION for _, result in results)
            print("\n".join([f"{name}: {result}" for name, result in results] +
                            [f"mutants: {len(results)}; each at an assertion of its own case: {fine}"]))
            return 0 if fine == len(results) else 1
        results = [(m["id"], verdict(args.root, m)) for m in chosen]
    killed = sum(result == "killed" for _, result in results)
    print("\n".join([f"{name}: {result}" for name, result in results] + [f"mutants: {len(results)}; killed by their case: {killed}"]))
    return 0 if killed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
