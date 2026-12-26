"""The two doors of decision 174 (the expectation of P13b, D): a kit that lives inside a submodule, or a repository with its Git folder apart; and a
Ctrl-C, in the scan and through an installed hook, while the kit searches and while it loads.

Each case runs the kit as a process, `python -I -m privacy_kit`, from a venv of its own, as tests/test_install.py does, unless it says "in process".
"""
import os
import signal
import subprocess
import time

import pytest

import test_install
from canary import Held
from privacy_kit.engine import Engine
from test_install import INSIDE, git, installed, kit, lines
from venvs import make_venv

home, repo = test_install.home, test_install.repo  # its fixtures
INTERRUPTED = "kit: interrupted; nothing passed"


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
    assert (ctrl_c(command, repo, marker), git(repo, "rev-parse", "HEAD").stdout == before) == ((True, -signal.SIGINT, [], said), True)


def test_the_search_s_child_leaves_the_ctrl_c_to_the_kit():  # D4: or, as it starts, it would show a traceback of its own
    with Engine([Held()]) as searcher:
        hits, _ = searcher.search("one")
    assert (len(hits), signal.SIGINT in signal.pthread_sigmask(signal.SIG_BLOCK, [])) == (1, False)
