"""The two tools every step uses: the check of deleted tests and the mutants' script."""
import json
import os
import pwd
import py_compile
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from caught import caught
from tools import mutants
from venvs import make_venv

ROOT = Path(__file__).resolve().parent.parent
GIT = ["git", "-c", "user.name=Kit Test", "-c", "user.email=kit@example.invalid",
       "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
BEFORE = "def test_kept():\n    assert 1\n    assert 2\n\n\ndef test_gone():\n    assert 1\n\n\ndef test_marked():\n    assert 1\n"


def tool(name, *args, cwd):
    return subprocess.run([sys.executable, str(ROOT / "tools" / name), *args], cwd=cwd, capture_output=True, text=True)


def commit(repo, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    subprocess.run([*GIT, "-C", str(repo), "add", "-A"], check=True)
    subprocess.run([*GIT, "-C", str(repo), "commit", "-q", "--allow-empty", "-m", "a step"], check=True)
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


@pytest.fixture
def history(tmp_path):
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    return tmp_path, commit(tmp_path, {"tests/test_a.py": BEFORE})


def test_check_tests_names_a_deleted_test(history):
    repo, base = history
    head = commit(repo, {"tests/test_a.py": BEFORE.replace("def test_gone():\n    assert 1\n\n\n", "")})
    done = tool("check_tests.py", base, head, cwd=repo)
    assert done.returncode == 1 and "deleted: tests/test_a.py::test_gone" in done.stdout.splitlines()


def test_check_tests_names_a_weakened_test(history):
    repo, base = history
    head = commit(repo, {"tests/test_a.py": BEFORE.replace("    assert 2\n", "")})
    done = tool("check_tests.py", base, head, cwd=repo)
    assert done.returncode == 1 and "weakened: tests/test_a.py::test_kept (assertions 2 -> 1, lines 3 -> 2)" in done.stdout


def test_check_tests_names_a_new_skip(history):
    repo, base = history
    head = commit(repo, {"tests/test_a.py": "import pytest\n\n\n" + BEFORE.replace("def test_marked", "@pytest.mark.skip\ndef test_marked")})
    done = tool("check_tests.py", base, head, cwd=repo)
    assert done.returncode == 1 and "new skip: tests/test_a.py::test_marked" in done.stdout.splitlines()


def test_check_tests_passes_an_unchanged_range(history):
    repo, base = history
    done = tool("check_tests.py", base, base, cwd=repo)
    assert (done.returncode, done.stdout) == (0, "tests: 3 before, 3 after\n")


def test_check_tests_fails_with_no_test(tmp_path):
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    head = commit(tmp_path, {"README.md": "no test here\n"})
    done = tool("check_tests.py", head, head, cwd=tmp_path)
    assert done.returncode == 1 and f"no test in {head}: nothing to compare is a failure" in done.stdout


@pytest.fixture
def project(tmp_path):
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "pkg.py").write_text("def double(x):\n    return x * 2\n\n\ndef half(x):\n    return x / 2\n")
    (tmp_path / "test_pkg.py").write_text("from pkg import double, half\n\n\ndef test_double():\n    assert double(2) == 4\n\n\n"
                                          "def test_half_runs():\n    half(2)\n\n\ndef test_half():\n    assert half(4) == 2\n")
    mutants = [("killed", "test_double", "x * 2", "x * 3"), ("survived", "test_half", "x / 2", "x / 2 + 0"),
               ("by-another", "test_half_runs", "x / 2", "x / 4"), ("no-such-case", "test_missing", "x * 2", "x * 3")]
    (tmp_path / "mutants.json").write_text(json.dumps(
        [{"id": i, "kills": f"test_pkg.py::{k}", "file": "pkg.py", "old": o, "new": n} for i, k, o, n in mutants]))
    return tmp_path


def test_mutants_reports_each_verdict(project):
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), cwd=project)
    assert done.returncode == 1 and done.stdout.splitlines() == [
        "killed: killed", "survived: survived", "by-another: killed by another case",
        "no-such-case: error (its case exited 4)", "mutants: 4; killed by their case: 1"]


def test_mutants_passes_when_each_is_killed_by_its_case(project):
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), "--only", "killed", cwd=project)
    assert (done.returncode, done.stdout) == (0, "killed: killed\nmutants: 1; killed by their case: 1\n")


def test_mutants_refuses_a_mutant_that_does_not_compile(project):
    (project / "test_lazy.py").write_text("def test_double_lazily():\n    from pkg import double\n    assert double(2) == 4\n")
    (project / "broken.json").write_text(json.dumps([{"id": "broken", "kills": "test_lazy.py::test_double_lazily",
                                                        "file": "pkg.py", "old": "    return x * 2\n", "new": ""}]))
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "broken.json"), cwd=project)
    assert (done.returncode, done.stdout) == (1, "broken: error (the mutant does not compile)\nmutants: 1; killed by their case: 0\n")


def same_size_mutant(project):
    """pkg.py rewritten with a mutant of the same size, its time of change forced back."""
    source, before = project / "pkg.py", (project / "pkg.py").stat()
    source.write_text(source.read_text().replace("x * 2", "x * 3"))
    os.utime(source, ns=(before.st_atime_ns, before.st_mtime_ns))


def test_runner_ignores_bytecode_beside_the_source(project, monkeypatch):
    monkeypatch.delenv("PYTHONPYCACHEPREFIX", raising=False)
    py_compile.compile(str(project / "pkg.py"), cfile=str(project / "__pycache__" / f"pkg.{sys.implementation.cache_tag}.pyc"),
                       doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
    same_size_mutant(project)
    assert mutants.pytest(project, "test_pkg.py::test_double") == 1


def test_runner_never_reuses_bytecode_between_runs(project, monkeypatch):
    monkeypatch.delenv("PYTHONPYCACHEPREFIX", raising=False)
    assert mutants.pytest(project, "test_pkg.py::test_double") == 0
    same_size_mutant(project)
    assert mutants.pytest(project, "test_pkg.py::test_double") == 1


@pytest.fixture
def checked(tmp_path):
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "pkg.py").write_text("def double(x):\n    return x * 2\n")
    (tmp_path / "test_pkg.py").write_text("from pkg import double\n\n\ndef test_double():\n    assert double(2) == 4\n")
    return tmp_path


def none_check(project, *stub):
    return tool("none_check.py", "--root", str(project), "--stub", *stub, cwd=project)


def test_none_check_passes_when_every_test_can_fail(checked):
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout) == (0, "functions rewritten: 1; tests run: 1; tests still passing: 0\n")


def test_none_check_names_a_test_that_cannot_fail(checked):
    with (checked / "test_pkg.py").open("a") as handle:
        handle.write("\n\ndef test_runs():\n    double(2)\n")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout.splitlines()) == (1, [
        "functions rewritten: 1; tests run: 2; tests still passing: 1", "test_pkg.py::test_runs"])


def test_none_check_fails_with_nothing_to_rewrite(checked):
    (checked / "data.py").write_text("LIMIT = 2\n")
    done = none_check(checked, "data.py")
    assert (done.returncode, done.stdout) == (1, "nothing to rewrite: nothing to check is a failure\n")


def test_none_check_fails_when_no_test_runs(checked):
    (checked / "test_pkg.py").unlink()
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout) == (1, "no test ran: nothing to check is a failure\n")


def test_none_check_runs_past_a_collection_error(checked):  # NC1, the expectation of P5, its note of 16:30; NE8, of P11: the test of a module that fails at its import is named
    (checked / "test_built.py").write_text("from pkg import double\n\nBUILT = double(1) + 1\n\n\ndef test_built():\n    assert BUILT == 3\n")
    with (checked / "test_pkg.py").open("a") as handle:
        handle.write("\n\ndef test_runs():\n    double(2)\n")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout.splitlines()) == (1, [
        "functions rewritten: 1; tests run: 2; tests still passing: 1", "test_pkg.py::test_runs", "tests never judged: 1", "test_built.py::test_built"])


@pytest.fixture
def child_project(tmp_path):
    """A project whose cases run its code in a child Python with -I, which reads no PYTHON* variable and
    so writes its bytecode beside the source; its own conftest.py fixes the source's time of change at
    every run, so that a mutant of the same size always finds the bytecode of the one before it."""
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "pkg.py").write_text("def double(x):\n    return x * 2\n")
    (tmp_path / "conftest.py").write_text("import os\nos.utime('pkg.py', (1_000_000_000, 1_000_000_000))\n")
    child = ("import subprocess, sys\n\n\ndef doubled():\n    code = \"import sys; sys.path.insert(0, '.'); from pkg import double; print(double(2))\"\n"
             "    return subprocess.run([sys.executable, '-I', '-c', code], capture_output=True, text=True).stdout.strip()\n\n\n"
             "def test_not_six():\n    assert doubled() != '6'\n\n\ndef test_not_ten():\n    assert doubled() != '10'\n")
    (tmp_path / "test_child.py").write_text(child)
    (tmp_path / "mutants.json").write_text(json.dumps(
        [{"id": i, "kills": f"test_child.py::{k}", "file": "pkg.py", "old": "x * 2", "new": n}
         for i, k, n in (("six", "test_not_six", "x * 3"), ("ten", "test_not_ten", "x * 5"))]))
    return tmp_path


def test_mutants_share_no_state_between_mutants(child_project):  # M1, the expectation of P3; decision 51
    done = tool("mutants.py", "--root", str(child_project), "--list", str(child_project / "mutants.json"), cwd=child_project)
    assert (done.returncode, done.stdout) == (0, "six: killed\nten: killed\nmutants: 2; killed by their case: 2\n")


def test_each_copys_suite_runs_in_a_home_of_its_own(tmp_path):  # MU1 of P6's expectation: never the account's home folder
    env = mutants.environment(str(tmp_path / "cache"), str(tmp_path / "home"))
    account = pwd.getpwuid(os.getuid()).pw_dir
    assert (env["HOME"], env["PYTHONPYCACHEPREFIX"], env["HOME"] != account) == (str(tmp_path / "home"), str(tmp_path / "cache"), True)


# the kill's reasons, inside the kit (the expectation of P6, its note "The kill's reasons"; F12)

def test_reasons_names_a_kill_at_its_own_assertion(project):  # KR1
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), "--reasons", "--only", "killed", cwd=project)
    assert (done.returncode, done.stdout) == (0, "killed: at an assertion of its own case\nmutants: 1; each at an assertion of its own case: 1\n")


def test_reasons_refuses_an_id_not_on_the_list(project):  # KR2
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), "--reasons", "--only", "absent-id", cwd=project)
    assert (done.returncode, done.stdout) == (1, "not on the list: absent-id\n")


def test_a_run_refuses_an_id_not_on_the_list(project):  # KR3
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), "--only", "killed", "absent-id", cwd=project)
    assert (done.returncode, done.stdout) == (1, "not on the list: absent-id\n")


def test_reasons_names_a_mutant_its_case_does_not_kill(project):  # KR4
    done = tool("mutants.py", "--root", str(project), "--list", str(project / "mutants.json"), "--reasons", "--only", "survived", cwd=project)
    assert (done.returncode, done.stdout) == (1, "survived: not at its own assertion (exit 0)\nmutants: 1; each at an assertion of its own case: 0\n")


# What stops a tool from judging is said, and is never a pass (the expectation of P11, B, C and D)

def test_check_tests_says_a_base_that_is_no_commit(history):  # ZB1: the zeros GitHub gives a branch's first push
    repo, base = history
    zero = "0" * 40
    done = tool("check_tests.py", zero, base, cwd=repo)
    assert (done.returncode, done.stdout.splitlines()) == (1, [f"no commit {zero} in this clone: nothing to compare is a failure"])


@pytest.mark.parametrize("args", [(), ("--help",)], ids=["none", "help"])
def test_check_tests_says_its_usage(history, args):  # ZB2
    done = tool("check_tests.py", *args, cwd=history[0])
    assert (done.returncode, done.stdout, done.stderr) == (2, "", "usage: python tools/check_tests.py <base> [<head>]\n")


@pytest.mark.parametrize("skipped", ['pytestmark = pytest.mark.skip(reason="x")', 'pytest.skip("x", allow_module_level=True)',
                                     'from pytest import skip\n\nskip("x", allow_module_level=True)'], ids=["mark", "call", "imported"])
def test_check_tests_names_each_test_of_a_file_skipped_whole(history, skipped):  # ZB3
    repo, base = history
    head = commit(repo, {"tests/test_a.py": f"import pytest\n\n{skipped}\n\n\n{BEFORE}"})
    done = tool("check_tests.py", base, head, cwd=repo)
    assert (done.returncode, done.stdout.splitlines()) == (1, ["tests: 3 before, 3 after"] + [
        f"new skip: tests/test_a.py::test_{name}" for name in ("gone", "kept", "marked")])


def test_check_tests_names_a_mark_made_a_skip(tmp_path):  # ZB3: the marks are as many as before, and one of them is another
    subprocess.run([*GIT, "init", "-q", str(tmp_path)], check=True)
    base, head = (commit(tmp_path, {"tests/test_a.py": f"import pytest\n\npytestmark = pytest.mark.{mark}\n\n\n{BEFORE}"})
                  for mark in ('skipif(False, reason="x")', 'skip(reason="x")'))
    done = tool("check_tests.py", base, head, cwd=tmp_path)
    assert (done.returncode, done.stdout.splitlines()[1:]) == (1, [f"new skip: tests/test_a.py::test_{name}" for name in ("gone", "kept", "marked")])


def test_check_tests_names_only_the_tests_that_read_a_skipped_parameter(history):  # ZB4
    repo, _ = history
    text = "import pytest\n\nCASES = [1, {}]\n\n\n" "@pytest.mark.parametrize('n', CASES)\ndef test_reads(n):\n    assert n\n\n\n" + BEFORE
    base, head = (commit(repo, {"tests/test_a.py": text.format(two)}) for two in ("2", 'pytest.param(2, marks=pytest.mark.skip(reason="x"))'))
    done = tool("check_tests.py", base, head, cwd=repo)
    assert (done.returncode, done.stdout.splitlines()[1:]) == (1, ["new skip: tests/test_a.py::test_reads"])


ONCE = '''import os
import signal
from pathlib import Path


def once(when):
    """Ends this pytest from outside, the first time alone that `when` holds."""
    mark = Path({mark!r})
    if when and not mark.exists():
        mark.write_text("")
        os.kill(os.getpid(), signal.SIGKILL)
'''
EVEN = "from pkg import double\n\n\ndef test_even():\n    assert double(2) % 2 == 0\n"  # the one case that the defect lets by
ENDED = "from once import once\nfrom pkg import double\n\n\ndef test_double(request):\n    once({when})\n    assert double(2) == 4\n"
OUTSIDE = "from once import once\nfrom pkg import double\n\n\ndef test_outside():\n    once(double(2) != 4)\n"
STOPPED = "import pytest\n\nfrom pkg import double\n\n\ndef test_stopped():\n    if double(2) != 4:\n        pytest.exit('x', returncode=3)\n"


def doubled(folder, tests, *listed):
    """A project of one function, with these test files and a list of mutants, each (its id, its case), all of the same defect."""
    subprocess.run([*GIT, "init", "-q", str(folder)], check=True)
    files = {"pkg.py": "def double(x):\n    return x * 2\n", "once.py": ONCE.format(mark=str(folder.parent / "once")), **tests}
    for name, text in files.items():
        (folder / name).write_text(text)
    (folder / "mutants.json").write_text(json.dumps(
        [{"id": i, "kills": k, "file": "pkg.py", "old": "x * 2", "new": "x * 3"} for i, k in listed]))
    return folder


def judged(folder, python=sys.executable):
    done = subprocess.run([str(python), str(ROOT / "tools" / "mutants.py"), "--root", str(folder), "--list", str(folder / "mutants.json")],
                          capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines()


def test_a_suite_ended_from_outside_is_asked_again(tmp_path):  # MD1
    folder = doubled(tmp_path / "p", {"test_a.py": EVEN, "test_b.py": ENDED.format(when=False), "test_c.py": OUTSIDE}, ("m", "test_a.py::test_even"))
    assert judged(folder) == (1, ["m: killed by another case; at first: error (the suite exited -9)", "mutants: 1; killed by their case: 0"])


def test_a_suite_that_stops_is_an_error_never_a_survivor(tmp_path):  # MD2
    folder = doubled(tmp_path / "p", {"test_a.py": EVEN, "test_c.py": STOPPED}, ("m", "test_a.py::test_even"))
    assert judged(folder) == (1, ["m: error (the suite exited 3)", "mutants: 1; killed by their case: 0"])


def test_a_case_ended_from_outside_is_asked_again(tmp_path):  # MD3
    folder = doubled(tmp_path / "p", {"test_a.py": ENDED.format(when="double(2) != 4")}, ("m", "test_a.py::test_double"))
    assert judged(folder) == (0, ["m: killed; at first: error (its case exited -9)", "mutants: 1; killed by their case: 1"])


def test_an_unmutated_run_that_fell_is_not_kept(tmp_path):  # MD4: ended where the case runs alone and unmutated, never in the first check
    folder = doubled(tmp_path / "p", {"test_a.py": ENDED.format(when="double(2) == 4 and len(request.session.items) == 1"), "test_b.py": EVEN},
                     ("one", "test_a.py::test_double"), ("two", "test_a.py::test_double"))
    assert judged(folder) == (0, ["one: killed; at first: error (its case fails unmutated, alone)", "two: killed",
                                  "mutants: 2; killed by their case: 2"])


def test_a_step_of_the_tool_s_own_that_fails_judges_nothing_and_goes_on(tmp_path, monkeypatch, capsys):  # MD5, in process
    folder = doubled(tmp_path / "p", {"test_a.py": ENDED.format(when=False)}, ("one", "test_a.py::test_double"), ("two", "test_a.py::test_double"))
    real = mutants.mutated_copy

    def refused(root, mutant, copy):
        if mutant["id"] == "one":
            raise OSError(28, "no space left")
        return real(root, mutant, copy)
    monkeypatch.setattr(mutants, "mutated_copy", refused)
    code = caught((OSError,), lambda: mutants.main(["--root", str(folder), "--list", str(folder / "mutants.json")]))
    assert (code, capsys.readouterr().out.splitlines()) == (1, ["one: not judged (OSError)", "two: killed", "mutants: 2; killed by their case: 1"])


def test_a_python_with_no_pytest_is_said(tmp_path):  # MD6
    folder = doubled(tmp_path / "p", {"test_a.py": EVEN}, ("m", "test_a.py::test_even"))
    assert judged(folder, make_venv(tmp_path / "venv")) == (1, ["this Python has no pytest: no mutant can be judged"])


def test_the_shared_copy_s_mutant_dies_and_leaves_nothing(child_project, tmp_path_factory):  # MD7: M1's case under the mutant that it kills
    mutant = next(m for m in json.loads((ROOT / "tools" / "mutants.json").read_text()) if m["id"] == "mutants-shared-copy")
    planted, machine = tmp_path_factory.mktemp("planted"), tmp_path_factory.mktemp("machine")
    shutil.copytree(ROOT / "tools", planted / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    text = (planted / mutant["file"]).read_text()
    (planted / mutant["file"]).write_text(text.replace(mutant["old"], mutant["new"]))
    done = subprocess.run([sys.executable, str(planted / mutant["file"]), "--root", str(child_project), "--list",
                           str(child_project / "mutants.json")], env={**os.environ, "TMPDIR": str(machine)}, capture_output=True, text=True)
    assert (text.count(mutant["old"]), done.stdout.splitlines()[-1:], sorted(path.name for path in machine.iterdir())) == (
        1, ["mutants: 2; killed by their case: 1"], [])  # it ran to its end, and one of the two is no longer killed by its case


LATE = "from pathlib import Path\n\nfrom pkg import double\n\nMARK = Path({mark!r})\n\n\ndef test_double():\n    seen = MARK.exists()\n    if double(2) != 4:\n" \
       "        MARK.write_text('')\n    assert double(2) == 4 or not seen\n"


def test_a_survivor_is_asked_once_with_its_reasons_too(tmp_path):  # MD8: a case that passes under its mutant, and would fall at a second asking
    folder = doubled(tmp_path / "p", {"test_a.py": LATE.format(mark=str(tmp_path / "seen"))}, ("m", "test_a.py::test_double"))
    done = tool("mutants.py", "--root", str(folder), "--list", str(folder / "mutants.json"), "--reasons", cwd=folder)
    assert (done.returncode, done.stdout.splitlines()) == (1, ["m: not at its own assertion (exit 0)", "mutants: 1; each at an assertion of its own case: 0"])


def test_none_check_reads_no_switch_of_the_machine(checked, monkeypatch):  # NE1
    with (checked / "test_pkg.py").open("a") as handle:
        handle.write("\n\ndef test_runs():\n    double(2)\n")
    monkeypatch.setenv("PYTEST_ADDOPTS", "-x")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout.splitlines()) == (1, [
        "functions rewritten: 1; tests run: 2; tests still passing: 1", "test_pkg.py::test_runs"])


def test_none_check_names_the_tests_that_the_project_s_own_configuration_leaves_out(checked):  # NE7: pytest's exit is 1, as when a test falls
    (checked / "pytest.ini").write_text("[pytest]\naddopts = --maxfail=1\n")
    with (checked / "test_pkg.py").open("a") as handle:
        handle.write("\n\nimport pytest\n\n\n" "@pytest.mark.parametrize('x', ['a - b', 'c'])\ndef test_runs(x):\n    double(2)\n")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout.splitlines()) == (1, [
        "functions rewritten: 1; tests run: 1; tests still passing: 0", "tests never judged: 2", "test_pkg.py::test_runs[a - b]", "test_pkg.py::test_runs[c]"])


def test_none_check_fails_when_pytest_stops_midway(checked):  # NE2
    (checked / "test_stops.py").write_text("def test_stops():\n    raise KeyboardInterrupt\n")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout) == (1, "the suite did not reach its end, pytest's exit 2: nothing to check is a failure\n")
