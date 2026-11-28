"""The mutants' script (AGENTS.md, 3.4; PLAN.md, 2.12): no mutant ever lives in the code.

Each mutant of the list switches off or swaps one rule, as a patch to a throwaway copy,
and names the case that must kill it. The script copies the repository's files (tracked,
and untracked but not ignored) into a temporary folder; checks that the list is not
empty and that the suite passes there, unmutated; then, for each mutant, in a fresh copy of
its own, made for it and removed after it, so that nothing a run writes there, bytecode or
anything else, reaches another mutant's (decision 51), checks that its excerpt occurs
exactly once in its file and, in a .py file, that the mutant compiles; applies it and runs
its named case: exit 1 is "killed" when the case fell at its own assertions and nothing died on the way that the
unmutated run does not die of, beyond what the mutant declares; exit 0 runs the whole suite, where a failure is "killed by
another case" (a finding) and none is "survived"; any other exit is an error. Only verdicts are printed.
The judgement (AF's expectation, A): before a .py mutant runs, its new text is swept for a name it adds that its module does
not bind (an error, with no run); the copy then gets the observer, appended to `src/privacy_kit/cli.py` and
`src/privacy_kit/engine.py` when they exist, which notes each exception that escapes `run`, by its class and where it was
raised, never its message, and each failed search of the engine; the case runs with line tracebacks, and each failure line
must be an AssertionError or pytest's Failed of its own test file. A note or a failure line that the unmutated run of the same
case does not give, and that the mutant does not declare in its field `declared`, is an error, and so is a declared death that
does not happen. Every pytest run has a limit, past which the verdict is an error. The first check, that the suite passes
unmutated, runs in an observed copy too.
What the instrument sees (decision 88): the kit's two doors, an exception that escapes `run` and a search that fails; the case's
failure line, whose class must be an assertion of its own test file; the form that would hide a fall, a generic `except` in
tests/, refused by tools/broad_except.py, the one helper turning into a value only the types a test names; and the clock, a
death at a test marked `clock` counting only when the unmutated case passes right after, in the same copy. What it does not
see: a test that fails by something that is neither an exception nor the clock. A mutant whose purpose is a fall declares it in
`declared`, as a note or as `<class> at <path>`.
With --reasons, each chosen mutant's case must die at an assertion of its own test file, by the same judgement. The mutants
are chosen by their ids alone; an id not on the list, or an empty choice, stops the run with exit 1 (the expectation of P6, F12).
Usage: python tools/mutants.py [--root DIR] [--list FILE] [--only ID ...] [--reasons] [--case-limit S] [--suite-limit S]
"""
import argparse
import ast
import builtins
import json
import os
import re
import shutil
import signal
import subprocess
import symtable
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.broad_except import OBSERVED, handlers  # noqa: E402  the form check's own finding of a door (decision 89)

OWN_CONFIG = ".privacy-kit/"  # the repository's own configuration, with the owner's identity: no file of the kit's (P6, F11)
OWN_ASSERTION = "at an assertion of its own case"
DECLARED_FALL = "at its declared fall"  # a fall the mutant declares, its purpose (decision 88)
NOTES = ".mutant-observed"  # the observer's notes, at a copy's root; no file of the kit's, since a copy lists its own
LIMITS = {"case": 300.0, "suite": 1800.0}  # seconds for one pytest run of a case, and of the whole suite
ASSERTIONS = ("AssertionError", "Failed")  # a test's own assertion, or pytest.fail
FAILURE = re.compile(r"(\S+\.py):\d+: ([\w.]+).*")  # a line traceback's line: its file, then its class, by its module
REPORTED = re.compile(r"(\d+) (failed|errors?)\b")  # pytest's summary line: the failures and the errors it reports
DOOR = "door: "  # a note of an exception that a door of an observed folder turned into a value (decision 89)
DOOR_NOTE = ('(lambda error, tb=__import__("traceback"), path=__import__("pathlib").Path: open({notes!r}, "a").write('
             '{door!r} + type(error).__name__ + " at " + (path(tb.extract_tb(error.__traceback__)[-1].filename).stem + "." + '
             'tb.extract_tb(error.__traceback__)[-1].name if error.__traceback__ else "?") + "\\n"))(__import__("sys").exc_info()[1])')
COMPOUND = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.TryStar, ast.Match,
            ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)  # a statement no note can be joined to by a semicolon
OBSERVERS = {  # appended to a throwaway copy alone, after the mutant: the kit never holds them
    "src/privacy_kit/cli.py": '''


# Appended by tools/mutants.py to this throwaway copy alone (AF): the observer of every exception that escapes a mode, by a
# context that lets it go on, so that the copy holds no generic except of its own (decision 89).
def _observed_run(run=run):
    import pathlib as _pathlib
    import traceback as _traceback

    class Watch:
        def __enter__(self):
            return self

        def __exit__(self, kind, error, trace):
            if error is not None:
                frames = _traceback.extract_tb(trace)
                where = f"{_pathlib.Path(frames[-1].filename).stem}.{frames[-1].name}" if frames else "?"
                with open(_pathlib.Path(__file__).resolve().parents[2] / ".mutant-observed", "a") as handle:
                    handle.write(f"{type(error).__name__} at {where}\\n")
            return False

    def observed(*args, **kwargs):
        with Watch():
            return run(*args, **kwargs)
    return observed


run = _observed_run()
''',
    "src/privacy_kit/engine.py": '''


# Appended by tools/mutants.py to this throwaway copy alone (AF): the observer of every failed search.
def _observed_search(search=Engine.search):
    import pathlib as _pathlib

    def observed(self, *args, **kwargs):
        hits, why = search(self, *args, **kwargs)
        if why == "failed":
            with open(_pathlib.Path(__file__).resolve().parents[2] / ".mutant-observed", "a") as handle:
                handle.write("failed search\\n")
        return hits, why
    return observed


Engine.search = _observed_search()
'''}


KEPT = ("PATH", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE")  # of the machine's environment, what the suite needs (decision 91)


def environment(cache, home):
    """A copy's suite's environment: its bytecode in a fresh, empty folder of its own, never in a __pycache__ beside the
    code, where a mutant of the same size and the same time of change would run from the unmutated file's bytecode and
    survive unseen; a home folder of its own, so that a mutant of the suite's own conftest never runs the kit in the
    machine's home folder, where the owner's terms list lives (the expectation of P6, O); and, of the machine's environment,
    only the list above, so that no switch (`CI`, `BUILD_NUMBER`, `PY_COLORS`, `FORCE_COLOR`, `PYTEST_ADDOPTS`) changes the
    form of the output the instrument reads. One function for the first check, every trial, the unmutated run and the
    clock's confirmation, so that a variable the suite needs and the list leaves out stops the first check (decision 91)."""
    return {**{name: os.environ[name] for name in KEPT if name in os.environ}, "PYTHONPYCACHEPREFIX": cache, "HOME": home}


def limited(command, cwd, env, limit):
    """A command's exit code and its standard output, or None past its limit, its whole process group killed, so that nothing
    it started keeps running."""
    child = subprocess.Popen(command, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                             start_new_session=True)
    try:
        out, _ = child.communicate(timeout=limit)
        return child.returncode, out
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.communicate()
        return None, ""


def pytest(copy, *args, limit=None):
    """A pytest run in a copy: its exit code, or None past its limit."""
    with tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
        return limited([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], copy,
                       environment(cache, home), limit or LIMITS["suite"])[0]


def observe(copy):
    """The observer appended to a copy's kit files, where they exist; and, at each generic `except` of an observed folder,
    found by the form check's own function, a note of the exception it handles, by its class and where it was raised, written
    to the copy's notes by their whole path, so that a child run from another folder notes it too (decision 89)."""
    for name, text in OBSERVERS.items():
        if (copy / name).is_file():
            with open(copy / name, "a") as handle:
                handle.write(text)
    note = DOOR_NOTE.format(notes=str(copy / NOTES), door=DOOR).encode()
    for folder in OBSERVED:
        for path in sorted((copy / folder).glob("*.py")):
            lines = path.read_bytes().split(b"\n")
            firsts = [handler.body[0] for handler, _ in handlers(path.read_text())]
            for first in sorted(firsts, key=lambda node: (node.lineno, node.col_offset), reverse=True):
                row, col = first.lineno - 1, first.col_offset
                if isinstance(first, COMPOUND):
                    lines.insert(row, lines[row][:col] + note)
                else:
                    lines[row] = lines[row][:col] + note + b"; " + lines[row][col:]
            path.write_bytes(b"\n".join(lines))


def unbound(source, name):
    """The names a module's code reads as globals that the module does not bind and the builtins do not hold."""
    module = symtable.symtable(source, name, "exec")
    bound = {s.get_name() for s in module.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    read, tables = set(), [module]
    while tables:
        table = tables.pop()
        tables += table.get_children()
        for symbol in table.get_symbols():
            if symbol.is_referenced() and (table is module or symbol.is_global()):
                read.add(symbol.get_name())
    return {n for n in read if n not in bound and not hasattr(builtins, n)}


def trial(copy, case, limit):
    """A case's run in an observed copy, with line tracebacks: its exit code (None past its limit), its failure lines as
    (file, class), each read at a line's start, the observer's notes, and the failures and the errors pytest reports."""
    with tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
        code, out = limited([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:warnings", "--show-capture=no",
                             "--assert=plain", "--tb=line", case], copy, environment(cache, home), limit)  # a warning and a
#                            case's own output are no fall: only the failure lines are read
    lines = out.splitlines()
    failures = [(where(m.group(1), copy), m.group(2).rsplit(".", 1)[-1]) for m in  # the class, past its module's name; at a
                (FAILURE.fullmatch(line.rstrip()) for line in lines) if m]  # line's start, so a message's next line is none
    told = {kind.rstrip("s"): int(n) for n, kind in REPORTED.findall(lines[-1] if lines else "")}
    notes = set((copy / NOTES).read_text().splitlines()) if (copy / NOTES).exists() else set()
    return code, failures, notes, (told.get("failed", 0), told.get("error", 0))


def where(path, copy):
    """A failure line's file: from the copy's root, or a file's name alone outside the copy (the standard library's)."""
    return path.replace(f"{copy}/", "") if path.startswith(f"{copy}/") else Path(path).name


def unmutated(root, case, limit):
    """The same case's run in an observed copy with no mutant: the baseline of its notes and its failure lines."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve()
        copy_repository(root, copy)
        observe(copy)
        return trial(copy, case, limit)


def judgement(root, mutant, code, failures, notes, reported, limit):
    """Why a case's exit 1 is no kill, or None, the one rule for every reading of a run, the verdict's and --reasons' (decision
    89): pytest reported no failure, or one it reported was not read (an error, or a crash line in no file's form); a failure
    line that is no assertion of its own test file, or a note, that the unmutated run does not give and the mutant does not
    declare; or a declared death that did not happen."""
    failed, errors = reported
    if not failed + errors:
        return "exit 1 with no failure reported"
    if errors or failed != len(failures):
        return "a failure pytest reported, not read"
    own = mutant["kills"].split("::")[0]
    stray = [f for f in failures if not (f[0] == own and f[1] in ASSERTIONS)]
    declared = set(mutant.get("declared") or [])
    if stray or notes:
        _, base_failures, base_notes, _ = unmutated(root, mutant["kills"], limit)
        new = [f for f in stray if f not in base_failures]
        undeclared = [f for f in new if f"{f[1]} at {f[0]}" not in declared]
        if undeclared:
            return f"the case fell by {undeclared[0][1]} at {undeclared[0][0]}"
        notes = (notes - base_notes) | {f"{f[1]} at {f[0]}" for f in new}  # a declared fall counts as its note (decision 88)
    if notes - declared:
        note = sorted(notes - declared)[0]
        return f"a door made it a value: {note[len(DOOR):]}" if note.startswith(DOOR) else f"the kit stopped: {note}"
    if declared - notes:
        return "a declared death did not happen"
    return None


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


def clock(copy, case):
    """Whether a case's test is marked `clock` (decision 88): a test that fails by the machine's time."""
    path, _, name = case.partition("::")
    name = name.split("[")[0]
    try:
        tree = ast.parse((copy / path).read_text())
    except (OSError, SyntaxError):
        return False
    return any(isinstance(node, ast.FunctionDef) and node.name == name and any(
        isinstance(d, ast.Attribute) and d.attr == "clock" for d in node.decorator_list) for node in ast.walk(tree))


def confirmed(root, copy, mutant, limit):
    """A death at a clock's test, confirmed: the unmutated file put back in the same copy, from the root, the case run again,
    and passing."""
    (copy / mutant["file"]).write_text((root / mutant["file"]).read_text())
    return trial(copy, mutant["kills"], limit)[0] == 0


def mutated_copy(root, mutant, copy):
    """The mutant applied to a fresh copy, swept, then observed: None, or why it cannot be judged."""
    copy_repository(root, copy)
    target = copy / mutant["file"]
    text = target.read_text()
    if text.count(mutant["old"]) != 1:
        return f"its excerpt occurs {text.count(mutant['old'])} times"
    mutated = text.replace(mutant["old"], mutant["new"])
    if target.suffix == ".py":  # a mutant that does not compile would be killed by a syntax error, not by its rule
        try:
            compile(mutated, str(target), "exec")
        except SyntaxError:
            return "the mutant does not compile"
        added = sorted(unbound(mutated, str(target)) - unbound(text, str(target)))
        if added:
            return f"its new text names an undefined name: {added[0]}"
    target.write_text(mutated)
    observe(copy)
    return None


def verdict(root, mutant, limits=LIMITS):
    """A mutant's verdict, in a fresh copy of its own (decision 51): a child that ignores the
    environment's variables, as the kit run with -I does, writes its bytecode beside the source,
    and in a shared copy the next mutant of the same size would run it."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve()
        why = mutated_copy(root, mutant, copy)
        if why:
            return f"error ({why})"
        code, failures, notes, reported = trial(copy, mutant["kills"], limits["case"])
        if code is None:
            return "error (past its limit)"
        if code == 1:
            why = judgement(root, mutant, code, failures, notes, reported, limits["case"])
            if why:
                return f"error ({why})"
            return "killed" if not clock(copy, mutant["kills"]) or confirmed(root, copy, mutant, limits["case"]) else "error (the clock)"
        if code != 0:
            return f"error (its case exited {code})"
        suite = pytest(copy, limit=limits["suite"])
        if suite is None:
            return "error (past its limit)"
        return "killed by another case" if suite == 1 else "survived"


def reason(root, mutant, limits=LIMITS):
    """Whether a mutant's case kills it at an assertion of its own test file, by the verdict's judgement: in a fresh copy of
    its own, its case run with line tracebacks (decision 51; the expectation of P6, F12; AF)."""
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve()
        why = mutated_copy(root, mutant, copy)
        if why:
            return f"error ({why})"
        code, failures, notes, reported = trial(copy, mutant["kills"], limits["case"])
        if code is None:
            return "not at its own assertion (past its limit)"
        own = mutant["kills"].split("::")[0]
        why = judgement(root, mutant, code, failures, notes, reported, limits["case"]) if code == 1 else None
        at_own = code == 1 and not why and all(f[0] == own and f[1] in ASSERTIONS for f in failures)  # judged as the verdict
        if at_own and clock(copy, mutant["kills"]) and not confirmed(root, copy, mutant, limits["case"]):
            why = "the clock"
    if why and why.startswith(("the kit stopped", "a door made", "a declared death", "the clock", "a failure pytest",
                               "exit 1 with")):
        return f"not at its own assertion ({why})"
    if code == 1 and not why and not at_own:  # its falls, each declared (decision 88), every failure read (decision 89)
        return DECLARED_FALL
    return OWN_ASSERTION if at_own and not why else f"not at its own assertion (exit {code})"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mutants")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--list", type=Path)
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--reasons", action="store_true", help="say whether each chosen mutant dies at an assertion of its own case")
    parser.add_argument("--case-limit", type=float, default=LIMITS["case"], help="seconds for one run of a mutant's case")
    parser.add_argument("--suite-limit", type=float, default=LIMITS["suite"], help="seconds for one run of the whole suite")
    args = parser.parse_args(argv)
    limits = {"case": args.case_limit, "suite": args.suite_limit}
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
        observe(copy)  # the first check runs observed, the same form as every run it judges
        if pytest(copy, limit=limits["suite"]) != 0:
            print("the suite fails unmutated: no mutant can be judged")
            return 1
        if args.reasons:
            results = [(m["id"], reason(args.root, m, limits)) for m in chosen]
            fine = sum(result in (OWN_ASSERTION, DECLARED_FALL) for _, result in results)
            print("\n".join([f"{name}: {result}" for name, result in results] +
                            [f"mutants: {len(results)}; each at an assertion of its own case: {fine}"]))
            return 0 if fine == len(results) else 1
        results = [(m["id"], verdict(args.root, m, limits)) for m in chosen]
    killed = sum(result == "killed" for _, result in results)
    print("\n".join([f"{name}: {result}" for name, result in results] + [f"mutants: {len(results)}; killed by their case: {killed}"]))
    return 0 if killed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
