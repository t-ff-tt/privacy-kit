"""kit install, kit status and kit hook (PLAN.md, 2.9; decisions 7, 48, 49 and 50; the expectation of P3).

Each case runs the kit as a process, `python -I -m privacy_kit`, from a venv with no pip made in the
test's temporary folder (tests/venvs.py), unless it says "in process"; each repository is the test's
own, with an empty global Git configuration and no system one, so that no hook nor setting of the
user's comes in; and each case checks the whole output, not only the exit code.
"""
import io
import os
import random
import runpy
import shlex
import shutil
import stat
import subprocess
import sys

import pytest

from evaluation import planted
from privacy_kit import cli, install
from repos import EMAIL, NAME, listed
from venvs import SRC, make_venv

NAMES = ("pre-commit", "commit-msg", "pre-push")
CLEAN_ONE = "kit: clean: 1 file"  # the pre-commit hook runs the commit mode from P4 (decision 50)
OFF = "kit: private terms: off: no list at ~/.config/privacy-kit/private-terms.txt"  # the suite's home holds no list (P6)
CLEAN_COMMIT = [OFF, CLEAN_ONE, OFF, "kit: clean: the message"]  # the pre-commit's, then the commit-msg's, from P6
PUSHED = "kit: clean: 2 commits, 2 files, 0 tags, 1 name"  # the push mode's, from P7 (decision 50: the last mark out)
NO_RULE = "kit: no rule to check with: a run with no rule is never clean"
EXISTS = "kit: {}: already exists: the kit never overwrites a hook; move it away, then run kit install again"
HOOKSPATH = "kit: core.hooksPath is set: Git would not run the kit's hooks; unset it, then run kit install again"
NOT_A_REPO = "kit: Git gives no working tree here; git status says why: the kit's hooks live in a repository's hooks folder"
INSIDE = ("kit: this kit runs from inside the repository: its hooks would run the code being edited; "
          "install the kit outside the repository, from a fixed commit, and run that kit's install")
NOT_THIS_KIT = ("kit: the hooks' Python does not import this kit: run as the hooks run it, isolated, it finds another "
                "privacy_kit or none; install the kit into that Python, then run its kit install")
WORKTREES = "kit: git worktree list failed: the kit cannot tell whether it runs from inside the repository"
WRITE_FAILED = ("kit: commit-msg: its write failed: the file is left with no execute bit, so Git does not run it; "
                "move it away, then run kit install again")
GONE = ("privacy kit: pre-commit: blocked: the kit's Python is gone: {}; "
        "install the kit again, move the kit's hooks away and run kit install")
HOOK = """#!/bin/sh
# The privacy kit's {name} hook, written by kit install; kit status checks it byte by byte. Do not edit.
python={python}
if [ ! -x "$python" ]; then
  echo "privacy kit: {name}: blocked: the kit's Python is gone: $python; install the kit again, move the kit's hooks away and run kit install" >&2
  exit 1
fi
exec "$python" -I -m privacy_kit hook {name} -- "$@"
"""


@pytest.fixture
def home(tmp_path, monkeypatch):
    """Git's identity and an empty global configuration of the test's own."""
    for name in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{name}_NAME", "Kit Test")
        monkeypatch.setenv(f"GIT_{name}_EMAIL", "kit@example.com")
    (tmp_path / "gitconfig").write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    monkeypatch.delenv("PYTHONPATH", raising=False)
    return tmp_path


@pytest.fixture
def repo(home):
    folder = home / "repo"
    folder.mkdir()
    git(folder, "-c", "init.defaultBranch=main", "init", "-q")
    listed(folder)  # decision 67: the commit and message modes read the identities list from the index
    return folder


@pytest.fixture
def python(home):
    return make_venv(home / "venv")


def git(folder, *args, check=True):
    return subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, check=check)


def kit(python, *args, cwd, **options):
    return subprocess.run([str(python), "-I", "-m", "privacy_kit", *args], cwd=cwd, capture_output=True, text=True, **options)


def hooks(repo):
    return repo / ".git" / "hooks"


def installed(python, repo):
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, done.stderr) == (0, "")
    return done


def commit(repo, name="a.txt", text="one\n"):
    (repo / name).write_text(text)
    git(repo, "add", "--", name)
    return git(repo, "commit", "-q", "-m", "one", check=False)


def lines(done):
    return done.stdout.splitlines(), done.stderr.splitlines()


# kit install


def test_install_writes_the_three_hooks(repo, python):  # I1
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (0, ["installed: pre-commit", "installed: commit-msg", "installed: pre-push",
                                                   f"kit: 3 hooks installed; they run {python}"], [])
    for name in NAMES:
        path = hooks(repo) / name
        assert path.read_text() == HOOK.format(name=name, python=shlex.quote(str(python)))
        assert stat.S_IMODE(path.stat().st_mode) == 0o755


def test_an_existing_hook_is_never_overwritten(repo, python):  # I2
    (hooks(repo) / "pre-push").write_bytes(b"#!/bin/sh\nexit 0\n")
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [EXISTS.format("pre-push")])
    assert (hooks(repo) / "pre-push").read_bytes() == b"#!/bin/sh\nexit 0\n"
    assert [os.path.lexists(hooks(repo) / name) for name in ("pre-commit", "commit-msg")] == [False, False]


def test_a_dangling_link_counts_as_a_hook(repo, python):  # I3
    (hooks(repo) / "pre-commit").symlink_to(repo / "nowhere")
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [EXISTS.format("pre-commit")])
    assert [os.path.lexists(hooks(repo) / name) for name in ("commit-msg", "pre-push")] == [False, False]


def test_core_hookspath_is_refused(repo, python):  # I4
    git(repo, "config", "core.hooksPath", "elsewhere")
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [HOOKSPATH])
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_core_hookspath_in_the_global_configuration_is_refused(repo, python, home):  # I5
    (home / "gitconfig").write_text("[core]\n\thooksPath = elsewhere\n")
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [HOOKSPATH])
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_outside_a_repository(home, python):  # I6
    (home / "plain").mkdir()
    done = kit(python, "install", cwd=home / "plain")
    assert (done.returncode, *lines(done)) == (4, [], [NOT_A_REPO])


def copy_of_the_kit(folder):
    shutil.copytree(SRC / "privacy_kit", folder / "src" / "privacy_kit", ignore=shutil.ignore_patterns("__pycache__"))
    return folder / "src"


def test_a_kit_inside_the_repository_is_refused(repo, home):  # I7
    inside = make_venv(home / "inside", src=copy_of_the_kit(repo))
    done = kit(inside, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [INSIDE])
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_a_kit_inside_another_worktree_is_refused(repo, home):  # I8
    git(repo, "commit", "-q", "--allow-empty", "-m", "start")
    git(repo, "worktree", "add", "-q", str(home / "linked"))
    source = copy_of_the_kit(repo)
    git(source, "init", "-q")  # a repository of its own there: since P13b, Git answers for the kit's folder first, and only the list of worktrees says where this one stands
    inside = make_venv(home / "inside", src=source)
    done = kit(inside, "install", cwd=home / "linked")
    assert (done.returncode, *lines(done)) == (4, [], [INSIDE])
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_a_python_path_with_a_space_and_a_quote(repo, home):  # I9
    odd = make_venv(home / "a b'c" / "venv")
    installed(odd, repo)
    done = commit(repo)
    assert (done.returncode, done.stderr.splitlines()) == (0, CLEAN_COMMIT)


def test_the_worktrees_share_the_hooks(repo, home, python):  # I10, PLAN.md, 8
    git(repo, "commit", "-q", "--allow-empty", "-m", "start")
    git(repo, "worktree", "add", "-q", str(home / "linked"))
    installed(python, home / "linked")
    assert [(hooks(repo) / name).is_file() for name in NAMES] == [True, True, True]
    done = commit(repo)
    assert (done.returncode, done.stderr.splitlines()) == (0, CLEAN_COMMIT)
    status = kit(python, "status", cwd=home / "linked")
    assert (status.returncode, status.stdout.splitlines()[-1]) == (0, "kit: the 3 hooks are active")


def hijack(folder):
    (folder / "privacy_kit").mkdir(parents=True)
    (folder / "privacy_kit" / "__init__.py").write_text("")
    (folder / "privacy_kit" / "__main__.py").write_text("print('HIJACKED')\nraise SystemExit(1)\n")


def test_a_privacy_kit_at_the_root_is_not_run(repo, python):  # I11
    installed(python, repo)
    hijack(repo)
    done = commit(repo)
    assert (done.returncode, done.stdout, done.stderr.splitlines()) == (0, "", CLEAN_COMMIT)


def test_pythonpath_is_not_read(repo, python, home, monkeypatch):  # I12
    installed(python, repo)
    hijack(home / "elsewhere")
    monkeypatch.setenv("PYTHONPATH", str(home / "elsewhere"))
    done = commit(repo)
    assert (done.returncode, done.stdout, done.stderr.splitlines()) == (0, "", CLEAN_COMMIT)


def test_a_gone_python_blocks(repo, home):  # I13
    own = make_venv(home / "own")
    installed(own, repo)
    own.rename(own.with_name("python.gone"))
    done = commit(repo)
    assert (done.returncode != 0, done.stderr.splitlines()) == (True, [GONE.format(own)])


def test_the_hooks_are_executable_whatever_the_umask(repo, python):  # I14
    done = kit(python, "install", cwd=repo, umask=0o177)
    assert done.returncode == 0
    assert [stat.S_IMODE((hooks(repo) / name).stat().st_mode) for name in NAMES] == [0o755, 0o755, 0o755]


def test_a_hook_that_appears_while_installing_is_not_overwritten(repo, home, monkeypatch, capsys):  # I15, in process
    from privacy_kit import install
    monkeypatch.setattr(sys, "executable", str(make_venv(home / "venv")))  # a Python that imports this kit, as the hooks run it
    (hooks(repo) / "pre-push").write_bytes(b"#!/bin/sh\nexit 0\n")
    monkeypatch.setattr(install, "taken", lambda path: False)  # the check misses it, as in a race
    monkeypatch.chdir(repo)
    code = cli.main(["install"])
    out, err = capsys.readouterr()
    assert (code, out.splitlines(), err.splitlines()) == (
        4, ["installed: pre-commit", "installed: commit-msg"], ["kit: pre-push: appeared while installing: the kit never overwrites a hook"])
    assert (hooks(repo) / "pre-push").read_bytes() == b"#!/bin/sh\nexit 0\n"


def test_a_python_that_does_not_import_this_kit_is_refused(repo, home, monkeypatch):  # I16, R-02
    (home / "empty").mkdir()
    other = make_venv(home / "other", src=home / "empty")
    monkeypatch.setenv("PYTHONPATH", str(SRC))
    done = subprocess.run([str(other), "-m", "privacy_kit", "install"], cwd=repo, capture_output=True, text=True)
    assert (done.returncode, *lines(done)) == (4, [], [NOT_THIS_KIT])
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_a_failed_worktree_list_is_refused(repo, home, monkeypatch, capsys):  # I17, R-06, in process
    from privacy_kit import install
    real = install.git
    monkeypatch.setattr(install, "git", lambda *args: None if args[:2] == ("worktree", "list") else real(*args))
    monkeypatch.setattr(sys, "executable", str(make_venv(home / "venv")))
    monkeypatch.chdir(repo)
    code = cli.main(["install"])
    assert (code, capsys.readouterr()) == (4, ("", WORKTREES + "\n"))
    assert [os.path.lexists(hooks(repo) / name) for name in NAMES] == [False, False, False]


def test_a_failed_write_leaves_no_runnable_hook(repo, home, monkeypatch, capsys):  # I18, R-07, in process
    from privacy_kit import install
    real = install.hook_text

    def failing(name, python):
        if name == "commit-msg":
            raise OSError("no space left")
        return real(name, python)
    monkeypatch.setattr(install, "hook_text", failing)
    monkeypatch.setattr(sys, "executable", str(make_venv(home / "venv")))
    monkeypatch.chdir(repo)
    code = cli.main(["install"])
    out, err = capsys.readouterr()
    assert (code, out.splitlines(), err.splitlines()) == (4, ["installed: pre-commit"], [WRITE_FAILED])
    assert (stat.S_IMODE((hooks(repo) / "commit-msg").stat().st_mode) & 0o111, os.path.lexists(hooks(repo) / "pre-push")) == (0, False)


# kit status


def test_status_passes_with_the_three_installed(repo, python):  # S1
    installed(python, repo)
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (0, [f"{name}: the kit's; it runs {python}" for name in NAMES]
                                               + ["kit: the 3 hooks are active"], [])


def test_status_fails_on_a_missing_hook(repo, python):  # S2
    installed(python, repo)
    (hooks(repo) / "commit-msg").rename(repo / "moved")
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, [f"pre-commit: the kit's; it runs {python}", "commit-msg: missing",
                                                   f"pre-push: the kit's; it runs {python}", "kit: 2 of 3 hooks active"], [])


def test_status_fails_on_a_changed_hook(repo, python):  # S3
    installed(python, repo)
    with open(hooks(repo) / "pre-push", "a") as handle:
        handle.write("echo more\n")
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, [f"pre-commit: the kit's; it runs {python}", f"commit-msg: the kit's; it runs {python}",
                                                   "pre-push: not the kit's", "kit: 2 of 3 hooks active"], [])


def test_status_fails_on_a_gone_python(repo, home):  # S4
    own = make_venv(home / "own")
    installed(own, repo)
    own.rename(own.with_name("python.gone"))
    done = kit(make_venv(home / "other"), "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, [f"{name}: the kit's, but its Python is gone: {own}" for name in NAMES]
                                               + ["kit: 0 of 3 hooks active"], [])


def test_status_fails_under_core_hookspath(repo, python):  # S5
    installed(python, repo)
    git(repo, "config", "core.hooksPath", "elsewhere")
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, ["core.hooksPath is set: Git does not run the hooks in this folder"]
                                               + [f"{name}: the kit's; it runs {python}" for name in NAMES]
                                               + ["kit: 0 of 3 hooks active"], [])


def test_status_fails_on_a_hook_not_executable(repo, python):  # S6
    installed(python, repo)
    (hooks(repo) / "pre-commit").chmod(0o644)
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, ["pre-commit: the kit's, but not executable", f"commit-msg: the kit's; it runs {python}",
                                                   f"pre-push: the kit's; it runs {python}", "kit: 2 of 3 hooks active"], [])


def test_status_outside_a_repository(home, python):  # S7
    (home / "plain").mkdir()
    done = kit(python, "status", cwd=home / "plain")
    assert (done.returncode, *lines(done)) == (4, [], [NOT_A_REPO])


def test_status_fails_on_a_hook_with_crlf(repo, python):  # S8, R-01
    installed(python, repo)
    path = hooks(repo) / "pre-commit"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    done = kit(python, "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, ["pre-commit: not the kit's", f"commit-msg: the kit's; it runs {python}",
                                                   f"pre-push: the kit's; it runs {python}", "kit: 2 of 3 hooks active"], [])


def test_status_fails_on_a_python_that_does_not_import_the_kit(repo, home):  # S9, R-02
    own = make_venv(home / "own")
    installed(own, repo)
    (home / "empty").mkdir()
    next((home / "own").glob("lib/python3*/site-packages/kit_src.pth")).write_text(f"{home / 'empty'}\n")
    done = kit(make_venv(home / "other"), "status", cwd=repo)
    assert (done.returncode, *lines(done)) == (1, [f"{name}: the kit's, but its Python does not import the kit: {own}" for name in NAMES]
                                               + ["kit: 0 of 3 hooks active"], [])


# kit hook and the entry point


def test_the_pre_push_hook_blocks_with_no_rule(repo, monkeypatch, capsys):  # PM21, in process (decision 50), H1's place
    monkeypatch.setattr(cli, "RULES", ())
    monkeypatch.chdir(repo)
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"")))
    code = cli.main(["hook", "pre-push", "--", "origin", "../remote.git"])
    assert (code, capsys.readouterr()) == (4, ("", NO_RULE + "\n"))


def test_a_commit_and_a_push_go_through_the_hooks(repo, python, home):  # H2
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    done = commit(repo)
    pushed = git(repo, "push", "-q", str(home / "remote.git"), "main", check=False)
    assert (done.returncode, done.stderr.splitlines()) == (0, CLEAN_COMMIT)
    assert (pushed.returncode, pushed.stdout.splitlines(), pushed.stderr.splitlines()) == (0, [PUSHED], [OFF])  # P7: PM1;
    # Git gives a pre-push's standard output to the push's own, not to its standard error, as it does a commit's hooks


def test_the_pre_push_hook_refuses_a_commit_made_with_no_verify(repo, python, home):  # PM2, H3's place
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    (repo / "a.txt").write_text(f"key {planted.token(random.Random('P7:PM2'), 'ghp_').reveal()}\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-q", "--no-verify", "-m", "one")
    found = git(repo, "rev-parse", "HEAD").stdout.strip()
    pushed = git(repo, "push", "-q", str(home / "remote.git"), "main", check=False)
    remote = git(home / "remote.git", "for-each-ref").stdout
    assert (pushed.returncode, pushed.stdout.splitlines(), pushed.stderr.splitlines()[:1], remote) == (
        1, [f"{found[:12]} a.txt:1: token", "kit: blocked: 1 finding"], [OFF], "")


def test_an_unknown_hook_is_a_usage_error(repo, python):  # H4
    done = kit(python, "hook", "post-commit", cwd=repo)
    assert (done.returncode, done.stdout, "invalid choice: 'post-commit'" in done.stderr.splitlines()[-1]) == (2, "", True)


def test_the_entry_point_runs_main_only_as_main(monkeypatch, capsys):  # H5, in process
    monkeypatch.setattr(sys, "argv", ["kit", "--version"])  # P7: the pre-push's mark is gone
    try:  # as the engine's child, started by spawn, imports it
        runpy.run_module("privacy_kit.__main__", run_name="__mp_main__")
        code = None
    except SystemExit as ended:
        code = ended.code
    assert (code, capsys.readouterr()) == (None, ("", ""))
    with pytest.raises(SystemExit) as ended:  # the control: as the main module, it runs main
        runpy.run_module("privacy_kit.__main__", run_name="__main__")
    assert (ended.value.code, capsys.readouterr()) == (0, ("kit 1.1.0\n", ""))


def test_a_remote_whose_name_starts_with_a_dash(repo, python, home):  # H6, R-03
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    commit(repo)
    git(repo, "remote", "add", "--", "-dash", str(home / "remote.git"))
    pushed = git(repo, "push", "-q", "--", "-dash", "main", check=False)
    assert (pushed.returncode, pushed.stdout.splitlines(), pushed.stderr.splitlines()) == (0, [PUSHED], [OFF])


# P7: the push mode, end to end through the installed hook, failing closed (the expectation of P7, D)


def test_a_killed_hook_refuses_the_push(repo, python, home):  # PM19
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    dying = home / "dying"
    dying.write_text("#!/bin/sh\nkill -9 $$\n")
    dying.chmod(0o755)
    (hooks(repo) / "pre-push").write_text(install.hook_text("pre-push", str(dying)))  # the kit's own text, so it can fail by it
    pushed = git(repo, "push", "-q", str(home / "remote.git"), "main", check=False)
    assert (pushed.returncode, git(home / "remote.git", "for-each-ref").stdout) == (1, "")


def test_a_malformed_configuration_refuses_the_push(repo, python, home):  # PM20
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    (repo / ".privacy-kit" / "config.toml").write_text("[[[ not toml\n")
    git(repo, "add", ".privacy-kit/config.toml")
    pushed = git(repo, "push", "-q", str(home / "remote.git"), "main", check=False)
    assert (pushed.returncode, pushed.stderr.splitlines()[:1], git(home / "remote.git", "for-each-ref").stdout) == (
        1, ["kit: .privacy-kit/config.toml: not TOML"], "")


def test_a_push_from_a_linked_worktree_runs_the_push_mode(repo, python, home):  # PM24 (PLAN.md, 3)
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    git(repo, "worktree", "add", "-q", "-b", "wtb", str(home / "wt"))
    (home / "wt" / "w.txt").write_text(f"key {planted.token(random.Random('P7:PM24'), 'ghp_').reveal()}\n")
    git(home / "wt", "add", "w.txt")
    git(home / "wt", "commit", "-q", "--no-verify", "-m", "one")
    found = git(home / "wt", "rev-parse", "HEAD").stdout.strip()
    pushed = git(home / "wt", "push", "-q", str(home / "remote.git"), "wtb", check=False)
    assert (pushed.returncode, pushed.stdout.splitlines(), pushed.stderr.splitlines()[:1]) == (
        1, [f"{found[:12]} w.txt:1: token", "kit: blocked: 1 finding"], [OFF])


def test_a_dry_run_push_runs_the_push_mode(repo, python, home):  # PM25
    installed(python, repo)
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")
    (repo / "a.txt").write_text(f"key {planted.token(random.Random('P7:PM25'), 'ghp_').reveal()}\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-q", "--no-verify", "-m", "one")
    found = git(repo, "rev-parse", "HEAD").stdout.strip()
    pushed = git(repo, "push", "-q", "--dry-run", str(home / "remote.git"), "main", check=False)
    assert (pushed.returncode, pushed.stdout.splitlines(), pushed.stderr.splitlines()[:1], git(home / "remote.git", "for-each-ref").stdout) == (
        1, [f"{found[:12]} a.txt:1: token", "kit: blocked: 1 finding"], [OFF], "")


def test_the_pre_commit_hook_blocks_a_secret(repo, python):  # H7: end to end, the engine's child started by spawn under -I -m
    installed(python, repo)
    value = planted.token(random.Random("P4:H7"), "ghp_")
    done = commit(repo, text=f"key {value.reveal()}\n")
    assert (done.returncode, done.stderr.splitlines()) == (1, [OFF, "a.txt:1: token", "kit: blocked: 1 finding"])  # P6: the off line
    again = commit(repo, text="one\n")
    assert (again.returncode, again.stderr.splitlines()) == (0, CLEAN_COMMIT)


def test_the_pre_commit_hook_blocks_with_no_rule(repo, monkeypatch, capsys):  # H8, in process (decision 50)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    monkeypatch.setattr(cli, "RULES", ())
    monkeypatch.chdir(repo)
    code = cli.main(["hook", "pre-commit", "--"])
    assert (code, capsys.readouterr()) == (4, ("", "kit: no rule to check with: a run with no rule is never clean\n"))


# P6: the message mode and the identity, end to end through the installed hooks (the expectation of P6, D, E and I)

MISSING = ("kit: .privacy-kit/identities: missing: write one identity a line, Name <e-mail>, as Git records it; "
           "git var GIT_AUTHOR_IDENT shows yours")
REFUSED = [OFF, "author: identity", "kit: blocked: 1 finding"]


def test_the_commit_msg_hook_blocks_with_no_rule(repo, monkeypatch, capsys):  # MS2, in process (decision 50)
    (repo / "msg.txt").write_text("one\n")
    monkeypatch.setattr(cli, "RULES", ())
    monkeypatch.chdir(repo)
    code = cli.main(["hook", "commit-msg", "--", "msg.txt"])
    assert (code, capsys.readouterr()) == (4, ("", "kit: no rule to check with: a run with no rule is never clean\n"))


def configured(repo):
    """The listed identity as the repository's configured one, as a user's own: what `git var` falls back to when Git gives the
    hook no author of its own (decision 95)."""
    git(repo, "config", "user.name", NAME)
    git(repo, "config", "user.email", EMAIL)


def outsider():
    return "Out Side <" + planted.email(random.Random("P6:outsider")) + ">"


def test_an_author_flag_off_the_list_is_refused(repo, python):  # ID4
    installed(python, repo)
    configured(repo)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    done = git(repo, "commit", "-q", "-m", "one", f"--author={outsider()}", check=False)
    assert (done.returncode, done.stderr.splitlines()) == (1, REFUSED)


def test_an_amend_keeps_its_author_and_a_reset_takes_the_listed_one(repo, python):  # ID5
    installed(python, repo)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-q", "--no-verify", "-m", "one", f"--author={outsider()}")
    kept = git(repo, "commit", "-q", "--amend", "-m", "two", check=False)
    reset = git(repo, "commit", "-q", "--amend", "--reset-author", "-m", "three", check=False)
    assert (kept.returncode, kept.stderr.splitlines()) == (1, REFUSED)
    assert (reset.returncode, reset.stderr.splitlines()) == (0, [OFF, "kit: clean: 0 files", OFF, "kit: clean: the message"])


def test_an_author_off_the_list_by_the_e_mail_alone_is_refused(repo, python):  # AU1 (decision 95): the listed name, another e-mail
    installed(python, repo)
    configured(repo)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    other = planted.email(random.Random("AF2:AU1"))
    done = git(repo, "commit", "-q", "-m", "one", f"--author={NAME} <{other}>", check=False)
    assert (done.returncode, done.stderr.splitlines()) == (1, REFUSED)


def test_an_author_off_the_list_by_the_name_alone_is_refused(repo, python):  # AU2 (decision 95): the listed e-mail, another name
    installed(python, repo)
    configured(repo)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    done = git(repo, "commit", "-q", "-m", "one", f"--author=Out Side <{EMAIL}>", check=False)
    assert (done.returncode, done.stderr.splitlines()) == (1, REFUSED)


def token_line(name):
    return f"key {planted.token(random.Random(f'P6:{name}'), 'ghp_').reveal()}\n"


def test_a_commit_from_a_linked_worktree_runs_the_kit(repo, python, home):  # EE1
    installed(python, repo)
    git(repo, "worktree", "add", "-q", str(home / "linked"))
    refused = commit(home / "linked", text=token_line("EE1"))
    passed = commit(home / "linked", text="one\n")
    assert (refused.returncode, refused.stderr.splitlines()) == (1, [OFF, "a.txt:1: token", "kit: blocked: 1 finding"])
    assert (passed.returncode, passed.stderr.splitlines()) == (0, CLEAN_COMMIT)


def test_commit_all_reads_the_change_not_staged(repo, python):  # EE2
    installed(python, repo)
    commit(repo)
    (repo / "a.txt").write_text(token_line("EE2"))
    done = git(repo, "commit", "-q", "-a", "-m", "two", check=False)
    assert (done.returncode, done.stderr.splitlines()) == (1, [OFF, "a.txt:1: token", "kit: blocked: 1 finding"])


def test_commit_of_a_path_reads_that_path_only(repo, python):  # EE3
    installed(python, repo)
    commit(repo)
    (repo / "b.txt").write_text(token_line("EE3"))
    git(repo, "add", "b.txt")
    (repo / "a.txt").write_text("two\n")
    passed = git(repo, "commit", "-q", "-m", "two", "--", "a.txt", check=False)
    (repo / "a.txt").write_text(token_line("EE3a"))
    refused = git(repo, "commit", "-q", "-m", "three", "--", "a.txt", check=False)
    assert (passed.returncode, passed.stderr.splitlines()) == (0, CLEAN_COMMIT)
    assert (refused.returncode, refused.stderr.splitlines()) == (1, [OFF, "a.txt:1: token", "kit: blocked: 1 finding"])


def test_a_repository_with_no_identities_list_is_refused(home, python):  # EE4 (decision 67)
    folder = home / "unlisted"
    folder.mkdir()
    git(folder, "-c", "init.defaultBranch=main", "init", "-q")
    installed(python, folder)
    done = commit(folder)
    assert (done.returncode, done.stderr.splitlines()) == (1, [MISSING])

