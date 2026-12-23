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
another case" (a finding) and none is "survived"; any other exit, of the case or of the suite, is an error. Only verdicts are printed.
What stops the tool from judging (P11's expectation, C): a verdict that is no judgement is asked once more, in fresh copies, since what
comes from outside does not come twice alike and the mutant's own error does; the second stands, the first beside it when they differ. A step
of the tool's own that fails, a copy that cannot be written, leaves that mutant "not judged" and the run going on.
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
import importlib.util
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
from tools import measured  # noqa: E402  the line by which an output names its kit (P11, E)
from tools.broad_except import OBSERVED, handlers, watched  # noqa: E402  the form check's own finding of a door (decision 89)

OWN_CONFIG = ".privacy-kit/"  # the repository's own configuration, with the owner's identity: no file of the kit's (P6, F11)
OWN_ASSERTION = "at an assertion of its own case"
DECLARED_FALL = "at its declared fall"  # a fall the mutant declares, its purpose (decision 88)
JUDGED = ("killed", "killed by another case", "survived", OWN_ASSERTION, DECLARED_FALL,
          "not at its own assertion (exit 0)")  # the last, a survivor by its reasons; any other verdict is asked once more (P11, C)
FIRST = "; at first: "  # what goes between the second verdict and the first one's cause
NOTES = ".mutant-observed"  # the observer's notes, at a copy's root; no file of the kit's, since a copy lists its own
LIMITS = {"case": 300.0, "suite": 1800.0}  # seconds for one pytest run of a case, and of the whole suite
GRACE = 2.0  # seconds a run past its limit waits for its pipe once its group is ended, or its child killed (decision 96)
ASSERTIONS = ("AssertionError", "Failed")  # a test's own assertion, or pytest.fail
FAILURE = re.compile(r"(\S+\.py):\d+: ([\w.]+).*")  # a line traceback's line: its file, then its class, by its module
REPORTED = re.compile(r"(\d+) (failed|errors?)\b")  # pytest's summary line: the failures and the errors it reports
DOOR = "door: "  # a note of an exception that a door of an observed folder turned into a value (decision 89)
DOOR_NOTE = ('(lambda error, box=[None]: (box.__setitem__(0, error.__traceback__), [box.__setitem__(0, box[0].tb_next) for _ in '
             'iter(lambda: box[0] is not None and box[0].tb_next is not None, False)], open({notes!r}, "a").write({door!r} + '
             'type(error).__name__ + " at " + (box[0].tb_frame.f_code.co_filename.rsplit("/", 1)[-1].removesuffix(".py") + "." + '
             'box[0].tb_frame.f_code.co_name if box[0] is not None else "?") + "\\n")))(__import__("sys").exc_info()[1])')
# The note walks the traceback with builtins alone, so that a child that puts its own folder first on its path never imports
# that folder's traceback or pathlib (AF2's item 17).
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
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):  # the group already ended, its leader alone left, not reaped (macOS; AF2's item 8)
            child.kill()
        try:
            child.communicate(timeout=GRACE)
        except subprocess.TimeoutExpired:  # a process outside the group still holds the pipe: given up (decision 96)
            pass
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
    marked = {}
    for name, line in watched(copy):  # the form check's own return, one function (AF2's item 14)
        if name.startswith(tuple(f"{folder}/" for folder in OBSERVED)):
            marked.setdefault(name, set()).add(line)
    for name, rows in sorted(marked.items()):
        path = copy / name
        lines = path.read_bytes().split(b"\n")
        firsts = [handler.body[0] for handler, _ in handlers(path.read_text()) if handler.lineno in rows]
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


UNMUTATED_RUNS = {}  # each case's run alone, with no mutant, once a run of the instrument (AF2's item 12)


def unmutated(root, case, limit):
    """The same case's run alone in an observed copy with no mutant: the unmutated record of its exit, its notes and its failure lines;
    one run for each case, kept for the run; one that fell is told to its mutant and never kept for the next (P11, C)."""
    if (root, case) not in UNMUTATED_RUNS:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder).resolve()
            copy_repository(root, copy)
            observe(copy)
            run = trial(copy, case, limit)
        if run[0] != 0:
            return run
        UNMUTATED_RUNS[root, case] = run
    return UNMUTATED_RUNS[root, case]


def judgement(root, mutant, code, failures, notes, reported, limit, copy):
    """Why a case's exit 1 is no kill, or None, the one rule for every reading of a run, the verdict's and --reasons' (decision
    89): pytest reported no failure, or one it reported was not read (an error, or a crash line in no file's form); the same
    case, alone and with no mutant, does not pass (AF2's item 12); a failure line that is no assertion of its own test file, or
    a note, that the unmutated run does not give and the mutant does not declare; a declared death that did not happen; or, at a
    clock's test, the unmutated case not passing right after, in the same copy (decision 88; inside this one rule, AF2's
    item 11)."""
    failed, errors = reported
    if not failed + errors:
        return "exit 1 with no failure reported"
    if errors or failed != len(failures):
        return "a failure pytest reported, not read"
    own = mutant["kills"].split("::")[0]
    stray = [f for f in failures if not (f[0] == own and f[1] in ASSERTIONS)]
    declared = set(mutant.get("declared") or [])
    base_code, base_failures, base_notes, _ = unmutated(root, mutant["kills"], limit)
    if base_code is None:
        return "its unmutated case passed its limit"
    if base_code != 0:
        return "its case fails unmutated, alone"
    if stray or notes:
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
    if clock(root, mutant["kills"]) and not confirmed(root, copy, mutant, limit):
        return "the clock"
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


def still_copy(root, still):
    """The run's still tree (AF2's item 9): the kit's own files copied once, at the start, from the root; every copy of the run
    is taken from it, so that an edit of the root while the run goes on reaches none."""
    copy_repository(root, still)


def copy_repository(root, copy):
    """The kit's own files copied into a folder, and their list beside them (decision 77)."""
    names = own_files(root)
    for name in names:
        (copy / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, copy / name)
    (copy / LISTED).write_text("\0".join(names))


def collected(root, *chosen, limit=LIMITS["suite"]):
    """The ids of the tests of a root as pytest's own collection gives them, the one source of what a test is (AF2's item 6; P11, D); None when it did not
    end well, its exit neither 0 nor 5, none selected."""
    with tempfile.TemporaryDirectory() as cache, tempfile.TemporaryDirectory() as home:
        code, out = limited([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--collect-only", *chosen], root, environment(cache, home), limit)
    return {line.strip() for line in out.splitlines() if "::" in line} if code in (0, 5) else None


CLOCKED = {}  # each root's tests marked `clock`, by pytest's own collection, read once (AF2's item 6)


def clocked(root, limit=LIMITS["suite"]):
    """The ids of the tests marked `clock` (decision 88) in a root, as pytest's own collection selects them, `-m clock`: one
    source, so that a test in a class and a mark written as a call are read as pytest reads them; None when the collection did
    not end well (its exit neither 0 nor 5, none selected), so that the run stops rather than read no test as a clock's
    (decision 96)."""
    if root not in CLOCKED:
        CLOCKED[root] = collected(root, "-m", "clock", limit=limit)
    return CLOCKED[root]


def clock(root, case):
    """Whether a case is a test that fails by the machine's time: its id, or its parameters' ids, among the clock's."""
    return any(found == case or found.startswith((case + "[", case + "::")) for found in clocked(root) or ())


def confirmed(root, copy, mutant, limit):
    """A death at a clock's test, confirmed: the unmutated file put back in the same copy, from the root, the case run again,
    and passing."""
    (copy / mutant["file"]).write_text((root / mutant["file"]).read_text())
    return trial(copy, mutant["kills"], limit)[0] == 0


def excerpt_count(text, mutant):
    """How many times a mutant's excerpt occurs in its file's text; once, or it cannot be judged: one count for the instrument
    and for tools/excerpts.py, which checks the whole list in seconds (decision 112)."""
    return text.count(mutant["old"])


def mutated_copy(root, mutant, copy):
    """The mutant applied to a fresh copy, swept, then observed: None, or why it cannot be judged."""
    copy_repository(root, copy)
    target = copy / mutant["file"]
    text = target.read_text()
    count = excerpt_count(text, mutant)
    if count != 1:
        return f"its excerpt occurs {count} times"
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
            why = judgement(root, mutant, code, failures, notes, reported, limits["case"], copy)
            return f"error ({why})" if why else "killed"
        if code != 0:
            return f"error (its case exited {code})"
        suite = pytest(copy, limit=limits["suite"])
        if suite is None:
            return "error (past its limit)"
        if suite not in (0, 1):  # a suite that died, or stopped, judged nothing (P11, C)
            return f"error (the suite exited {suite})"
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
        why = judgement(root, mutant, code, failures, notes, reported, limits["case"], copy) if code == 1 else None
        at_own = code == 1 and not why and all(f[0] == own and f[1] in ASSERTIONS for f in failures)  # judged as the verdict
    if why and why.startswith(("the kit stopped", "a door made", "a declared death", "the clock", "a failure pytest",
                               "exit 1 with", "its case fails", "its unmutated case")):
        return f"not at its own assertion ({why})"
    if code == 1 and not why and not at_own:  # its falls, each declared (decision 88), every failure read (decision 89)
        return DECLARED_FALL
    return OWN_ASSERTION if at_own and not why else f"not at its own assertion (exit {code})"


def asked(judge, root, mutant, limits):
    """A mutant's verdict by `judge`, asked once more, in fresh copies, when the first judged nothing (P11, C)."""
    said = []
    while len(said) < 2 and (not said or said[0] not in JUDGED):
        try:
            said.append(judge(root, mutant, limits))
        except (OSError, subprocess.SubprocessError) as error:  # the tool's own step, by its class alone
            said.append(f"not judged ({type(error).__name__})")
    return said[-1] if said[0] == said[-1] else said[-1] + FIRST + said[0]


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
    if importlib.util.find_spec("pytest") is None:
        print("this Python has no pytest: no mutant can be judged")
        return 1
    listed = json.loads((args.list or args.root / "tools" / "mutants.json").read_text())
    unknown = [name for name in args.only or [] if name not in {m["id"] for m in listed}]
    if unknown:  # a choice never smaller in silence (the expectation of P6, F12)
        print("not on the list: " + ", ".join(unknown))
        return 1
    chosen = [m for m in listed if not args.only or m["id"] in args.only]
    if not chosen:
        print("no mutant to run: an empty list is a failure")
        return 1
    with tempfile.TemporaryDirectory() as still_folder, tempfile.TemporaryDirectory() as folder:
        still = Path(still_folder).resolve()
        still_copy(args.root, still)  # the tree still by construction: every copy, unmutated run and confirmation from it (AF2's item 9)
        if named := measured.line(still):  # the kit of the copies (P11, E); a stand-in's root holds none
            print(named, flush=True)
        copy = Path(folder)
        copy_repository(still, copy)
        observe(copy)  # the first check runs observed, the same form as every run it judges
        first = pytest(copy, limit=limits["suite"])
        if first is None:
            print("the suite ran past its limit unmutated: no mutant can be judged")
            return 1
        if first != 0:
            print("the suite fails unmutated: no mutant can be judged")
            return 1
        if clocked(still, limits["suite"]) is None:  # read once, at the start, by the run's own limit (decision 96)
            print("the clock's tests could not be read: no mutant can be judged")
            return 1
        judge = reason if args.reasons else verdict
        results = []
        for m in chosen:  # each verdict written as it comes, so that a run stopped midway keeps what it judged (AF2's item 9)
            result = asked(judge, still, m, limits)
            results.append(result.split(FIRST)[0])
            print(f"{m['id']}: {result}", flush=True)
    if args.reasons:
        fine = sum(result in (OWN_ASSERTION, DECLARED_FALL) for result in results)
        print(f"mutants: {len(results)}; each at an assertion of its own case: {fine}")
        return 0 if fine == len(results) else 1
    killed = sum(result == "killed" for result in results)
    print(f"mutants: {len(results)}; killed by their case: {killed}")
    return 0 if killed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
