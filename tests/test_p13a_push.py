"""A push asks its remote what it already has (the expectation of P13a, A to C; decisions 169 and 174): what a new ref leaves out,
what a remote that fails, keeps quiet or is rewritten changes, when the output says `git fetch`, and a partial clone's objects.

Each case is the push mode in process, as in tests/test_push.py, on repositories of its own; the remotes are bare ones on this
disk. Where a connection is counted, the address is an ssh one and the ssh a script of the case's own, which answers only if it
sees the agent's socket: nothing here reads this machine's ssh, its keys nor its agent, and nothing leaves it.
"""
import contextlib
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from privacy_kit import cli, gitindex
from repos import ENVIRONMENT, committed, git, head, made, write
from ready import ready_first
from venvs import SRC
from test_push import GIT_FAILED, UNANSWERED, bare, blocked, clean, line, long_clone, long_history, push, token  # noqa: F401  the fixture among them

THEIRS = {"GIT_AUTHOR_NAME": "Out Side", "GIT_AUTHOR_EMAIL": "out@example.org"}  # not on the identities list
WAITING = ("kit: pre-push: waiting for the remote to say what it already has; if a key asks for its touch or its password, it is "
           "for this")
SILENT = "kit: pre-push: the remote did not say in 60 s what it already has; push again"
UNFETCHED = ("kit: pre-push: a branch of the remote moved after this clone's last fetch, so commits that came from there were read "
             "again; a git fetch before the push avoids it")
NEW = "refs/heads/new"


@pytest.fixture(autouse=True)
def no_ssh_of_this_machine_s(monkeypatch):
    """Git takes these before `core.sshCommand`, by which each case names its own script."""
    for name in ("GIT_SSH_COMMAND", "GIT_SSH", "GIT_SSH_VARIANT"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def team(tmp_path, monkeypatch):
    """A clone and its remote, whose main has two commits of someone who is not on the identities list; this clone fetched them."""
    for key, value in {**ENVIRONMENT, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}.items():
        monkeypatch.setenv(key, value)
    work, remote = tmp_path / "work", tmp_path / "remote.git"
    made(work)
    for n in range(2):
        committed(work, {f"theirs{n}.txt": f"{n}\n"}, env=THEIRS)
    git(tmp_path, "clone", "-q", "--bare", str(work), str(remote))
    git(work, "remote", "add", "origin", str(remote))
    git(work, "fetch", "-q", "origin")
    git(work, "checkout", "-q", "-b", "new")
    monkeypatch.chdir(work)
    return work, remote


def refused(work, *more, first=()):
    """What the push mode says when it reads the two commits of someone else's again, their author on no list."""
    return (1, blocked(*first, *[f"{oid[:12]} author: identity" for oid in git(work, "rev-list", "--reverse", "--author=out@example.org", "HEAD").decode().split()]), list(more))


def moved(work, remote, branch="main", **files):
    """The remote's branch one commit ahead of what this clone fetched, pushed from another clone; that commit's id."""
    other = work.parent / f"other-{branch}"
    git(work.parent, "clone", "-q", str(remote), str(other))
    there = git(other, "for-each-ref", f"refs/remotes/origin/{branch}")
    git(other, "checkout", "-q", *([branch] if there else ["-b", branch]))
    new = committed(other, files or {"ahead.txt": "ahead\n"})
    git(other, "push", "-q", "origin", branch)
    return new


# A. The remote asked


def test_a_new_branch_reads_only_what_the_remote_lacks(team, capsys, monkeypatch):  # AR1
    work, remote = team
    nothing = push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote))
    own = committed(work, {"mine.txt": "mine\n"})
    assert (nothing, push(capsys, monkeypatch, line(own, ref=NEW), location=str(remote))) == ((0, clean(0, 0, 0, 1), []), (0, clean(1, 1, 0, 1), []))


def test_a_commit_that_left_the_remote_is_still_read(team, capsys, monkeypatch):  # AR2: this clone's tracking ref still reaches it
    work, remote = team
    leaked = committed(work, {"k.txt": f"key {token('AR2')}\n"})
    git(work, "push", "-q", "origin", "new:main")
    git(remote, "update-ref", "refs/heads/main", f"{leaked}~1")
    own = committed(work, {"mine.txt": "mine\n"})
    assert (head(work, "refs/remotes/origin/main"), push(capsys, monkeypatch, line(own, ref=NEW), location=str(remote))) == (
        leaked, (1, blocked(f"{leaked[:12]} k.txt:1: token"), []))


def test_a_commit_that_left_a_branch_that_moved_is_still_read(team, capsys, monkeypatch):  # AR2b: from here, a branch that only went on looks the same
    work, remote = team
    leaked = committed(work, {"k.txt": f"key {token('AR2b')}\n"})
    git(work, "push", "-q", "origin", "new:main")
    git(remote, "update-ref", "refs/heads/main", f"{leaked}~1")
    moved(work, remote)
    assert push(capsys, monkeypatch, line(leaked, ref=NEW), location=str(remote)) == refused(work, UNFETCHED, first=[f"{leaked[:12]} k.txt:1: token"])


def test_a_push_over_what_this_clone_lacks_asks_too(team, capsys, monkeypatch):  # AR3: another branch of the remote's has what is here
    work, remote = team
    git(work, "push", "-q", "origin", "new:release")
    ahead = moved(work, remote, "main")
    own = committed(work, {"mine.txt": "mine\n"})
    assert push(capsys, monkeypatch, line(own, ahead, ref=NEW, remote_ref="refs/heads/main"), location=str(remote)) == (0, clean(1, 1, 0, 1), [])


def test_a_remote_that_fails_leaves_the_whole_history_read(team, capsys, monkeypatch):  # AR4, with LR3 past 1,000 commits
    work, _ = team
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(work.parent / "gone.git")) == refused(work, UNANSWERED)


def test_a_rewritten_destination_leaves_the_whole_history_read(team, capsys, monkeypatch):  # AR5, with RM2 past 1,000 commits
    work, remote = team
    git(work, "config", f"url.{remote}.insteadOf", str(work.parent / "away.git"))
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(work.parent / "away.git")) == refused(work, UNANSWERED)


def test_a_forced_push_past_1000_commits_never_stops_for_the_question(tmp_path, capsys, monkeypatch, long_history):  # AR6 # noqa: F811
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, remote, new = long_clone(tmp_path, long_history)
    monkeypatch.setattr(cli, "PAST", 1)  # past the limit, and short to read
    git(work, "checkout", "-q", "--orphan", "short")
    committed(work, {"a.txt": "a\n"})
    tip = committed(work, {"b.txt": "b\n"})
    gone = str(tmp_path / "gone.git")
    assert push(capsys, monkeypatch, line(tip, "e" * 40, ref=NEW), location=gone) == (0, clean(2, 5, 0, 1), [UNANSWERED])


def test_the_destination_is_asked_and_not_the_fetch_side(team, capsys, monkeypatch):  # AR7, RM1's case under 1,000 commits
    work, remote = team
    away = bare(work.parent / "away.git")
    git(work, "config", "remote.origin.pushurl", str(away))
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(away)) == refused(work)


def test_what_only_a_pull_request_holds_is_not_read_again(team, capsys, monkeypatch):  # AR8
    work, remote = team
    own = committed(work, {"k.txt": f"key {token('AR8')}\n"})
    git(work, "push", "-q", "origin", "new:refs/pull/7/head")
    assert push(capsys, monkeypatch, line(own, ref=NEW), location=str(remote)) == (0, clean(0, 0, 0, 1), [])


@pytest.mark.parametrize("given, tags", [([], 0), (["-a", "-m", "one"], 1), (["-a", "--cleanup=verbatim", "-m", "one\n-----BEGIN SSH SIGNATURE-----\n\nbm9uZQ==\n-----END SSH SIGNATURE-----"], 1)],
                         ids=["lightweight", "annotated", "signed"])
def test_a_tag_alone_reads_no_commit_that_the_remote_has(team, capsys, monkeypatch, given, tags):  # AR9
    work, remote = team
    git(work, "tag", *given, "v1")
    assert push(capsys, monkeypatch, line(head(work, "refs/tags/v1"), ref="refs/tags/v1"), location=str(remote)) == (0, clean(0, 0, tags, 1), [])


def damaged(work, oid):
    loose = work / ".git/objects" / oid[:2] / oid[2:]
    loose.unlink()
    loose.write_bytes(b"damaged")


@pytest.mark.parametrize("past", [1000, 1])
def test_a_branch_damaged_here_refuses_nothing(team, capsys, monkeypatch, past):  # AR10: someone else's, on both sides of the limit; as in v1.0.0, it is not here
    work, remote = team
    other = moved(work, remote, "theirs")
    git(work, "fetch", "-q", "origin", "theirs")
    damaged(work, other)
    monkeypatch.setattr(cli, "PAST", past)
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)) == (0, clean(0, 0, 0, 1), [])


def test_an_object_that_git_cannot_read_leaves_things_as_they_were(team, capsys, monkeypatch):  # AR10b: damaged below a commit that is here, so that no reading can leave it out
    work, remote = team
    below = moved(work, remote, "theirs")
    git(work.parent / "other-theirs", "push", "-q", "origin", f"{committed(work.parent / 'other-theirs', {'more.txt': 'more'})}:refs/heads/theirs")
    git(work, "fetch", "-q", "origin", "theirs")
    damaged(work, below)
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)) == refused(work, UNANSWERED)


# A remote by an ssh that is a script: what it answers, how many times it was called, and what is left of it


def by_ssh(work, remote, body="exec sh -c \"$last\"", socket="a-socket"):
    """The remote's address by a fake ssh, set by `core.sshCommand`, that answers only to whoever shows an agent's socket, and
    notes each connection; the address and the file of its notes."""
    script, notes = work.parent / "ssh.sh", work.parent / "connections"
    script.write_text(f"#!/bin/sh\n[ \"$1\" = -G ] && exit 1\n[ \"$SSH_AUTH_SOCK\" = {socket} ] || exit 255\necho $$ >> '{notes}'\nfor last; do :; done\n{body}\n")
    script.chmod(0o755)
    git(work, "config", "core.sshCommand", str(script))
    notes.write_text("")
    return f"ssh://fake{remote}", notes


def test_two_new_refs_ask_once(team, capsys, monkeypatch):  # AR11
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    address, notes = by_ssh(work, remote)
    lines = line(head(work), ref=NEW), line(head(work), ref="refs/heads/newer")
    assert (push(capsys, monkeypatch, *lines, location=address), len(notes.read_text().split())) == ((0, clean(0, 0, 0, 2), []), 1)


@pytest.fixture(params=["exit", "stay"])
def mute(team, monkeypatch, request):
    """The remote accepts the connection and never answers; the kit waits half a second in silence, and one in all. Its ssh notes
    that it was asked to end, and then ends, or stays until it is made to, or says that it ended by itself."""
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.5, raising=False)  # the code before has neither, and no end to its wait
    monkeypatch.setattr(gitindex, "WHOLE", 1, raising=False)
    return work, *by_mute_ssh(work, remote, monkeypatch, request.param)


def by_mute_ssh(work, remote, monkeypatch, kind):
    """Its limits count from the script's own word that its trap is set (decision 108), and no sleep of its ends beside one."""
    (work.parent / "asked").write_text("")
    ready_first(monkeypatch, gitindex, work.parent / "ready")
    return by_ssh(work, remote, f"exec 2> /dev/null\ntrap 'echo asked > {work.parent}/asked; [ {kind} = stay ] || exit' TERM\n: > {work.parent}/ready\n"
                  f"for n in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep 0.7; done\necho by itself > {work.parent}/asked")


def ended(notes):
    """Whether every connection that was opened has ended."""
    for pid in map(int, notes.read_text().split()):
        for _ in range(40):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.05)
        else:
            return False
    return bool(notes.read_text())


def test_a_mute_remote_is_said_and_given_up_and_its_connection_ends(mute, capsys, monkeypatch):  # AR12
    work, address, notes = mute
    assert (push(capsys, monkeypatch, line(head(work), ref=NEW), location=address), ended(notes), (work.parent / "asked").read_text()) == (
        refused(work, WAITING, UNANSWERED), True, "asked\n")


def test_a_mute_remote_past_the_limit_refuses_the_push(mute, capsys, monkeypatch):  # AR13
    work, address, notes = mute
    monkeypatch.setattr(cli, "PAST", 1)
    assert (push(capsys, monkeypatch, line(head(work), ref=NEW), location=address), ended(notes)) == ((4, [], [WAITING, SILENT]), True)


def test_a_remote_that_answers_soon_is_waited_for_in_silence(team, capsys, monkeypatch):  # AR14
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.7, raising=False)
    ready_first(monkeypatch, gitindex, work.parent / "ready")  # the silence counts from the script's own start (decision 108)
    address, _ = by_ssh(work, remote, f": > {work.parent}/ready; sleep 0.2; exec sh -c \"$last\"")
    quick = push(capsys, monkeypatch, line(head(work), ref=NEW), location=address)
    address, _ = by_ssh(work, remote, "sleep 1; exec sh -c \"$last\"")
    assert (quick, push(capsys, monkeypatch, line(head(work), ref=NEW), location=address)) == ((0, clean(0, 0, 0, 1), []), (0, clean(0, 0, 0, 1), [WAITING]))


@pytest.mark.parametrize("ps", [None, "#!/bin/sh\n"], ids=["none", "one that may not run"])
def test_a_mute_remote_s_connection_ends_with_no_ps_to_ask(team, capsys, monkeypatch, tmp_path, ps):  # AR15: macOS's own, setuid, is refused inside a sandbox
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.5, raising=False)
    monkeypatch.setattr(gitindex, "WHOLE", 1, raising=False)
    address, notes = by_mute_ssh(work, remote, monkeypatch, "stay")  # one that Git 2.54, the only one that ends its ssh with it, cannot end either
    folder = tmp_path / "path"
    folder.mkdir()
    for name in ("git", "sleep"):
        (folder / name).symlink_to(shutil.which(name))
    if ps:
        (folder / "ps").write_text(ps)
    monkeypatch.setenv("PATH", str(folder))
    assert (push(capsys, monkeypatch, line(head(work), ref=NEW), location=address), ended(notes), (work.parent / "asked").read_text()) == (refused(work, WAITING, UNANSWERED), True, "asked\n")


def test_a_notice_that_cannot_be_written_ends_the_connection_too(team, monkeypatch):  # AR16
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.5, raising=False)
    address, notes = by_mute_ssh(work, remote, monkeypatch, "exit")

    def gone():
        raise BrokenPipeError
    with pytest.raises(BrokenPipeError):
        gitindex.run(["ls-remote", "--", address], inherit=True, waiting=gone)
    assert (ended(notes), (work.parent / "asked").read_text()) == (True, "asked\n")


def test_what_the_ssh_started_ends_too(team, capsys, monkeypatch):  # AR18: as a ProxyCommand's own process
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.5, raising=False)
    monkeypatch.setattr(gitindex, "WHOLE", 1, raising=False)
    ready_first(monkeypatch, gitindex, work.parent / "ready")
    address, notes = by_ssh(work, remote, f"sh -c 'echo $$ >> {work.parent}/connections; : > {work.parent}/ready; exec sleep 9' 2> /dev/null &\nwait")
    assert (push(capsys, monkeypatch, line(head(work), ref=NEW), location=address), len(notes.read_text().split()), ended(notes)) == (refused(work, WAITING, UNANSWERED), 2, True)


def test_a_system_with_no_table_of_processes_still_ends_the_wait(team, capsys, monkeypatch):  # AR19: neither /proc nor pgrep; the ssh is let alone
    work, remote = team
    monkeypatch.setenv("SSH_AUTH_SOCK", "a-socket")
    monkeypatch.setattr(gitindex, "QUIET", 0.5, raising=False)
    monkeypatch.setattr(gitindex, "WHOLE", 1, raising=False)
    monkeypatch.setattr(gitindex, "PROC", str(work.parent / "no-proc"), raising=False)
    monkeypatch.setattr(gitindex, "PGREP", str(work.parent / "no-pgrep"), raising=False)
    address, notes = by_mute_ssh(work, remote, monkeypatch, "exit")
    got = push(capsys, monkeypatch, line(head(work), ref=NEW), location=address)
    said = (work.parent / "asked").read_text()
    for pid in map(int, notes.read_text().split()):
        with contextlib.suppress(ProcessLookupError):  # a Git that ended it already
            os.kill(pid, signal.SIGKILL)
    assert (got, said in ("", "asked\n")) == (refused(work, WAITING, UNANSWERED), True)


def test_who_started_whom_is_read_from_proc(tmp_path, monkeypatch):  # AR20: a name may hold spaces and parentheses; one that ended while it was read is left out
    for number, text in {"7": "7 (git) S 1 7", "8": "8 (a) S 1 (b) c) S 7 7", "9": "9 (ssh) S 8 7", "10": "10 (sleep) R 7 7"}.items():
        (tmp_path / number).mkdir()
        (tmp_path / number / "stat").write_text(text + " 0 0\n")
    for name in ("11", "self"):
        (tmp_path / name).mkdir()
    monkeypatch.setattr(gitindex, "PROC", str(tmp_path), raising=False)
    started = getattr(gitindex, "started", lambda pid: [])
    got = [sorted(started(pid)) for pid in (7, 8, 9)]
    monkeypatch.setattr(gitindex, "PROC", str(tmp_path / "none"), raising=False)
    assert (got, started(7)) == ([[8, 10], [9], []], None)


def test_a_remote_that_answers_has_nothing_ended(team, capsys, monkeypatch):  # AR17
    work, remote = team
    trees = []
    monkeypatch.setattr(gitindex, "end", trees.append, raising=False)
    assert (push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)), trees) == ((0, clean(0, 0, 0, 1), []), [])


# C. What the output says of a `git fetch`, and when it says nothing


def test_a_branch_that_moved_since_the_last_fetch_is_said(team, capsys, monkeypatch):  # GF1, and GF5: after the fetch, nothing is left to say
    work, remote = team
    moved(work, remote)
    before = push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote))
    git(work, "fetch", "-q", "origin")
    assert (before, push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote))) == (refused(work, UNFETCHED), (0, clean(0, 0, 0, 1), []))


def test_it_is_said_past_1000_commits_too_and_the_exit_stays(team):  # GF2: all of them on the list, so the push goes on passing; said before the reading too
    work, remote = team
    git(work, "checkout", "-q", "--orphan", "ours")
    for n in range(3):
        committed(work, {f"ours{n}.txt": f"{n}\n"})
    git(work, "push", "-q", "origin", "ours")
    moved(work, remote, "ours")
    assert as_shown(work, remote, 1) == (0, [UNFETCHED, *clean(3, 6, 0, 1), UNFETCHED])


def as_shown(work, remote, past=1000):
    """The push mode in a process of its own, its two outputs in one, as `git push` shows them: its exit code and its lines, the terms' own apart."""
    code = f"import sys; sys.path.insert(0, {str(SRC)!r}); from privacy_kit import cli; cli.PAST = {past}; sys.exit(cli.main(['--no-private-terms', 'hook', 'pre-push', '--', 'origin', {str(remote)!r}]))"
    done = subprocess.run([sys.executable, "-c", code], input=line(head(work), ref=NEW).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, [item for item in done.stdout.decode().splitlines() if "private terms" not in item]


def test_two_branches_that_moved_to_one_commit_are_said(team, capsys, monkeypatch):  # GF8: the one that shortens the reading is not hidden by the other
    work, remote = team
    older = head(work, "main~2")
    for ref in ("refs/heads/production", "refs/tags/v1"):
        git(remote, "update-ref", ref, older)
    git(work, "fetch", "-q", "--tags", "origin")
    git(remote, "update-ref", "refs/heads/production", moved(work, remote))
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)) == refused(work, UNFETCHED)


def test_a_colleague_s_branch_and_a_pull_request_are_no_reason_to_say_it(team, capsys, monkeypatch):  # GF3: neither is here, and no fetch would shorten the reading
    work, remote = team
    git(remote, "update-ref", "refs/pull/7/head", moved(work, remote, "theirs"))
    moved(work, remote, "more", **{"more.txt": "more\n"})
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)) == (0, clean(0, 0, 0, 1), [])


def test_another_remote_s_branches_are_no_reason_to_say_it(team, capsys, monkeypatch):  # GF4: a fork, behind the project that the branch starts from
    work, remote = team
    git(remote, "update-ref", "refs/heads/main", "refs/heads/main~2")
    git(work, "update-ref", "refs/remotes/upstream/main", "HEAD")
    git(work, "fetch", "-q", "origin")
    moved(work, remote, "theirs")
    assert push(capsys, monkeypatch, line(head(work), ref=NEW), location=str(remote)) == refused(work)


def test_a_forced_push_over_a_branch_that_moved_says_it(team, capsys, monkeypatch):  # GF6
    work, remote = team
    ahead = moved(work, remote)
    assert push(capsys, monkeypatch, line(head(work), ahead, ref=NEW, remote_ref="refs/heads/main"), location=str(remote)) == refused(work, UNFETCHED)


def test_it_is_the_last_line_of_all(team):  # GF7
    work, remote = team
    moved(work, remote)
    code, out = as_shown(work, remote)
    assert (code, out[-2:]) == (1, ["kit: blocked: 2 findings", UNFETCHED])


# B. A partial clone: by path and by ssh, what it lacks fetched, one connection at a time, and no more than the reading needs


@pytest.fixture
def thin(tmp_path, monkeypatch):
    """A maker of partial clones: (the clone, its remote's address, its connections, the clone the remote was made from), by path or by ssh, of a
    history of six versions of one file and of three branches of someone else's that came after the clone."""
    for key, value in {**ENVIRONMENT, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "SSH_AUTH_SOCK": "a-socket"}.items():
        monkeypatch.setenv(key, value)

    def maker(way, given):
        whole, remote, work = tmp_path / "whole", tmp_path / "remote.git", tmp_path / "work"
        made(whole)
        for n in range(6):
            committed(whole, {"src/a.txt": f"version {n}\n"})
        git(tmp_path, "clone", "-q", "--bare", str(whole), str(remote))
        for key in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            git(remote, "config", key, "true")
        address, notes = by_ssh(whole, remote)
        counted = tmp_path / "upload-pack.sh"  # by path, each connection noted by the program that Git runs at the other end
        counted.write_text(f"#!/bin/sh\necho $$ >> '{notes}'\nexec git-upload-pack \"$@\"\n")
        counted.chmod(0o755)
        settings = ["-c", f"core.sshCommand={tmp_path / 'ssh.sh'}"] if way == "ssh" else ["-c", f"remote.origin.uploadpack={counted}"]
        address = address if way == "ssh" else f"file://{remote}"
        git(tmp_path, "clone", "-q", *settings, *given, address, str(work))
        for name in ("one", "two", "three"):
            moved_by = git(whole, "commit-tree", "main^{tree}", "-p", "main", "-m", name).decode().strip()
            git(whole, "push", "-q", str(remote), f"{moved_by}:refs/heads/{name}")
        monkeypatch.chdir(work)
        notes.write_text("")
        return work, address, notes, remote
    return maker


def connections(notes):
    found = len(notes.read_text().split())
    notes.write_text("")
    return found


def commit_mode(capsys):
    code = cli.main(["--no-private-terms", "commit"])
    return code, capsys.readouterr().out.splitlines()


def whole(capsys):
    """The whole-repository mode: its exit code, its last line and its standard error's, the terms' off line apart."""
    code = cli.main(["--no-private-terms", "repository"])
    out = capsys.readouterr()
    return code, out.out.splitlines()[-1:], [item for item in out.err.splitlines() if "private terms" not in item]


@pytest.mark.parametrize("way", ["path", "ssh"])
def test_a_commit_in_a_partial_clone_fetches_what_it_lacks(thin, capsys, way):  # PC1: the identities list, which a sparse clone leaves at the remote
    work, _, notes, _ = thin(way, ["--filter=blob:none", "--sparse"])
    write(work, {"new.txt": "new\n"})
    assert (commit_mode(capsys), connections(notes)) == ((0, ["kit: clean: 1 file"]), 1)


@pytest.mark.parametrize("way", ["path", "ssh"])
def test_a_commit_after_a_soft_reset_in_a_clone_with_no_trees(thin, capsys, way):  # PC2
    work, _, notes, _ = thin(way, ["--filter=tree:0"])
    git(work, "reset", "-q", "--soft", "HEAD~3")
    connections(notes)
    assert (commit_mode(capsys), connections(notes)) == ((0, ["kit: clean: 1 file"]), 1)


@pytest.mark.parametrize("way, opened", [("path", 0), ("ssh", 1)], ids=["path", "ssh"])
@pytest.mark.parametrize("left", ["blob:none", "tree:0"])
def test_a_new_branch_of_a_partial_clone_fetches_nothing(thin, capsys, monkeypatch, left, way, opened):  # PC3: by ssh, the question alone
    work, address, notes, _ = thin(way, [f"--filter={left}"])
    own = committed(work, {"mine.txt": "mine\n"})
    connections(notes)
    assert (push(capsys, monkeypatch, line(own, ref=NEW), location=address), connections(notes)) == ((0, clean(1, 1, 0, 1), []), opened)


def test_a_partial_clone_fetches_the_branch_that_moved_by_itself(thin, capsys, monkeypatch):  # PC4: nothing to say, and one connection for it
    work, address, notes, remote = thin("ssh", ["--filter=blob:none"])
    git(remote, "update-ref", "refs/heads/main", "refs/heads/one")
    own = committed(work, {"mine.txt": "mine\n"})
    connections(notes)
    assert (push(capsys, monkeypatch, line(own, ref=NEW), location=address), connections(notes)) == ((0, clean(1, 1, 0, 1), []), 2)


def test_past_1000_commits_a_partial_clone_asks_for_every_ref_as_before(thin, capsys, monkeypatch):  # PC6: decision 76's, kept: only a pull request's tip, not here, has it
    work, address, _, remote = thin("path", ["--filter=blob:none"])
    own = committed(work, {"mine.txt": "mine\n"})
    git(work, "push", "-q", "origin", f"{own}:refs/pull/9/head")
    git(remote, "update-ref", "refs/pull/9/head", git(remote, "commit-tree", f"{own}^{{tree}}", "-p", own, "-m", "more").decode().strip())
    monkeypatch.setattr(cli, "PAST", 0)
    assert push(capsys, monkeypatch, line(own, ref=NEW), location=address) == (0, clean(0, 0, 0, 1), [])


def test_the_whole_repository_brings_what_a_partial_clone_lacks_at_once(thin, capsys, monkeypatch):  # PC7: by an ssh that asks for a variable no list could name
    work, _, notes, _ = thin("ssh", ["--filter=blob:none"])
    script = work.parent / "ssh.sh"
    script.write_text(script.read_text().replace("$SSH_AUTH_SOCK", "$A_HELPERS_OWN_NAME"))
    monkeypatch.delenv("SSH_AUTH_SOCK")
    monkeypatch.setenv("A_HELPERS_OWN_NAME", "a-socket")
    assert (whole(capsys), connections(notes)) == ((0, ["kit: clean: 7 commits, 7 files, 0 tags, 3 names"], []), 1)


def test_two_remotes_with_a_part_each_give_what_they_have(thin, capsys, tmp_path):  # PC9: neither can give the whole list at once
    work, _, _, remote = thin("path", ["--filter=blob:none"])
    git(tmp_path, "clone", "-q", "--bare", str(remote), str(tmp_path / "second.git"))
    for key in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
        git(tmp_path / "second.git", "config", key, "true")
    for place, name in ((tmp_path / "whole", "first"), (tmp_path / "third", "second")):
        if not place.exists():
            git(tmp_path, "clone", "-q", str(tmp_path / "second.git"), str(place))
        for n in range(2):
            committed(place, {f"{name}.txt": f"{name} {n}\n"})
    git(tmp_path / "whole", "push", "-q", str(remote), "HEAD:refs/heads/first")
    git(tmp_path / "third", "push", "-q", "origin", "HEAD:refs/heads/second")
    git(work, "remote", "add", "second", f"file://{tmp_path / 'second.git'}")
    git(work, "config", "remote.second.promisor", "true")
    git(work, "config", "remote.second.partialclonefilter", "blob:none")
    for name in ("origin", "second"):
        git(work, "fetch", "-q", name)
    assert (whole(capsys)[0::2]) == (0, [])


def test_a_partial_clone_whose_remote_is_gone_says_so_once(thin, capsys, monkeypatch):  # PC8
    _, _, _, remote = thin("path", ["--filter=blob:none"])
    remote.rename(remote.parent / "away.git")
    assert whole(capsys) == (4, [], [GIT_FAILED.format("pack-objects")])


def test_a_git_that_cannot_be_told_not_to_fetch_is_not_asked_of_each_ref(thin, capsys, monkeypatch, tmp_path):  # PC5: before Git 2.45
    work, address, notes, _ = thin("path", ["--filter=blob:none"])
    own = committed(work, {"mine.txt": "mine\n"})
    connections(notes)
    older = tmp_path / "bin" / "git"
    older.parent.mkdir()
    older.write_text(f"#!/bin/sh\ncase \"$1\" in --no-lazy-fetch) echo \"unknown option: $1\" >&2; exit 129;; esac\nunset GIT_NO_LAZY_FETCH\nexec '{shutil.which('git')}' \"$@\"\n")
    older.chmod(0o755)
    monkeypatch.setenv("PATH", f"{older.parent}{os.pathsep}{os.environ['PATH']}")
    assert (push(capsys, monkeypatch, line(own, ref=NEW), location=address), connections(notes)) == ((0, clean(1, 1, 0, 1), []), 0)
