"""The doors that misled or let by (the expectation of P13b, C and D; decisions 7 and 174): `kit install` and `kit status` under a `core.hooksPath` of
the repository's own, in what is no repository to Git, with no Git or an old one, and over a hooks folder that may not be read; a kit that lives
inside a submodule, or a repository with its Git folder apart; and a Ctrl-C, in the scan and through an installed hook, while the kit searches and
while it loads.

Each case runs the kit as a process, `python -I -m privacy_kit`, from a venv of its own, as tests/test_install.py does, unless it says "in process".
"""
import os
import shlex
import shutil
import signal
import subprocess
import sys
import time

import pytest

import test_install
from canary import Held
from gits import VERSION
from privacy_kit.engine import Engine
from test_install import INSIDE, NAMES, WORKTREES, git, hooks, installed, kit, lines, token_line
from test_p13b_said import in_process
from test_p13b_unread import refuse
from venvs import make_venv

home, repo, python = test_install.home, test_install.repo, test_install.python  # its fixtures
NOWHERE = "kit: Git gives no working tree here; git status says why"
NO_TREE = f"{NOWHERE}: the kit's hooks live in a repository's hooks folder"
MISSING = "kit: Git was not found: install it, or put it on the PATH"
INTERRUPTED = "kit: interrupted; nothing passed"
OWN = ("kit: core.hooksPath names this repository's own hooks folder: Git would run the hooks there, but the kit installs under no core.hooksPath; "
       "unset it, then run kit install again")
RELATIVE = "core.hooksPath is relative: a linked worktree does not find the hooks there"
ELSEWHERE = "core.hooksPath is set: Git does not run the hooks in this folder"
HOOKSPATH = "kit: core.hooksPath is set: Git would not run the kit's hooks; unset it, then run kit install again"
CLOSED = "kit: the hooks folder cannot be read, so whether a hook is there already is not known; make it readable, then run kit install again"
UNKNOWN = "{}: it cannot be read, so whose it is is not known"


def refused(repo, python, value):
    """What `kit install` says of a `core.hooksPath` where no hook is yet: its exit and its last line."""
    before = (repo / ".git/config").read_bytes()
    git(repo, "config", "core.hooksPath", value)
    done = kit(python, "install", cwd=repo)
    (repo / ".git/config").write_bytes(before)  # by hand: Git itself fails under a value that it cannot expand
    return done.returncode, (done.stderr.splitlines() or [""])[-1]


@pytest.mark.parametrize("form", ["whole", "from ~"])
def test_status_says_the_truth_of_the_repository_s_own_hooks_folder(repo, python, home, monkeypatch, form):  # C3: Git runs the hooks there, and a commit shows it
    monkeypatch.setenv("HOME", str(home))
    own = str(hooks(repo).resolve()) if form == "whole" else "~/repo/.git/hooks"
    install = refused(repo, python, own)
    installed(python, repo)
    git(repo, "config", "core.hooksPath", own)
    status = kit(python, "status", cwd=repo)
    stopped = test_install.commit(repo, text=token_line("C3"))
    assert (install, status.returncode, status.stdout.splitlines()[-1], len(status.stdout.splitlines()), stopped.returncode) == ((4, OWN), 0, "kit: the 3 hooks are active", 4, 1)


def test_a_relative_hooks_path_is_refused_for_a_linked_worktree_s_sake(repo, python, home):  # C4: there, Git finds no hook, and a commit shows it
    install = refused(repo, python, ".git/hooks")
    installed(python, repo)
    git(repo, "worktree", "add", "-q", str(home / "linked"))
    git(repo, "config", "core.hooksPath", ".git/hooks")
    status = kit(python, "status", cwd=repo)
    passed = test_install.commit(home / "linked", text=token_line("C4"))
    assert (install, status.returncode, status.stdout.splitlines()[0], status.stdout.splitlines()[-1], passed.returncode) == (
        (4, f"kit: {RELATIVE}; unset it, then run kit install again"), 1, RELATIVE, "kit: 0 of 3 hooks active", 0)


@pytest.mark.parametrize("value", ["", "{home}/elsewhere", "~/hooks", "~no-such-user-of-p13b/hooks"], ids=["empty", "another folder", "under the home", "one that Git cannot expand"])
def test_any_other_hooks_path_goes_on_refused(repo, python, home, value):  # C4: with the empty one, Git runs no hook at all
    value = value.format(home=home)
    if subprocess.run(["git", "-c", f"core.hooksPath={value}", "rev-parse", "--show-toplevel"], cwd=repo, capture_output=True).returncode:  # an older Git gives no tree under a value that it cannot expand
        assert refused(repo, python, value) == (4, NO_TREE)
        return
    assert refused(repo, python, value) == (4, HOOKSPATH)
    installed(python, repo)
    git(repo, "config", "core.hooksPath", value)
    status = kit(python, "status", cwd=repo)
    assert (status.returncode, status.stdout.splitlines()[0], status.stdout.splitlines()[-1]) == (1, ELSEWHERE, "kit: 0 of 3 hooks active")


def first_on_the_path(home, monkeypatch, script):
    """A `git` of the case's own, first on the PATH; {git} is the machine's."""
    folder = home / "first"
    folder.mkdir()
    (folder / "git").write_text("#!/bin/sh\n" + script.format(git=shutil.which("git")))
    (folder / "git").chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")


def a_bare_repository(repo, home, monkeypatch):
    git(home, "init", "-q", "--bare", "bare.git")
    return home / "bare.git"


def another_s_folder(repo, home, monkeypatch):
    first_on_the_path(home, monkeypatch, 'GIT_TEST_ASSUME_DIFFERENT_OWNER=1 exec "{git}" "$@"\n')
    return repo


def a_broken_configuration(repo, home, monkeypatch):
    (repo / ".git/config").write_text("[broken\n")
    return repo


def a_broken_global_configuration(repo, home, monkeypatch):
    (home / "gitconfig").write_text("[broken\n")
    return repo


def an_extension_of_a_newer_git(repo, home, monkeypatch):
    git(repo, "config", "core.repositoryFormatVersion", "1")
    git(repo, "config", "extensions.ofTheFuture", "true")
    return repo


CAUSES = {"a bare repository": a_bare_repository, "another owner's folder": another_s_folder, "the repository's configuration broken": a_broken_configuration,
          "the global one broken": a_broken_global_configuration, "inside the Git folder": lambda repo, home, monkeypatch: repo / ".git", "an extension that Git does not know": an_extension_of_a_newer_git}


@pytest.mark.parametrize("cause", CAUSES)
def test_no_failure_of_git_is_taken_for_no_repository(repo, home, python, monkeypatch, cause):  # C5, C8: one line, true of each, and the way to its cause
    where = CAUSES[cause](repo, home, monkeypatch)
    answers = {mode: kit(python, *(["--no-private-terms"] if mode in ("commit", "repository") else []), mode, cwd=where) for mode in ("commit", "repository", "install", "status")}
    said = {mode: (done.returncode, done.stdout, done.stderr.splitlines()) for mode, done in answers.items()}
    whose = {"commit": "the commit mode reads the index", "repository": "the whole-repository mode reads the index"}
    assert said == {mode: (4, "", [f"{NOWHERE}: {whose.get(mode, 'the kit' + chr(39) + 's hooks live in a repository' + chr(39) + 's hooks folder')}"]) for mode in said}
    assert git(where, "status", check=False).returncode == 128  # and there Git says why


def test_a_folder_that_the_environment_trusts_has_the_hooks_installed(repo, home, python, monkeypatch):  # C5b: another owner's, as a container's, by Git's own variables
    another_s_folder(repo, home, monkeypatch)
    for name, value in {"COUNT": "1", "KEY_0": "safe.directory", "VALUE_0": "*"}.items():
        monkeypatch.setenv(f"GIT_CONFIG_{name}", value)
    install, status = kit(python, "install", cwd=repo), kit(python, "status", cwd=repo)
    if VERSION < (2, 38):  # which reads `safe.directory` from no variable, so that the folder stays another's
        assert [(done.returncode, done.stderr.splitlines()[-1:]) for done in (install, status)] == [(4, [NO_TREE])] * 2
        return
    assert (install.returncode, len(lines(install)[0]), status.returncode, lines(status)[0][-1:]) == (0, 4, 0, ["kit: the 3 hooks are active"])


def test_with_no_git_each_command_says_so(repo, home, python, monkeypatch):  # C6
    (home / "empty").mkdir()
    monkeypatch.setenv("PATH", str(home / "empty"))
    answers = [kit(python, *args, cwd=repo) for args in (("--no-private-terms", "commit"), ("--no-private-terms", "repository"), ("install",), ("status",))]
    assert [(done.returncode, *lines(done)) for done in answers] == [(4, [], [MISSING])] * 4


@pytest.mark.parametrize("version, more", [("2.35.1", "; it needs Git 2.36 or newer, and this one is 2.35"), ("2.36.0", ""), ("3.0.0", "")])
def test_an_old_git_is_named_only_when_it_is_the_cause(repo, home, python, monkeypatch, version, more):  # C7
    first_on_the_path(home, monkeypatch, 'case "$1" in worktree) exit 129 ;; version) echo "git version ' + version + '" ;; *) exec "{git}" "$@" ;; esac\n')
    done = kit(python, "install", cwd=repo)
    assert (done.returncode, *lines(done)) == (4, [], [WORKTREES + more])


@pytest.mark.parametrize("form", ["with no permission", "refused by the test"])
def test_a_hooks_folder_that_may_not_be_read_is_never_empty(repo, home, monkeypatch, capsys, form):  # C9, in process
    monkeypatch.setattr(sys, "executable", str(make_venv(home / "venv")))
    monkeypatch.chdir(repo)
    folder = hooks(repo).resolve()
    reads_all = form == "with no permission" and os.geteuid() == 0  # root reads a folder with no permission all the same
    if form == "with no permission":
        folder.chmod(0)
    else:
        refuse(monkeypatch, folder)
    try:
        status = in_process(capsys, "status")[:2]
        install = None if reads_all else in_process(capsys, "install")[::2]
    finally:
        folder.chmod(0o755)
    assert (status, install) == ((1, [f"{name}: missing" if reads_all else UNKNOWN.format(name) for name in NAMES] + ["kit: 0 of 3 hooks active"]), None if reads_all else (4, [CLOSED]))


# D. A kit that lives inside the repository, where the repository's own list of worktrees does not say it


def a_submodule(home):
    git(home, "-c", "init.defaultBranch=main", "init", "-q", "above")
    git(home / "repo", "commit", "-q", "--allow-empty", "-m", "start")
    git(home / "above", "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(home / "repo"), "sub")
    return home / "above/sub"


def its_git_folder_apart(home):
    git(home, "-c", "init.defaultBranch=main", "init", "-q", f"--separate-git-dir={home / 'apart.git'}", "tree")
    return home / "tree"


def a_linked_worktree_of_it(home):
    tree = its_git_folder_apart(home)
    git(tree, "commit", "-q", "--allow-empty", "-m", "start")
    git(tree, "worktree", "add", "-q", str(home / "beside"))
    return tree


def a_repository_inside_a_submodule(home):
    git(a_submodule(home), "-c", "init.defaultBranch=main", "init", "-q", "vendor")
    return home / "above/sub/vendor"


@pytest.mark.parametrize("made, where", [(a_submodule, None), (its_git_folder_apart, None), (a_linked_worktree_of_it, "beside"), (a_repository_inside_a_submodule, "above/sub")],
                         ids=["a submodule", "its Git folder apart", "the same, from a linked worktree", "a repository that stands inside a submodule"])
def test_a_kit_inside_the_tree_is_refused_wherever_its_git_folder_is(repo, home, made, where):  # D1
    tree = made(home)
    inside, outside = make_venv(home / "inside", src=test_install.copy_of_the_kit(tree)), make_venv(home / "outside")
    cwd = home / where if where else tree
    refusal, passed = kit(inside, "install", cwd=cwd), kit(outside, "install", cwd=cwd)
    assert (refusal.returncode, *lines(refusal), passed.returncode) == (4, [], [INSIDE], 0)


@pytest.mark.parametrize("made, where", [(lambda home: home / "repo", None), (a_linked_worktree_of_it, "beside")], ids=["a clone's post-checkout hook", "an alias, in a linked worktree"])
def test_a_git_dir_in_the_environment_does_not_say_where_the_kit_is(repo, home, monkeypatch, made, where):  # D1b: set by the case as Git gives it to each, whatever its version (decision 184)
    tree = made(home)
    inside, outside = make_venv(home / "inside", src=test_install.copy_of_the_kit(tree)), make_venv(home / "outside")
    cwd = home / where if where else tree
    monkeypatch.setenv("GIT_DIR", git(cwd, "rev-parse", "--absolute-git-dir").stdout.strip())
    refusal, passed = kit(inside, "install", cwd=cwd), kit(outside, "install", cwd=cwd)
    assert (refusal.returncode, *lines(refusal), passed.returncode, len(lines(passed)[0])) == (4, [], [INSIDE], 0, 4)


# D. A Ctrl-C


def slowed(kit_folder, marker, when):
    """A copy of the kit that writes a file and then waits, in its first search or as it loads, so that the signal comes there."""
    wait = f"open({str(marker)!r}, 'w').close(); __import__('time').sleep(30)"
    path = kit_folder / "privacy_kit" / ("engine.py" if when == "while it searches" else "rules.py")
    text = path.read_text(encoding="utf-8")
    at = "        text, place, path = conn.recv()\n"
    assert when == "while it loads" or text.count(at) == 1
    path.write_text(text.replace(at, f"{at}        {wait}\n") if when == "while it searches" else text.replace('"""\nimport', f'"""\n{wait}\nimport', 1), encoding="utf-8")


def ctrl_c(command, cwd, marker):
    """The command, stopped as a terminal stops it, by the signal to its whole group, once the kit is where the case wants it: its exit and its
    outputs. It starts with the signal's default, which a shell's background job would take from it."""
    child = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True, preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
    deadline = time.monotonic() + 20
    while not marker.exists() and child.poll() is None and time.monotonic() < deadline:
        time.sleep(0.01)
    there = marker.exists()
    os.killpg(child.pid, signal.SIGINT)
    out, err = child.communicate(timeout=20)
    return there, child.returncode, out.splitlines(), err.splitlines()


SCRIPT = "import sys; from privacy_kit.cli import main; sys.exit(main())"  # what pip writes for the `kit` command


@pytest.mark.parametrize("door, when", [("a scan", "while it searches"), ("a scan", "while it loads"), ("the kit command", "while it searches"), ("a commit's hook", "while it searches"),
                                        ("a commit's hook", "while it loads")])
def test_a_ctrl_c_ends_with_one_line(repo, home, door, when):  # D4
    copy, marker = test_install.copy_of_the_kit(home), home / "there"
    own = make_venv(home / "own", src=copy)
    installed(own, repo)
    slowed(copy, marker, when)
    (repo / "a.txt").write_text("one\n")
    git(repo, "add", "a.txt")
    before = git(repo, "rev-parse", "HEAD").stdout
    command = {"a scan": [str(own), "-I", "-m", "privacy_kit", "scan", "a.txt"], "the kit command": [str(own), "-I", "-c", SCRIPT, "scan", "a.txt"], "a commit's hook": ["git", "commit", "-q", "-m", "one"]}[door]
    said = [test_install.OFF, INTERRUPTED] if when == "while it searches" else [INTERRUPTED]
    if door == "a commit's hook" and VERSION < (2, 37):
        said.remove(INTERRUPTED)  # the commit does not happen there either, but that Git hands on no more of what an interrupted hook says
    assert (ctrl_c(command, repo, marker), git(repo, "rev-parse", "HEAD").stdout == before) == ((True, -signal.SIGINT, [], said), True)


def test_the_search_s_child_leaves_the_ctrl_c_to_the_kit():  # D4: or, as it starts, it would show a traceback of its own
    with Engine([Held()]) as searcher:
        hits, _ = searcher.search("one")
    assert (len(hits), signal.SIGINT in signal.pthread_sigmask(signal.SIG_BLOCK, [])) == (1, False)


def test_the_hooks_text_is_v1_0_0_s():  # what an installed hook is compared with, byte by byte
    from privacy_kit import install
    assert install.hook_text("pre-commit", "/a b/python") == test_install.HOOK.format(name="pre-commit", python=shlex.quote("/a b/python"))
