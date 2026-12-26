"""The history's reading, one judgment of a message, and the whole-repository mode (PLAN.md, 2.6 and 2.7; decisions 66, 72
and 76): the expectation of P7, A, B, C and E's RF6.

Each case makes a repository of its own, with no hook and no signing, its first commit holding the identities list of the
tests' identity (tests/repos.py), and runs `kit repository` in process from its root, with --no-private-terms unless the case
gives a fake list; each checks the exit code and every line of the standard output: the findings, each named by the first
12 digits of the commit that brought it, the lists printed whole, and the summary last. Every planted value is built at run
time from a seeded generator, and none is printed.
"""
import hashlib
import json
import os
import random
import subprocess
import time

import pytest

from canary import STALL, trap
from evaluation import planted
from privacy_kit import cli, gitindex
from privacy_kit.cli import main
from repos import ENVIRONMENT, FILE, IDENTITY, committed, git, head, made, takes, write

OFF_FLAG = "kit: private terms: off: --no-private-terms"
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"
SHALLOW = "kit: a shallow repository: its history is not all here; fetch it whole (git fetch --unshallow), then run again"
MISSING = ("kit: .privacy-kit/identities: missing: write one identity a line, Name <e-mail>, as Git records it; "
           "git var GIT_AUTHOR_IDENT shows yours")
NOT_A_REPO = "kit: Git gives no working tree here; git status says why: the whole-repository mode reads the index"
WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
UNPLACED = "message: review: a trailer Git reads is not one the kit can place; write each trailer as Key: value on a line of its own"
GRAFTS = "kit: a grafts file: Git's walk of this repository is not the history a push sends; take .git/info/grafts out, then run again"  # decision 79


@pytest.fixture
def here(tmp_path, monkeypatch):
    """An empty folder of the test's own, the current one, under a Git with the tests' identity and no system configuration."""
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    folder = tmp_path / "r"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def run(capsys, *flags, detectors=None):
    """`kit repository`: its exit code, its standard output's lines and its standard error's, the off line apart; an
    exception that escapes it rises, seen by the mutants' instrument (decision 88)."""
    code = main([*(flags or ("--no-private-terms",)), "repository"], detectors=detectors)
    out = capsys.readouterr()
    return code, out.out.splitlines(), [line for line in out.err.splitlines() if line != OFF_FLAG]


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def lists(identities=(IDENTITY,), exceptions=()):
    """The lists printed whole, before the summary (PLAN.md, 2.7)."""
    return ([f"kit: exceptions: {len(exceptions)}", *(f"kit: exception: {line}" for line in exceptions),
             f"kit: identities: {len(identities)}", *(f"kit: identity: {line}" for line in identities)])


def clean(commits, files, tags, names, **listed):
    return lists(**listed) + [f"kit: clean: {plural(commits, 'commit')}, {plural(files, 'file')}, {plural(tags, 'tag')}, "
                              f"{plural(names, 'name')}"]


def blocked(findings, *lines, reviews=0, **listed):
    tail = f"; {plural(reviews, 'place')} in review" if reviews else ""
    return [*lines, *lists(**listed), f"kit: blocked: {plural(findings, 'finding')}{tail}"]


def reviewed(places, *lines, **listed):
    return [*lines, *lists(**listed), f"kit: review: {plural(places, 'place')}"]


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


def fake_terms(folder, seed):
    """A fake terms list of one term, drawn from letters at run time; the term and the list's path."""
    rng = random.Random(f"P7:{seed}")
    term = "".join(rng.choice("bcdfghjklmnpqrstvwxz") for _ in range(8))
    path = folder.parent / "terms.txt"
    path.write_text(term + "\n")
    return term, path


# A. The history's reading


def test_each_pair_a_history_brought_is_read_once(here, capsys):  # HR1
    made(here, {"a.txt": "one\n", "keep.txt": "kept\n"})
    committed(here, {"a.txt": "two\n"})
    committed(here, {"b.txt": "three\n"})
    assert run(capsys) == (0, clean(3, 5, 0, 1), [])


def test_a_merge_s_own_file_is_read(here, capsys):  # HR2
    made(here, {"a.txt": "one\n"})
    git(here, "checkout", "-q", "-b", "topic")
    committed(here, {"t.txt": "topic\n"})
    git(here, "checkout", "-q", "main")
    committed(here, {"m.txt": "main\n"})
    git(here, "merge", "-q", "--no-ff", "--no-commit", "topic")
    write(here, {"evil.txt": f"key {token('HR2')}\n"})
    git(here, "commit", "-q", "-m", "the merge")
    merge = head(here)
    assert run(capsys) == (1, blocked(1, f"{merge[:12]} evil.txt:1: token"), [])


def test_a_renamed_path_is_read_under_its_new_name(here, capsys):  # HR3
    made(here, {"plain.txt": "one\n"})
    (here / "docs").mkdir()
    git(here, "mv", "plain.txt", f"docs/{cpf('HR3')}.txt")
    renamed = committed(here, {})
    assert run(capsys) == (1, blocked(1, f"{renamed[:12]} docs/[cpf].txt: in the path: cpf"), [])


def test_a_file_deleted_later_is_still_read(here, capsys):  # HR4
    made(here)
    brought = committed(here, {"a.txt": f"key {token('HR4')}\n"})
    committed(here, {"a.txt": None})
    assert run(capsys) == (1, blocked(1, f"{brought[:12]} a.txt:1: token"), [])


def test_a_submodule_s_path_is_read_with_no_content(here, capsys):  # HR5
    first = made(here)
    git(here, "update-index", "--add", "--cacheinfo", f"160000,{first},sub")
    committed(here, {})
    assert run(capsys) == (0, clean(2, 2, 0, 1), [])


def test_a_link_s_target_is_read_as_its_content(here, capsys):  # HR6
    made(here)
    os.symlink(planted.home_path(random.Random("P7:HR6"), "/home"), "link")
    git(here, "add", "link")
    linked = committed(here, {})
    assert run(capsys) == (1, blocked(1, f"{linked[:12]} link:1: home_path"), [])


def test_a_missing_tree_is_a_git_error(here, capsys):  # HR7
    made(here)
    committed(here, {"only.txt": "a tree of its own\n"})
    tree = head(here, "HEAD^{tree}")
    os.remove(here / ".git" / "objects" / tree[:2] / tree[2:])
    assert run(capsys) == (4, [], [GIT_FAILED.format("diff-tree")])


def test_a_path_that_is_not_utf8_prints_on_one_line(here, capsys):  # HR8
    made(here)
    blob = git(here, "hash-object", "-w", "--stdin", data=f"key {token('HR8')}\n".encode()).decode().strip()
    git(here, "update-index", "-z", "--index-info", data=b"100644 " + blob.encode() + b"\ta\xffb\nc.txt\0")
    odd = committed(here, {})
    assert run(capsys) == (1, blocked(1, f"{odd[:12]} a\\xffb\\x0ac.txt:1: token"), [])


def test_one_blob_is_searched_under_each_of_its_paths(here, capsys):  # HR9 (decision 53)
    rng = random.Random("P7:HR9")
    value = "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(12))
    line = f"{'pass' + 'word'} = {value}\n"
    first = made(here, {"notes.md": line, "settings.ini": line})
    assert run(capsys) == (1, blocked(1, f"{first[:12]} settings.ini:1: password_assignment"), [])


def test_a_latin1_message_is_read(here, capsys):  # HR10
    made(here)
    write(here, {"a.txt": "one\n"})
    git(here, "-c", "i18n.commitEncoding=ISO-8859-1", "commit", "-q", "--cleanup=verbatim", "-F", "-",
        data=f"Revis\xe3o {cpf('HR10')}\n".encode("latin-1"))
    assert run(capsys) == (1, blocked(1, f"{head(here)[:12]} message:1: cpf"), [])


# B. One judgment of a message


def test_an_old_message_is_judged(here, capsys):  # MJ2
    made(here)
    old = committed(here, {"a.txt": "one\n"}, message=f"A subject\n\nthe number {cpf('MJ2')}\n")
    committed(here, {"a.txt": "two\n"})
    assert run(capsys) == (1, blocked(1, f"{old[:12]} message:3: cpf"), [])


def test_an_old_trailer_off_the_list_is_found(here, capsys):  # MJ3
    made(here)
    old = committed(here, {"a.txt": "one\n"}, message=f"A subject\n\nCo-authored-by: {outside('MJ3')}\n")
    assert run(capsys) == (1, blocked(1, f"{old[:12]} trailer:3: email, identity"), [])


def test_a_tag_s_message_is_judged(here, capsys):  # MJ4
    made(here)
    git(here, "tag", "-a", "v1", "--cleanup=verbatim", "-F", "-", data=f"mail {planted.email(random.Random('P7:MJ4'))}\n".encode())
    assert run(capsys) == (1, blocked(1, "tag v1: message:1: email"), [])


def test_a_tag_s_trailer_off_the_list_is_found(here, capsys):  # MJ5 (doubt 16)
    made(here)
    git(here, "tag", "-a", "v1", "--cleanup=verbatim", "-F", "-", data=f"A tag\n\nSigned-off-by: {outside('MJ5')}\n".encode())
    assert run(capsys) == (1, blocked(1, "tag v1: trailer:3: email, identity"), [])


def test_a_term_in_a_tag_s_message_is_found(here, capsys):  # MJ6 (doubt 15)
    made(here)
    term, terms = fake_terms(here, "MJ6")
    git(here, "tag", "-a", "v1", "--cleanup=verbatim", "-F", "-", data=f"the {term} release\n".encode())
    assert run(capsys, "--terms", str(terms)) == (1, blocked(1, "tag v1: message:1: private_term"), [])


def test_an_old_trailer_that_cannot_be_placed_goes_to_review(here, capsys, monkeypatch):  # MJ7 (decision 69)
    # decision 79: no configuration reaches the trailers' reading, so the command's output is given in process, a trailer
    # the message does not hold as Git writes it, as a Git of another version that read it otherwise would give it
    made(here)
    old = committed(here, {"a.txt": "one\n"}, message="A subject\n\nCo-authored-by=Else Where <else@example.com>\n")
    real = gitindex.run

    def answered(args, data=None, inherit=False, trailers=False):  # the command's output alone, for that message alone
        if args[:1] == ["interpret-trailers"] and b"Co-authored-by=" in data:
            return subprocess.CompletedProcess(args, 0, b"Co-authored-by: Else Where <else@example.com>\n", b"")
        return real(args, data, inherit, trailers)
    monkeypatch.setattr(gitindex, "run", answered)
    assert run(capsys) == (3, reviewed(1, f"{old[:12]} {UNPLACED}"), [])


# C. The whole-repository mode


def test_a_clean_history_is_clean(here, capsys):  # WR1
    first = made(here, {"a.txt": "one\n"})
    git(here, "checkout", "-q", "-b", "side")
    committed(here, {"b.txt": "two\n"})
    git(here, "tag", "-a", "at2", "-m", "an annotated tag")
    git(here, "checkout", "-q", "main")
    git(here, "tag", "lt", first)
    assert run(capsys) == (0, clean(2, 3, 1, 4), [])


def test_a_value_in_the_first_commit_is_found(here, capsys):  # WR2
    first = made(here, {"a.txt": f"key {token('WR2')}\n"})
    committed(here, {"a.txt": "clean now\n"})
    assert run(capsys) == (1, blocked(1, f"{first[:12]} a.txt:1: token"), [])


def test_a_branch_not_checked_out_is_read(here, capsys):  # WR3
    made(here)
    git(here, "checkout", "-q", "-b", "side")
    side = committed(here, {"b.txt": f"key {token('WR3')}\n"})
    git(here, "checkout", "-q", "main")
    assert run(capsys) == (1, blocked(1, f"{side[:12]} b.txt:1: token"), [])


def test_a_commit_only_a_tag_reaches_is_read(here, capsys):  # WR4
    made(here)
    git(here, "checkout", "-q", "-b", "gone")
    tagged = committed(here, {"t.txt": f"key {token('WR4')}\n"})
    git(here, "tag", "kept")
    git(here, "checkout", "-q", "main")
    git(here, "branch", "-q", "-D", "gone")
    assert run(capsys) == (1, blocked(1, f"{tagged[:12]} t.txt:1: token"), [])


def test_an_old_author_off_the_list_is_found(here, capsys):  # WR5
    made(here)
    old = committed(here, {"a.txt": "one\n"}, env=person(outside("WR5"), "AUTHOR"))
    committed(here, {"a.txt": "two\n"})
    assert run(capsys) == (1, blocked(1, f"{old[:12]} author: identity"), [])


def test_an_old_committer_off_the_list_is_found(here, capsys):  # WR6
    made(here)
    old = committed(here, {"a.txt": "one\n"}, env=person(outside("WR6"), "COMMITTER"))
    assert run(capsys) == (1, blocked(1, f"{old[:12]} committer: identity"), [])


def test_a_tagger_off_the_list_is_found(here, capsys):  # WR7
    made(here)
    git(here, "tag", "-a", "v2", "-m", "a tag", env=person(outside("WR7"), "COMMITTER"))
    assert run(capsys) == (1, blocked(1, "tag v2: tagger: identity"), [])


def test_a_shallow_repository_is_refused(here, capsys, tmp_path):  # WR8
    made(here, {"a.txt": "one\n"})
    committed(here, {"a.txt": "two\n"})
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "-q", "--depth", "1", f"file://{here}", str(shallow))
    os.chdir(shallow)
    assert run(capsys) == (4, [], [SHALLOW])


def test_the_exceptions_list_lifts_an_old_hit(here, capsys):  # WR9
    made(here)
    value = token("WR9")
    committed(here, {"a.txt": f"key {value}\n"})
    digest = hashlib.sha256(value.encode()).hexdigest()
    exception = {"path": "a.txt", "type": "token", "sha256": digest, "reason": "a test's"}
    committed(here, {"a.txt": None, ".privacy-kit/exceptions.json": json.dumps([exception])})
    assert run(capsys) == (0, clean(3, 3, 0, 1, exceptions=[f"a.txt: token: {digest}: a test's"]), [])


def test_the_identities_list_s_old_versions_keep_its_exception(here, capsys):  # WR10
    listed, commented = outside("WR10"), outside("WR10 comment")  # a listed address outside the reserved domains, as the owner's
    made(here, identities=(IDENTITY, listed))
    old = committed(here, {FILE: f"{IDENTITY}\n{listed}\n# {commented}\n"})
    committed(here, {FILE: f"{IDENTITY}\n{listed}\n"})
    assert run(capsys) == (1, blocked(1, f"{old[:12]} {FILE}:3: email", identities=(IDENTITY, listed)), [])


def test_the_lists_are_printed_whole(here, capsys):  # WR11
    second = "Kit Other <other@example.org>"
    made(here, identities=(IDENTITY, second))
    exception = {"path": "x.txt", "type": "review", "sha256": "0" * 64, "reason": "a test's"}
    committed(here, {".privacy-kit/exceptions.json": json.dumps([exception])})
    assert run(capsys) == (0, clean(2, 2, 0, 1, identities=(IDENTITY, second), exceptions=[f"x.txt: review: {'0' * 64}: a test's"]), [])


def test_no_private_terms_wins_over_required(here, capsys):  # WR12
    made(here, {".privacy-kit/config.toml": 'private_terms = "required"\n'})
    code = main(["--no-private-terms", "repository"])
    out = capsys.readouterr()
    assert (code, out.out.splitlines(), out.err.splitlines()) == (0, clean(1, 2, 0, 1), [OFF_FLAG])


def test_a_term_in_an_old_path_is_found(here, capsys):  # WR13
    made(here)
    term, terms = fake_terms(here, "WR13")
    old = committed(here, {f"{term}.txt": "one\n"})
    committed(here, {f"{term}.txt": None})
    assert run(capsys, "--terms", str(terms)) == (1, blocked(1, f"{old[:12]} [private_term].txt: in the path: private_term"), [])


def test_a_ref_that_names_a_blob_goes_to_review(here, capsys):  # WR14
    made(here)
    blob = git(here, "hash-object", "-w", "--stdin", data=b"loose\n").decode().strip()
    git(here, "tag", "blobtag", blob)
    assert run(capsys) == (3, reviewed(1, "ref blobtag: review: it names a blob, which the kit does not read; point it at a commit"), [])


def test_a_repository_with_no_commit_is_clean(here, capsys):  # WR15
    git(here, "-c", "init.defaultBranch=main", "init", "-q")
    write(here, {FILE: f"{IDENTITY}\n"})
    assert run(capsys) == (0, clean(0, 0, 0, 0), [])


def test_a_stash_is_read(here, capsys):  # WR16
    made(here, {"a.txt": "one\n"})
    (here / "a.txt").write_text(f"key {token('WR16')}\n")
    git(here, "stash", "-q")
    assert run(capsys) == (1, blocked(1, f"{head(here, 'refs/stash')[:12]} a.txt:1: token"), [])


def test_no_identities_list_is_a_configuration_error(here, capsys):  # WR17 (decision 67)
    git(here, "-c", "init.defaultBranch=main", "init", "-q")
    write(here, {"a.txt": "one\n"})
    git(here, "commit", "-q", "-m", "one")
    assert run(capsys) == (4, [], [MISSING])


def test_a_blob_kept_across_fifty_commits_counts_once(here, capsys):  # WR18
    made(here)
    committed(here, {"keep.txt": "kept\n"})
    for n in range(49):
        committed(here, {"n.txt": f"{n}\n"})
    assert run(capsys) == (0, clean(51, 51, 0, 1), [])


def test_not_a_repository(here, capsys):  # WR19
    assert run(capsys) == (4, [], [NOT_A_REPO])


def test_a_detached_head_is_read(here, capsys):  # WR20
    made(here)
    git(here, "checkout", "-q", "--detach")
    detached = committed(here, {"d.txt": f"key {token('WR20')}\n"})
    assert run(capsys) == (1, blocked(1, f"{detached[:12]} d.txt:1: token"), [])


@pytest.mark.clock
def test_the_trap_in_an_old_commit_ends_in_review(here, capsys):  # WR21 (2.3)
    made(here)
    old = committed(here, {"trap.txt": trap()})
    committed(here, {"trap.txt": None})
    start = time.monotonic()
    result = run(capsys, detectors=(*cli.RULES, STALL))
    seconds = time.monotonic() - start
    assert result == (3, reviewed(1, f"{old[:12]} trap.txt: review: its search passed 2 s; {WAY}"), [takes(f"{old[:12]} trap.txt", trap())])
    assert seconds < 5


# E. A ref's name, in the whole-repository mode


def test_a_remote_tracking_ref_s_name_is_read(here, capsys):  # RF6 (decision 72)
    first = made(here)
    git(here, "update-ref", f"refs/remotes/origin/{cpf('RF6')}", first)
    assert run(capsys) == (1, blocked(1, "ref origin/[cpf]: in the name: cpf"), [])


# The fixes of decision 79 (the expectation of P7, its note "The fixes")


def test_a_replaced_commit_is_read_as_it_is(here, capsys, monkeypatch):  # VW2
    for role in ("AUTHOR", "COMMITTER"):  # fixed dates, so that the replace ref's name, read as every ref's, is the same each run
        monkeypatch.setenv(f"GIT_{role}_DATE", "1700000000 +0000")
    made(here)
    leaked = committed(here, {"k.txt": f"a line\n{token('VW2')}\n"})
    clean_one = git(here, "commit-tree", head(here, "HEAD~1^{tree}"), "-p", "HEAD~1", "-m", "A commit").decode().strip()
    git(here, "replace", leaked, clean_one)
    assert run(capsys) == (1, blocked(1, f"{leaked[:12]} k.txt:2: token"), [])


def test_a_gitlink_hidden_by_gitmodules_is_read(here, capsys):  # VW5
    first = made(here)
    term, terms = fake_terms(here, "VW5")
    git(here, "update-index", "--add", "--cacheinfo", f"160000,{first},vendor-{term}")
    linked = committed(here, {})
    (here / ".gitmodules").write_text(f'[submodule "v"]\n\tpath = vendor-{term}\n\turl = ./nowhere\n\tignore = all\n')
    assert run(capsys, "--terms", str(terms)) == (1, blocked(1, f"{linked[:12]} vendor-[private_term]: in the path: private_term"), [])


def test_a_grafts_file_is_refused(here, capsys):  # VW7
    first = made(here)
    committed(here, {"k.txt": f"key {token('VW7')}\n"})
    tip = committed(here, {"k.txt": None})
    (here / ".git" / "info").mkdir(exist_ok=True)
    (here / ".git" / "info" / "grafts").write_text(f"{tip} {first}\n")
    assert run(capsys) == (4, [], [GRAFTS])


def test_a_name_with_a_unicode_line_separator_is_read(here, capsys):  # VW13
    made(here)
    git(here, "branch", "a\u2028b")
    assert run(capsys) == (0, clean(1, 1, 0, 2), [])


def test_an_identity_taken_off_the_list_is_read(here, capsys):  # EX1
    first = made(here, identities=(IDENTITY, outside("EX1")))
    committed(here, {FILE: f"{IDENTITY}\n"})
    assert run(capsys) == (1, blocked(1, f"{first[:12]} {FILE}:2: email"), [])


def test_an_identity_on_the_list_of_now_stays_exempt_in_old_versions(here, capsys):  # EX5
    kept = outside("EX5")
    made(here, identities=(IDENTITY, kept))
    committed(here, {FILE: f"{kept}\n{IDENTITY}\n"})
    assert run(capsys) == (0, clean(2, 2, 0, 1, identities=(kept, IDENTITY)), [])


def test_a_missing_blob_of_the_history_goes_to_review(here, capsys):  # MB1 (R-06)
    made(here)
    old = committed(here, {"only.txt": "a blob of its own\n"})
    committed(here, {"only.txt": None})
    blob = head(here, f"{old}:only.txt")
    os.remove(here / ".git" / "objects" / blob[:2] / blob[2:])
    assert run(capsys) == (3, reviewed(1, f"{old[:12]} only.txt: review: unreadable; make it readable, or leave it out"), [])
