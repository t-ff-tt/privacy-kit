"""The push mode, in process (PLAN.md, 2.6 and 2.8; decisions 50, 72 and 76): the expectation of P7, D's in-process cases,
E and M. The end-to-end cases, through the installed hook, are in tests/test_install.py.

Each case makes a repository of its own, with no hook and no signing (tests/repos.py), and runs `kit hook pre-push -- <remote>
<location>` in process from its root, the lines Git would give the hook on its standard input, with --no-private-terms unless
the case gives a fake list; each checks the exit code and every line of the standard output, each finding named by the first
12 digits of the commit that brought it. Every planted value is built at run time from a seeded generator, and none is printed.
"""
import hashlib
import io
import json
import os
import random
import subprocess
import sys

import pytest

from canary import STALL, raises, trap
from evaluation import planted
from privacy_kit import cli
from privacy_kit.cli import main
from repos import ENVIRONMENT, FILE, IDENTITY, committed, git, head, made, takes, write

ZERO = "0" * 40
OFF_FLAG = "kit: private terms: off: --no-private-terms"
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"
SHALLOW = "kit: a shallow repository: its history is not all here; fetch it whole (git fetch --unshallow), then run again"
BAD_LINE = "kit: pre-push: a line Git gave the hook is not four fields of refs and objects; run the push again"
UNEXPECTED = ("kit: push: stopped by an unexpected error (RuntimeError); nothing passed: run it again, and keep the files as they "
              "are if it stays")
WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
# decision 79
GRAFTS = "kit: a grafts file: Git's walk of this repository is not the history a push sends; take .git/info/grafts out, then run again"
REWRITTEN = ("kit: pre-push: Git's configuration rewrites the push's destination for git ls-remote (url.<base>.insteadOf); push "
             "without that setting, then run again")
UNANSWERED = "kit: pre-push: what the remote already has could not be learned, so what it may have was read again"  # P13a
OTHER = "Other One <other@example.org>"  # a co-author off the list, of a reserved domain, so that only the identity check reads it


@pytest.fixture
def here(tmp_path, monkeypatch):
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    git(tmp_path, "-c", "init.defaultBranch=main", "init", "-q", "--bare", "remote.git")  # what a new ref asks: a remote that has nothing (P13a)
    folder = tmp_path / "r"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def line(local, remote_object=ZERO, ref="refs/heads/main", remote_ref=None):
    return f"{ref} {local} {remote_ref or ref} {remote_object}\n"


def push(capsys, monkeypatch, *lines, flags=("--no-private-terms",), remote="origin", location="../remote.git",
         detectors=None, read_list=None):
    """The push mode on these lines: its exit code, its standard output's lines and its standard error's, the off line apart;
    an exception that escapes it rises, seen by the mutants' instrument (decision 88)."""
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO("".join(lines).encode())))
    listing = ["--read-list", str(read_list)] if read_list else []
    code = main([*flags, "hook", "pre-push", *listing, "--", remote, location], detectors=detectors)
    out = capsys.readouterr()
    return code, out.out.splitlines(), [item for item in out.err.splitlines() if item != OFF_FLAG]


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def clean(commits, files, tags, names):
    return [f"kit: clean: {plural(commits, 'commit')}, {plural(files, 'file')}, {plural(tags, 'tag')}, {plural(names, 'name')}"]


def blocked(*lines):
    return [*lines, f"kit: blocked: {plural(len(lines), 'finding')}"]


def token(seed):
    return planted.token(random.Random(f"P7:{seed}"), "ghp_").reveal()


def cpf(seed):
    value = planted.cpf(random.Random(f"P7:{seed}"))
    return f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"


def outside(seed):
    return "Out Side <" + planted.email(random.Random(f"P7:{seed}")) + ">"


def person(identity, role):
    name, email = identity[:-1].split(" <")
    return {f"GIT_{role}_NAME": name, f"GIT_{role}_EMAIL": email}


def bare(folder):
    git(folder.parent, "-c", "init.defaultBranch=main", "init", "-q", "--bare", str(folder))
    return folder


# D. The push mode


def test_a_merged_branch_s_commit_is_read(here, capsys, monkeypatch):  # PM3
    made(here, {"a.txt": "one\n"})
    git(here, "checkout", "-q", "-b", "b")
    brought = committed(here, {"t.txt": f"key {token('PM3')}\n"})
    git(here, "checkout", "-q", "main")
    committed(here, {"m.txt": "main\n"})
    git(here, "merge", "-q", "--no-ff", "-m", "the merge", "b")
    assert push(capsys, monkeypatch, line(head(here))) == (1, blocked(f"{brought[:12]} t.txt:1: token"), [])


def test_an_author_off_the_list_is_refused(here, capsys, monkeypatch):  # PM4
    made(here)
    off = committed(here, {"a.txt": "one\n"}, env=person(outside("PM4"), "AUTHOR"))
    assert push(capsys, monkeypatch, line(off)) == (1, blocked(f"{off[:12]} author: identity"), [])


def test_a_tagger_off_the_list_is_refused(here, capsys, monkeypatch):  # PM5
    made(here)
    git(here, "tag", "-a", "v1", "-m", "a tag", env=person(outside("PM5"), "COMMITTER"))
    tag = head(here, "refs/tags/v1")
    assert push(capsys, monkeypatch, line(tag, ref="refs/tags/v1")) == (1, blocked("tag v1: tagger: identity"), [])


def test_a_tag_s_message_with_a_value_is_refused(here, capsys, monkeypatch):  # PM6
    made(here)
    git(here, "tag", "-a", "v1", "--cleanup=verbatim", "-F", "-", data=f"mail {planted.email(random.Random('P7:PM6'))}\n".encode())
    tag = head(here, "refs/tags/v1")
    assert push(capsys, monkeypatch, line(tag, ref="refs/tags/v1")) == (1, blocked("tag v1: message:1: email"), [])


def test_a_tag_pushed_alone_takes_its_commit_with_it(here, capsys, monkeypatch):  # PM7
    made(here)
    git(here, "checkout", "-q", "-b", "side")
    brought = committed(here, {"a.txt": f"key {token('PM7')}\n"})
    git(here, "tag", "-a", "v1", "-m", "a tag")
    tag = head(here, "refs/tags/v1")
    assert push(capsys, monkeypatch, line(tag, ref="refs/tags/v1")) == (1, blocked(f"{brought[:12]} a.txt:1: token"), [])


def test_what_the_remote_has_is_not_read_again(here, capsys, monkeypatch):  # PM8
    made(here)
    sent = committed(here, {"a.txt": f"key {token('PM8')}\n"})
    new = committed(here, {"b.txt": "clean\n"})
    assert push(capsys, monkeypatch, line(new, sent)) == (0, clean(1, 1, 0, 1), [])


def test_a_stale_remote_tracking_ref_is_not_trusted(here, capsys, monkeypatch, tmp_path):  # PM9 (decision 76)
    remote = bare(tmp_path / "remote.git")
    made(here)
    leaked = committed(here, {"a.txt": f"key {token('PM9')}\n"})
    git(here, "remote", "add", "origin", str(remote))
    git(here, "push", "-q", "origin", "main")
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(remote), str(other))
    git(other, "reset", "-q", "--hard", "HEAD~1")
    git(other, "push", "-q", "--force", "origin", "main")
    assert head(here, "refs/remotes/origin/main") == leaked  # this repository's ref, not fetched again, still reaches it
    git(here, "checkout", "-q", "-b", "new")
    new = committed(here, {"b.txt": "clean\n"})
    assert push(capsys, monkeypatch, line(new, ref="refs/heads/new")) == (1, blocked(f"{leaked[:12]} a.txt:1: token"), [])


def test_an_update_reads_only_its_new_commit(here, capsys, monkeypatch):  # PM10
    made(here)
    sent = committed(here, {"a.txt": "one\n"})
    new = committed(here, {"b.txt": "two\n"})
    assert push(capsys, monkeypatch, line(new, sent)) == (0, clean(1, 1, 0, 1), [])


def test_a_remote_object_this_repository_lacks_is_no_error(here, capsys, monkeypatch):  # PM11
    made(here)
    new = committed(here, {"a.txt": "one\n"})
    assert push(capsys, monkeypatch, line(new, "e" * 40)) == (0, clean(2, 2, 0, 1), [])


def test_a_push_of_nothing_new_is_clean(here, capsys, monkeypatch):  # PM12
    made(here)
    assert push(capsys, monkeypatch) == (0, clean(0, 0, 0, 0), [])


def test_the_location_and_the_remote_s_name_are_never_printed(here, capsys, monkeypatch):  # PM13
    rng = random.Random("P7:PM13")
    user, secret = ("".join(rng.choice("abcdefghjkmnpqrstuvwxyz") for _ in range(8)) for _ in range(2))
    location = "https://" + user + ":" + secret + "@example.com/repo.git"
    made(here)
    found = committed(here, {"a.txt": f"key {token('PM13')}\n"})
    code, out, err = push(capsys, monkeypatch, line(found), remote="upstream-kx", location=location)
    shown = "\n".join(out + err)
    assert (code, out, location in shown, secret in shown, "upstream-kx" in shown) == (
        1, blocked(f"{found[:12]} a.txt:1: token"), False, False, False)


def test_a_failed_search_refuses_the_push(here, capsys, monkeypatch):  # PM14
    made(here)
    failing = committed(here, {"a.txt": "KITRAISE here\n"})
    assert push(capsys, monkeypatch, line(failing), detectors=(raises,)) == (
        3, [f"{failing[:12]} a.txt: review: its search failed; {WAY}", "kit: review: 1 place"], [takes(f"{failing[:12]} a.txt", "KITRAISE here\n")])


def test_a_search_past_its_limit_refuses_the_push(here, capsys, monkeypatch):  # PM15
    made(here)
    stalled = committed(here, {"trap.txt": trap()})
    assert push(capsys, monkeypatch, line(stalled), detectors=(*cli.RULES, STALL)) == (
        3, [f"{stalled[:12]} trap.txt: review: its search passed 2 s; {WAY}", "kit: review: 1 place"], [takes(f"{stalled[:12]} trap.txt", trap())])


def test_an_unexpected_error_refuses_the_push(here, capsys, monkeypatch):  # PM16
    made(here)
    def broken(*_):
        raise RuntimeError("a message that may hold a value")
    monkeypatch.setattr(cli.gitindex, "pairs", broken)
    assert push(capsys, monkeypatch, line(head(here))) == (4, [], [UNEXPECTED])


def test_a_local_object_that_is_no_object_is_a_git_error(here, capsys, monkeypatch):  # PM17
    made(here)
    assert push(capsys, monkeypatch, line("d" * 40)) == (4, [], [GIT_FAILED.format("cat-file")])


def test_a_malformed_line_refuses_the_push(here, capsys, monkeypatch):  # PM18
    made(here)
    assert push(capsys, monkeypatch, f"refs/heads/main {head(here)} refs/heads/main\n") == (4, [], [BAD_LINE])


def test_a_shallow_repository_s_push_is_refused(here, capsys, monkeypatch, tmp_path):  # PM22
    made(here, {"a.txt": "one\n"})
    committed(here, {"a.txt": "two\n"})
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "-q", "--depth", "1", f"file://{here}", str(shallow))
    os.chdir(shallow)
    assert push(capsys, monkeypatch, line(head(shallow))) == (4, [], [SHALLOW])


def test_a_pushed_tree_goes_to_review(here, capsys, monkeypatch):  # PM23
    made(here)
    tree = head(here, "HEAD^{tree}")
    assert push(capsys, monkeypatch, line(tree, ref="refs/tags/treetag")) == (
        3, ["ref treetag: review: it names a tree, which the kit does not read; point it at a commit", "kit: review: 1 place"], [])


def test_a_tag_of_a_tag_judges_both_taggers(here, capsys, monkeypatch):  # PM26
    made(here)
    git(here, "tag", "-a", "in", "-m", "the inner tag", env=person(outside("PM26"), "COMMITTER"))
    git(here, "tag", "-a", "out", "-m", "the outer tag", "in")
    outer = head(here, "refs/tags/out")
    assert push(capsys, monkeypatch, line(outer, ref="refs/tags/out")) == (1, blocked("tag in: tagger: identity"), [])


def test_a_tag_s_own_name_is_read(here, capsys, monkeypatch):  # PM27
    made(here)
    git(here, "tag", "-a", cpf("PM27"), "-m", "a tag")
    tag = head(here, f"refs/tags/{cpf('PM27')}")
    code, out, err = push(capsys, monkeypatch, line(tag, ref="refs/tags/clean-name"))
    assert (code, out, err, cpf("PM27") in "\n".join(out)) == (1, blocked("tag [cpf]: in the name: cpf"), [], False)


# E. A ref's name (decision 72)


def test_new_refs_names_are_read_at_a_commit_the_remote_has(here, capsys, monkeypatch):  # RF1 (72, (a))
    first = made(here)
    branch, tag = f"b-{cpf('RF1b')}", f"t-{cpf('RF1t')}"
    lines = (line(first, ref=f"refs/heads/{branch}"), line(first, ref=f"refs/tags/{tag}"))
    assert push(capsys, monkeypatch, *lines) == (
        1, blocked("ref b-[cpf]: in the name: cpf", "ref t-[cpf]: in the name: cpf"), [])


def test_new_refs_with_clean_names_pass(here, capsys, monkeypatch):  # RF2 (72, (a))
    first = made(here)
    assert push(capsys, monkeypatch, line(first, ref="refs/heads/side"), line(first, ref="refs/tags/light")) == (
        0, clean(1, 1, 0, 2), [])


def test_a_deletion_is_never_read(here, capsys, monkeypatch):  # RF3 (72, (b))
    first = made(here)
    deletion = f"(delete) {ZERO} refs/heads/b-{cpf('RF3')} {first}\n"
    assert push(capsys, monkeypatch, deletion) == (0, clean(0, 0, 0, 0), [])


def test_a_term_in_a_branch_s_name_is_refused(here, capsys, monkeypatch, tmp_path):  # RF4
    rng = random.Random("P7:RF4")
    term = "".join(rng.choice("bcdfghjklmnpqrstvwxz") for _ in range(8))
    (tmp_path / "terms.txt").write_text(term + "\n")
    first = made(here)
    result = push(capsys, monkeypatch, line(first, ref=f"refs/heads/feature-{term}"), flags=("--terms", str(tmp_path / "terms.txt")))
    assert result == (1, blocked("ref feature-[private_term]: in the name: private_term"), [])


def test_a_tag_s_name_is_shown_masked(here, capsys, monkeypatch):  # RF5
    first = made(here)
    code, out, err = push(capsys, monkeypatch, line(first, ref=f"refs/tags/{cpf('RF5')}"))
    assert (code, out, err, cpf("RF5") in "\n".join(out + err)) == (1, blocked("ref [cpf]: in the name: cpf"), [], False)


def test_a_name_is_read_when_no_commit_leaves(here, capsys, monkeypatch):  # RF7 (72, (a))
    older = made(here)
    newer = committed(here, {"a.txt": "one\n"})
    branch = f"refs/heads/b-{cpf('RF7')}"
    assert push(capsys, monkeypatch, line(older, newer, ref=branch)) == (1, blocked("ref b-[cpf]: in the name: cpf"), [])


# M. Past 1,000 commits, the remote asked; and the read list (decision 76)


@pytest.fixture(scope="session")
def long_history(tmp_path_factory):
    """A bare repository of 1,001 commits, made once for the test run by `git fast-import` (the owner's precision (b)): its
    first commit holds the identities list of the tests' identity, and each next one changes one file."""
    folder = tmp_path_factory.mktemp("long") / "long.git"
    env = {**os.environ, **ENVIRONMENT, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", "--bare", str(folder)], env=env, check=True)
    who = f"author {IDENTITY} 1700000000 +0000\ncommitter {IDENTITY} 1700000000 +0000\n"
    stream = []
    for n in range(1001):
        message, body = f"commit {n}\n".encode(), f"{n}\n".encode()
        stream.append(f"commit refs/heads/main\nmark :{n + 1}\n{who}data {len(message)}\n".encode() + message)
        if n:
            stream.append(f"from :{n}\n".encode())
        else:
            listing = f"{IDENTITY}\n".encode()
            stream.append(f"M 100644 inline {FILE}\ndata {len(listing)}\n".encode() + listing + b"\n")
        stream.append(f"M 100644 inline f.txt\ndata {len(body)}\n".encode() + body + b"\n")
    subprocess.run(["git", "-C", str(folder), "fast-import", "--quiet"], input=b"".join(stream), env=env, check=True)
    return folder


def long_clone(tmp_path, long_history):
    work, remote = tmp_path / "work", tmp_path / "remote.git"
    git(tmp_path, "clone", "-q", "--bare", str(long_history), str(remote))
    git(tmp_path, "clone", "-q", str(long_history), str(work))
    git(work, "remote", "set-url", "origin", str(remote))
    os.chdir(work)
    git(work, "checkout", "-q", "-b", "new")
    return work, remote, committed(work, {"n.txt": "new\n"})


def test_past_1000_commits_the_remote_is_asked(tmp_path, capsys, monkeypatch, long_history):  # LR1
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, remote, new = long_clone(tmp_path, long_history)
    assert push(capsys, monkeypatch, line(new, ref="refs/heads/new"), location=str(remote)) == (0, clean(1, 1, 0, 1), [])


def test_an_object_the_remote_lists_and_this_repository_lacks_is_left_out(tmp_path, capsys, monkeypatch, long_history):  # LR2
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, remote, new = long_clone(tmp_path, long_history)
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(remote), str(other))
    git(other, "checkout", "-q", "-b", "other")
    committed(other, {"o.txt": "elsewhere\n"})
    git(other, "push", "-q", "origin", "other")
    os.chdir(work)
    assert push(capsys, monkeypatch, line(new, ref="refs/heads/new"), location=str(remote)) == (0, clean(1, 1, 0, 1), [])


def test_a_failed_ls_remote_refuses_the_push(tmp_path, capsys, monkeypatch, long_history):  # LR3
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, remote, new = long_clone(tmp_path, long_history)
    gone = str(tmp_path / "gone.git")
    git(work, "remote", "set-url", "origin", gone)
    code, out, err = push(capsys, monkeypatch, line(new, ref="refs/heads/new"), location=gone)
    assert (code, out, err, gone in "\n".join(out + err)) == (4, [], [GIT_FAILED.format("ls-remote")], False)


def test_below_1000_commits_a_remote_that_does_not_answer_refuses_nothing(here, capsys, monkeypatch, tmp_path):  # LR4, from P13a on
    made(here)
    git(here, "remote", "add", "origin", str(tmp_path / "gone.git"))
    new = committed(here, {"a.txt": "one\n"})
    assert push(capsys, monkeypatch, line(new, ref="refs/heads/new"), location=str(tmp_path / "gone.git")) == (
        0, clean(2, 2, 0, 1), [UNANSWERED])


def test_the_read_list_holds_what_the_mode_read(here, capsys, monkeypatch, tmp_path):  # RL1 (decision 76)
    made(here)
    sent = committed(here, {"a.txt": "one\n"})
    committed(here, {"b.txt": "two\n"})
    tip = committed(here, {"c.txt": "three\n"})
    git(here, "tag", "-a", "v1", "-m", "a tag")
    tag = head(here, "refs/tags/v1")
    listing = tmp_path / "read.txt"
    result = push(capsys, monkeypatch, line(tip, sent), line(tag, ref="refs/tags/v1"), read_list=listing)
    expected = git(here, "rev-list", "--reverse", "--topo-order", tip, f"^{sent}").decode().split() + [tag]
    assert (result, listing.read_text().split()) == ((0, clean(2, 2, 1, 2), []), expected)


# The fixes of decision 79 (the expectation of P7, its note "The fixes")


def fake_terms(folder, seed):
    """A fake terms list of one term, drawn from letters at run time; the term and the list's path."""
    rng = random.Random(f"P7:{seed}")
    term = "".join(rng.choice("bcdfghjklmnpqrstvwxz") for _ in range(8))
    path = folder.parent / "terms.txt"
    path.write_text(term + "\n")
    return term, path


def replaced(here, seed):
    """A commit adding k.txt with a planted token on its second line, replaced locally by a clean commit of the same parent;
    the replaced commit's id."""
    made(here)
    leaked = committed(here, {"k.txt": f"a line\n{token(seed)}\n"})
    clean_one = git(here, "commit-tree", head(here, "HEAD~1^{tree}"), "-p", "HEAD~1", "-m", "A commit").decode().strip()
    git(here, "replace", leaked, clean_one)
    return leaked


def test_a_replaced_commit_is_read_as_it_is(here, capsys, monkeypatch):  # VW1
    leaked = replaced(here, "VW1")
    assert push(capsys, monkeypatch, line(leaked)) == (1, blocked(f"{leaked[:12]} k.txt:2: token"), [])


def test_a_push_s_own_config_cannot_turn_the_replacements_on(here, capsys, monkeypatch):  # VW3
    leaked = replaced(here, "VW3")
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'core.usereplacerefs'='true'")
    assert push(capsys, monkeypatch, line(leaked)) == (1, blocked(f"{leaked[:12]} k.txt:2: token"), [])


def hidden_gitlink(here, seed):
    """A gitlink whose path holds a fake term, and a .gitmodules with ignore = all in the working tree alone; the commit
    that brought it and the terms list."""
    first = made(here)
    term, terms = fake_terms(here, seed)
    git(here, "update-index", "--add", "--cacheinfo", f"160000,{first},vendor-{term}")
    linked = committed(here, {})
    (here / ".gitmodules").write_text(f'[submodule "v"]\n\tpath = vendor-{term}\n\turl = ./nowhere\n\tignore = all\n')
    return linked, terms


def test_a_gitlink_hidden_by_gitmodules_is_read(here, capsys, monkeypatch):  # VW4
    linked, terms = hidden_gitlink(here, "VW4")
    assert push(capsys, monkeypatch, line(linked), flags=("--terms", str(terms))) == (
        1, blocked(f"{linked[:12]} vendor-[private_term]: in the path: private_term"), [])


def grafted(here, seed):
    """A commit with a planted token, which a later commit removes; a graft that makes the tip's parent the first commit, so
    that Git's walk leaves the token's commit out: (the token's commit, the tip, the graft's line)."""
    first = made(here)
    hidden = committed(here, {"k.txt": f"key {token(seed)}\n"})
    tip = committed(here, {"k.txt": None})
    return hidden, tip, f"{tip} {first}\n"


def test_a_grafts_file_refuses_the_push(here, capsys, monkeypatch):  # VW6
    hidden, tip, graft = grafted(here, "VW6")
    (here / ".git" / "info").mkdir(exist_ok=True)
    (here / ".git" / "info" / "grafts").write_text(graft)
    assert push(capsys, monkeypatch, line(tip)) == (4, [], [GRAFTS])


def test_a_grafts_file_named_by_the_environment_is_not_read(here, capsys, monkeypatch, tmp_path):  # VW8
    hidden, tip, graft = grafted(here, "VW8")
    (tmp_path / "grafts").write_text(graft)
    monkeypatch.setenv("GIT_GRAFT_FILE", str(tmp_path / "grafts"))
    assert push(capsys, monkeypatch, line(tip)) == (1, blocked(f"{hidden[:12]} k.txt:1: token"), [])


def co_authored(here):
    made(here)
    return committed(here, {"a.txt": "one\n"}, message=f"A subject\n\nA body.\n\nCo-authored-by: {OTHER}\n")


def test_a_push_s_own_trailer_configuration_is_not_read(here, capsys, monkeypatch):  # VW9
    found = co_authored(here)
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'trailer.separators'='#'")
    assert push(capsys, monkeypatch, line(found)) == (1, blocked(f"{found[:12]} trailer:5: identity"), [])


def test_a_comment_character_cannot_hide_a_trailer(here, capsys, monkeypatch):  # VW10
    found = co_authored(here)
    git(here, "config", "core.commentChar", "C")
    assert push(capsys, monkeypatch, line(found)) == (1, blocked(f"{found[:12]} trailer:5: identity"), [])


def test_a_trailer_s_key_setting_cannot_rename_it(here, capsys, monkeypatch):  # VW11
    found = co_authored(here)
    git(here, "config", "trailer.co-authored-by.key", "Helped-by")
    assert push(capsys, monkeypatch, line(found)) == (1, blocked(f"{found[:12]} trailer:5: identity"), [])


def test_a_name_with_a_unicode_line_separator_is_read(here, capsys, monkeypatch):  # VW14
    first = made(here)
    assert push(capsys, monkeypatch, line(first, ref="refs/heads/a\u2028b")) == (0, clean(1, 1, 0, 1), [])


def test_past_1000_commits_the_push_s_destination_is_asked(tmp_path, capsys, monkeypatch, long_history):  # RM1
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, fetched, new = long_clone(tmp_path, long_history)
    leaked = committed(work, {"k.txt": f"key {token('RM1')}\n"})
    tip = committed(work, {"k.txt": None})
    git(work, "push", "-q", "origin", "new")  # the fetch side holds it all
    destination = bare(tmp_path / "push.git")
    git(work, "config", "remote.origin.pushurl", str(destination))
    assert push(capsys, monkeypatch, line(tip, ref="refs/heads/new"), location=str(destination)) == (
        1, blocked(f"{leaked[:12]} k.txt:1: token"), ["kit: reading 1004 commits and 1004 files before anything else is said"])


def test_a_destination_ls_remote_would_rewrite_refuses_the_push(tmp_path, capsys, monkeypatch, long_history):  # RM2
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, fetched, new = long_clone(tmp_path, long_history)
    destination = bare(tmp_path / "push.git")
    git(work, "config", f"url.{fetched}.insteadOf", str(destination))
    code, out, err = push(capsys, monkeypatch, line(new, ref="refs/heads/new"), location=str(destination))
    assert (code, out, err, str(destination) in "\n".join(out + err)) == (4, [], [REWRITTEN], False)


def test_a_failed_ls_remote_prints_no_destination(tmp_path, capsys, monkeypatch, long_history):  # RM3
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    work, remote, new = long_clone(tmp_path, long_history)
    term, terms = fake_terms(work, "RM3")
    gone = str(tmp_path / f"gone-{term}-{cpf('RM3')}.git")
    code, out, err = push(capsys, monkeypatch, line(new, ref="refs/heads/new"), flags=("--terms", str(terms)), location=gone)
    shown = "\n".join(out + err)
    assert (code, out, err, gone in shown, term in shown, cpf("RM3") in shown) == (
        4, [], [GIT_FAILED.format("ls-remote")], False, False, False)


def test_an_identity_taken_off_the_list_is_read_in_a_push(here, capsys, monkeypatch):  # EX2
    first = made(here, identities=(IDENTITY, outside("EX2")))
    tip = committed(here, {FILE: f"{IDENTITY}\n"})
    assert push(capsys, monkeypatch, line(tip)) == (1, blocked(f"{first[:12]} {FILE}:2: email"), [])


def test_the_identities_list_of_now_is_the_index_s(here, capsys, monkeypatch):  # EX3
    tip = made(here, identities=(IDENTITY, outside("EX3")))
    write(here, {FILE: f"{IDENTITY}\n"})  # staged, not committed
    assert push(capsys, monkeypatch, line(tip)) == (1, blocked(f"{tip[:12]} {FILE}:2: email"), [])


def test_the_exceptions_list_of_now_is_the_index_s(here, capsys, monkeypatch):  # EX4
    made(here)
    value = token("EX4")
    leaked = committed(here, {"a.txt": f"key {value}\n"})
    exception = {"path": "a.txt", "type": "token", "sha256": hashlib.sha256(value.encode()).hexdigest(), "reason": "a test's"}
    tip = committed(here, {"a.txt": None, ".privacy-kit/exceptions.json": json.dumps([exception])})
    write(here, {".privacy-kit/exceptions.json": "[]"})  # staged, not committed
    assert push(capsys, monkeypatch, line(tip)) == (1, blocked(f"{leaked[:12]} a.txt:1: token"), [])


def test_a_typed_local_side_is_read(here, capsys, monkeypatch):  # PL1 (R-12)
    first = made(here)
    typed = line(first, ref="refs/heads/x").replace("refs/heads/x ", "HEAD@{1 minute ago} ", 1)
    assert push(capsys, monkeypatch, typed) == (0, clean(1, 1, 0, 1), [])


def test_a_tag_s_own_lines_show_its_name_masked(here, capsys, monkeypatch):  # TG1 (R-11)
    made(here)
    name = cpf("TG1")
    git(here, "tag", "-a", name, "-m", "a tag", env=person(outside("TG1"), "COMMITTER"))
    code, out, err = push(capsys, monkeypatch, line(head(here, f"refs/tags/{name}"), ref=f"refs/tags/{name}"))
    assert (code, out, err, name in "\n".join(out + err)) == (
        1, blocked("tag [cpf]: tagger: identity", "ref [cpf]: in the name: cpf"), [], False)


def test_a_review_line_shows_a_ref_s_name_masked(here, capsys, monkeypatch):  # TG2 (R-11)
    made(here)
    name = cpf("TG2")
    code, out, err = push(capsys, monkeypatch, line(head(here, "HEAD^{tree}"), ref=f"refs/tags/{name}"))
    assert (code, out, err, name in "\n".join(out + err)) == (1, [
        "ref [cpf]: in the name: cpf", "ref [cpf]: review: it names a tree, which the kit does not read; point it at a commit",
        "kit: blocked: 1 finding; 1 place in review"], [], False)


def test_an_inherited_index_file_is_not_read_by_the_push_mode(here, capsys, monkeypatch, tmp_path):  # VW20
    first = made(here)
    other = {"GIT_INDEX_FILE": str(tmp_path / "other-index")}  # another index, whose identities list leaves the tests' identity out
    listing = git(here, "hash-object", "-w", "--stdin", data=b"Some One <some@example.org>\n").decode().strip()
    git(here, "read-tree", "HEAD", env=other)
    git(here, "update-index", "--cacheinfo", f"100644,{listing},{FILE}", env=other)
    monkeypatch.setenv("GIT_INDEX_FILE", other["GIT_INDEX_FILE"])
    assert push(capsys, monkeypatch, line(first)) == (0, clean(1, 1, 0, 1), [])
