"""The two tools every step uses: the check of deleted tests and the mutants' script."""
import json
import os
import pwd
import py_compile
import subprocess
import sys
from pathlib import Path

import pytest

from tools import mutants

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


def test_none_check_runs_past_a_collection_error(checked):  # NC1, the expectation of P5, its note of 16:30
    (checked / "test_built.py").write_text("from pkg import double\n\nBUILT = double(1) + 1\n\n\ndef test_built():\n    assert BUILT == 3\n")
    with (checked / "test_pkg.py").open("a") as handle:
        handle.write("\n\ndef test_runs():\n    double(2)\n")
    done = none_check(checked, "pkg.py")
    assert (done.returncode, done.stdout.splitlines()) == (1, [
        "functions rewritten: 1; tests run: 3; tests still passing: 1", "test_pkg.py::test_runs"])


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
