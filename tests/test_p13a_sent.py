"""What a push sends is read (the expectation of P13a, SR; decision 169): in each case a real `git push` to a bare repository on
this disk goes through a pre-push hook that runs this tree's push mode, and what the remote gained, by the reach of its own refs
before and after, is compared with the list the mode wrote of what it read (`--read-list`). The kit's own count proves nothing
here: only what arrived does. It does not cover an address whose fetch side names what its push side lacks, nor a remote that
changes between Git's question and the kit's.
"""
import os
import subprocess
import sys

import pytest

from repos import ENVIRONMENT, IDENTITY, committed, git, head, made
from venvs import SRC

OTHERS = {"GIT_AUTHOR_NAME": "Out Side", "GIT_AUTHOR_EMAIL": "out@example.org"}  # someone else, on the list here, so that a push that reads them goes through


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A clone, `work`, and its remote, a bare repository whose main holds the identities list, of both, and two commits of someone else's."""
    for key, value in {**ENVIRONMENT, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}.items():
        monkeypatch.setenv(key, value)
    work, remote = tmp_path / "work", tmp_path / "remote.git"
    made(work, identities=(IDENTITY, "Out Side <out@example.org>"))
    for n in range(2):
        committed(work, {f"theirs{n}.txt": f"{n}\n"}, env=OTHERS)
    git(tmp_path, "clone", "-q", "--bare", str(work), str(remote))
    git(work, "remote", "add", "origin", str(remote))
    git(work, "fetch", "-q", "origin")
    return work, remote


def reach(repo):
    """Every commit and annotated tag that a repository's refs reach."""
    return set(git(repo, "rev-list", "--objects", "--no-object-names", "--filter=tree:0", "--all").decode().split())


def sent(work, remote, *given, to="origin"):
    """The push of these refspecs through the hook: Git's exit code, how many commits and tags the remote gained, those of them
    that the mode did not read, and how many it read."""
    hook, listing, before = work / ".git/hooks/pre-push", work.parent / "read.txt", reach(remote)
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c \'import sys; sys.path.insert(0, "{SRC}"); from privacy_kit.cli import main; '
                    f'sys.exit(main(["--no-private-terms", "hook", "pre-push", "--read-list", "{listing}", "--", *sys.argv[1:]]))\' "$@"\n')
    hook.chmod(0o755)
    listing.unlink(missing_ok=True)
    done = subprocess.run(["git", "push", "-q", to, *given], cwd=work, capture_output=True)
    gained, read = reach(remote) - before, set(listing.read_text().split()) if listing.exists() else set()
    return done.returncode, len(gained), gained - read, len(read)


def elsewhere(work, remote):
    """Another clone of the remote's, to push from behind this one's back."""
    other = work.parent / "other"
    git(work.parent, "clone", "-q", str(remote), str(other))
    return other


def on(work, branch, *names, start="main"):
    """A new branch with a commit of its own for each name; the last one's id."""
    git(work, "checkout", "-q", "-b", branch, start)
    return [committed(work, {f"{name}.txt": f"{name}\n"}) for name in names][-1] if names else head(work)


def a_new_branch(work, remote):  # its own two commits alone leave, over someone else's that the remote has
    on(work, "new", "a", "b")
    return ["new"], 2


def nothing_of_its_own(work, remote):
    on(work, "new")
    return ["new"], 0


def two_new_branches(work, remote):
    on(work, "one", "a")
    on(work, "two", "b", "c")
    return ["one", "two"], 3


def an_update(work, remote):
    committed(work, {"a.txt": "a\n"})
    return ["main"], 1


def one_that_left_the_remote(work, remote):  # rewritten away there; this clone's tracking ref still reaches it
    committed(work, {"left.txt": "left\n"})
    git(work, "push", "-q", "origin", "main")
    other = elsewhere(work, remote)
    git(other, "reset", "-q", "--hard", "HEAD~1")
    git(other, "push", "-q", "--force", "origin", "main")
    on(work, "new", "a")
    return ["new"], 2


def one_that_left_a_branch_that_moved(work, remote):  # rewritten away, and another put in its place, which this clone lacks
    committed(work, {"left.txt": "left\n"})
    git(work, "push", "-q", "origin", "main")
    other = elsewhere(work, remote)
    git(other, "reset", "-q", "--hard", "HEAD~1")
    committed(other, {"more.txt": "more\n"})
    git(other, "push", "-q", "--force", "origin", "main")
    on(work, "new", "a")
    return ["new"], 2


def the_remote_moved(work, remote):
    other = elsewhere(work, remote)
    committed(other, {"more.txt": "more\n"})
    git(other, "push", "-q", "origin", "main")
    on(work, "new", "a")
    return ["new"], 1


def forced_over_what_this_clone_lacks(work, remote):
    other = elsewhere(work, remote)
    committed(other, {"more.txt": "more\n"})
    git(other, "push", "-q", "origin", "main")
    committed(work, {"mine.txt": "mine\n"})
    return ["--force", "main"], 1


def a_tag_alone(work, remote):  # the tag's own object, and the commit that only it reaches
    on(work, "aside", "a")
    git(work, "tag", "-a", "v1", "-m", "one")
    return ["v1"], 2


def a_tag_of_a_tag(work, remote):
    git(work, "tag", "-a", "v1", "-m", "one")
    git(work, "tag", "-a", "v2", "-m", "two", "v1")
    return ["v2"], 2


def the_remote_s_other_side(work, remote):  # the push goes elsewhere, where nothing of the fetch side is
    away = work.parent / "away.git"
    git(work.parent, "init", "-q", "--bare", str(away))
    git(work, "config", "remote.origin.pushurl", str(away))
    on(work, "new", "a")
    return ["new"], 4


def only_a_pull_request_has_it(work, remote):
    on(work, "new", "a")
    git(work, "push", "-q", "origin", "new:refs/pull/7/head")
    return ["new"], 0


def unrelated_to_all(work, remote):
    git(work, "checkout", "-q", "--orphan", "apart")
    committed(work, {"apart.txt": "apart\n"})
    return ["apart"], 1


CASES = [a_new_branch, nothing_of_its_own, two_new_branches, an_update, one_that_left_the_remote, one_that_left_a_branch_that_moved, the_remote_moved,
         forced_over_what_this_clone_lacks, a_tag_alone, a_tag_of_a_tag, the_remote_s_other_side, only_a_pull_request_has_it, unrelated_to_all]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.__name__)
def test_every_commit_that_arrives_was_read(world, case):  # SR1
    work, remote = world
    given, expected = case(work, remote)
    away = work.parent / "away.git"
    assert sent(work, away if away.exists() else remote, *given)[:3] == (0, expected, set())
