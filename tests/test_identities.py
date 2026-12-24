"""The identity check (PLAN.md, 2.8; decisions 12, 66 and 67), the message mode (2.6; decision 50) and a Git error
(PLAN.md, 3): the expectation of P6, D, E and G.

Each case makes a repository in its own folder, with no hook, its identities list committed by tests/repos.py unless the
case is about the list, and runs the kit in process from its root; each checks the whole standard output and the exit
code, and the standard error's lines where the case is about them. Identities are of reserved domains, unless the case
needs one outside them, which is built at run time; every planted value is built at run time from a seeded generator.
"""
import os
import random
import subprocess
from pathlib import Path

import pytest

from evaluation import planted
from privacy_kit import gitindex
from privacy_kit.cli import main
from repos import ENVIRONMENT, IDENTITY, listed

MESSAGE_CLEAN = "kit: clean: the message"
MISSING = ("kit: .privacy-kit/identities: missing: write one identity a line, Name <e-mail>, as Git records it; "
           "git var GIT_AUTHOR_IDENT shows yours")
CLAUDE = ("Claude Opus 5.5", "Claude Sonnet 5.5", "Claude Fable 5.2", "Claude Haiku 5.5")
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"


def anthropic(name):
    return f"{name} <noreply" + "@" + "anthropic" + ".com>"


def outside(rng):
    """An identity whose e-mail is outside the reserved domains, built at run time."""
    return f"Out Side <{planted.email(rng)}>"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)
    git("-c", "init.defaultBranch=main", "init", "-q")
    return tmp_path


def git(*args):
    return subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                          capture_output=True, check=True).stdout


def stage(name, text):
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(text)
    git("add", "--", name)


def run(capsys, *args):
    """The kit's exit code and its lines; an exception that escapes it rises, seen by the mutants' instrument (decision 88;
    the expectation of P6, G, by main's root handler since decision 69)."""
    code = main(["--no-private-terms", *args])
    out = capsys.readouterr()
    return code, out.out.splitlines(), [line for line in out.err.splitlines() if "private terms: off" not in line]


def message(capsys, text, raw=None):
    Path("msg.txt").write_bytes(raw if raw is not None else text.encode())
    return run(capsys, "hook", "commit-msg", "--", "msg.txt")


def found(*lines):
    return [*lines, f"kit: blocked: {len(lines)} finding{'s' if len(lines) > 1 else ''}"]


def test_a_listed_author_and_committer_pass(repo, capsys):  # ID1
    listed(repo)
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (0, ["kit: clean: 1 file"], [])


def test_an_author_off_the_list_is_refused(repo, capsys, monkeypatch):  # ID2
    listed(repo)
    other = outside(random.Random("P6:ID2"))
    monkeypatch.setenv("GIT_AUTHOR_NAME", other.split(" <")[0])
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", other.split(" <")[1].rstrip(">"))
    stage("a.txt", "one\n")
    code, out, err = run(capsys, "commit")
    printed = "\n".join(out + err)
    assert (code, out, other.split(" <")[1].rstrip(">") in printed, "Out Side" in printed) == (
        1, found("author: identity"), False, False)


def test_a_committer_off_the_list_is_refused(repo, capsys, monkeypatch):  # ID3
    listed(repo)
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "other@example.com")
    stage("a.txt", "one\n")
    assert run(capsys, "commit")[:2] == (1, found("committer: identity"))


def test_an_e_mail_in_other_capitals_is_not_the_pair(repo, capsys, monkeypatch):  # ID6
    listed(repo)
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", ENVIRONMENT["GIT_AUTHOR_EMAIL"].upper())
    stage("a.txt", "one\n")
    assert run(capsys, "commit")[:2] == (1, found("author: identity"))


def test_comments_and_blank_lines_in_the_list(repo, capsys):  # ID7
    listed(repo, "# the identities of this repository", "", IDENTITY, "   ")
    stage("a.txt", "one\n")
    assert run(capsys, "commit")[:2] == (0, ["kit: clean: 1 file"])


def test_a_malformed_line_is_exit_4(repo, capsys):  # ID8
    listed(repo, IDENTITY, "Kit Test kit at example.com")
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (4, [], ["kit: .privacy-kit/identities: line 2 is not Name <e-mail>"])


def test_no_list_is_exit_4(repo, capsys):  # ID9 (decision 67)
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (4, [], [MISSING])


def test_the_list_is_read_from_the_index(repo, capsys):  # ID10
    listed(repo)
    Path(".privacy-kit/identities").write_text("Someone Else <else@example.com>\n")  # not staged
    stage("a.txt", "one\n")
    assert run(capsys, "commit")[:2] == (0, ["kit: clean: 1 file"])


def test_the_scan_mode_reads_no_identity(repo, capsys):  # ID18
    Path("a.txt").write_text("one\n")
    assert run(capsys, "scan", "a.txt") == (0, ["kit: clean: 1 file"], [])


# the trailers


def test_claudes_four_pairs_pass_as_trailers(repo, capsys):  # ID11
    listed(repo, IDENTITY, *map(anthropic, CLAUDE))
    trailers = "".join(f"Co-Authored-By: {anthropic(name)}\n" for name in CLAUDE)
    assert message(capsys, f"A subject\n\nA body.\n\n{trailers}") == (0, [MESSAGE_CLEAN], [])


def test_a_fifth_models_trailer_is_refused_and_named(repo, capsys):  # ID12
    listed(repo, IDENTITY, *map(anthropic, CLAUDE))
    code, out, err = message(capsys, f"A subject\n\nA body.\n\nCo-Authored-By: {anthropic('Claude Opus 9')}\n")
    assert (code, out, err) == (1, found("trailer:5: email, identity"), [
        "kit: trailer:5: if that trailer's identity is yours, or the pair of a model you use, add it to .privacy-kit/identities, "
        "as Git records it"])


def test_the_commit_that_adds_a_models_pair_passes(repo, capsys):  # ID13
    listed(repo, IDENTITY, *map(anthropic, CLAUDE))
    with open(".privacy-kit/identities", "a") as handle:
        handle.write(anthropic("Claude Opus 9") + "\n")
    git("add", "--", ".privacy-kit/identities")
    assert message(capsys, f"A subject\n\nCo-Authored-By: {anthropic('Claude Opus 9')}\n") == (0, [MESSAGE_CLEAN], [])


def test_a_trailer_shaped_line_outside_the_trailers_is_text(repo, capsys):  # ID14
    listed(repo)
    other = outside(random.Random("P6:ID14"))
    text = f"A subject\n\nSigned-off-by: {other}\n\nA last paragraph of the body, not a trailer.\n"
    assert message(capsys, text)[:2] == (1, found("message:3: email"))


@pytest.mark.parametrize("key", ["co-authored-by", "Co-Authored-By", "Signed-off-by"])
def test_a_trailers_key_ignores_case(repo, capsys, key):  # ID15
    listed(repo)
    assert message(capsys, f"A subject\n\n{key}: Someone Else <else@example.com>\n")[:2] == (1, found("trailer:3: identity"))


@pytest.mark.parametrize("ending, asked, refused", [
    ("", 0, False), ("Reviewed-by: {other}", 0, False), ("Signed off by one, and co authored by no one", 0, False),  # SH1
    ("Co-authored-by: {listed}", 1, False), ("Co-authored-by: {other}", 1, True), ("SIGNED-OFF-BY: {other}", 1, True),  # SH2
    ("Signed-off-by: {other}\n\nThe end.", 1, False)],
    ids=["none", "another key", "its words alone", "listed", "off the list", "in capitals", "in the body"])
def test_git_is_asked_for_the_trailers_only_when_a_key_is_there(repo, capsys, monkeypatch, ending, asked, refused):  # SH1 and SH2 (P12, D)
    listed(repo)
    calls, real = [], gitindex.parsed_trailers
    monkeypatch.setattr(gitindex, "parsed_trailers", lambda root, text: calls.append(text) or real(root, text))
    done = message(capsys, "A subject\n\n" + ending.format(listed=IDENTITY, other="Someone Else <else@example.com>") + "\n")[:2]
    assert (len(calls), done) == (asked, (1, found("trailer:3: identity")) if refused else (0, [MESSAGE_CLEAN]))


def test_a_trailer_with_two_identities_is_refused(repo, capsys):  # ID17
    listed(repo)
    assert message(capsys, f"A subject\n\nCo-authored-by: {IDENTITY}, Else <else@example.com>\n")[:2] == (1, found("trailer:3: identity"))


# the message mode


def formatted_cpf(name):
    value = planted.cpf(random.Random(f"P6:{name}"))
    return f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"


def test_a_value_in_the_message_blocks(repo, capsys):  # MS1
    listed(repo)
    assert message(capsys, f"A subject\n\nthe {formatted_cpf('MS1')} here\n") == (1, found("message:3: cpf"), [])


def test_a_clean_message_passes(repo, capsys):  # MS3
    listed(repo)
    assert message(capsys, "A subject\n\nA body.\n") == (0, [MESSAGE_CLEAN], [])


def test_only_a_quoted_password_counts_in_a_message(repo, capsys):  # MS4
    listed(repo)
    g = random.Random("P6:MS4")  # one generator: a new one per character drew one character twelve times, which passes as a marker
    value = "".join(g.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(12))
    assert message(capsys, f"A subject\n\npassword: {value}\n") == (0, [MESSAGE_CLEAN], [])
    assert message(capsys, f'A subject\n\npassword = "{value}"\n')[:2] == (1, found("message:3: password_assignment"))


@pytest.mark.parametrize("arguments", [["--", "nowhere.txt"], ["--"]], ids=["a missing file", "no argument"])
def test_a_missing_message_file_is_exit_4(repo, capsys, arguments):  # MS5
    listed(repo)
    code = main(["--no-private-terms", "hook", "commit-msg", *arguments])
    out = capsys.readouterr()
    assert (code, out.out, [line for line in out.err.splitlines() if "private terms" not in line]) == (
        4, "", ["kit: the message file is missing: the commit-msg hook reads the file Git gives it"])


def test_a_latin_1_message_is_read(repo, capsys):  # MS6
    listed(repo)
    raw = "Um título\n\nsenha da ação\n".encode("latin-1") + f"o {formatted_cpf('MS6')}\n".encode()
    assert message(capsys, "", raw=raw)[:2] == (1, found("message:4: cpf"))


def test_lines_count_at_newlines_only(repo, capsys):  # MS7
    listed(repo)
    assert message(capsys, f"A subject\rstill one\n\n{formatted_cpf('MS7')}\n")[:2] == (1, found("message:3: cpf"))


def test_the_sessions_attribution_trailer_passes(repo, capsys):  # MS8
    listed(repo, IDENTITY, *map(anthropic, CLAUDE))
    assert message(capsys, f"A subject\n\nA body.\n\nCo-Authored-By: {anthropic(CLAUDE[0])}\n") == (0, [MESSAGE_CLEAN], [])


# a Git error


def test_an_index_git_cannot_read_is_exit_4(repo, capsys, monkeypatch):  # GE1
    listed(repo)
    stage("a.txt", "one\n")
    Path("garbage").write_bytes(b"not an index at all")
    monkeypatch.setenv("GIT_INDEX_FILE", str(repo / "garbage"))
    code, out, err = run(capsys, "commit")
    assert (code, out, err) == (4, [], [GIT_FAILED.format("diff")])


def test_no_git_is_exit_4(repo, capsys, monkeypatch):  # GE2
    listed(repo)
    monkeypatch.setenv("PATH", str(repo / "nothing"))
    assert run(capsys, "commit") == (4, [], ["kit: Git was not found: install it, or put it on the PATH"])


def test_a_git_var_that_fails_is_exit_4(repo, capsys, monkeypatch):  # GE3
    listed(repo)
    stage("a.txt", "one\n")
    for key in ENVIRONMENT:
        monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    git("config", "user.useConfigOnly", "true")
    assert run(capsys, "commit") == (4, [], [GIT_FAILED.format("var")])


def test_an_authors_e_mail_and_term_are_judged_by_the_identity_alone(repo, capsys, monkeypatch):  # ID19, doubt 10's (a)
    g = random.Random("P6:ID19")
    term = "".join(g.choice("bcdfghjklmnpqrstvwxz") for _ in range(7))
    name, email = f"{term.capitalize()} Out", planted.email(g)
    monkeypatch.setenv("GIT_AUTHOR_NAME", name)
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", email)
    Path("list.txt").write_text(f"{term}\n")
    results = []
    for identities in ((IDENTITY, f"{name} <{email}>"), (IDENTITY,)):
        listed(repo, *identities)
        stage("a.txt", f"one {len(results)}\n")
        code = main(["--terms", "list.txt", "commit"])
        results.append((code, capsys.readouterr().out.splitlines()))
    assert results == [(0, ["kit: clean: 1 file"]), (1, found("author: identity"))]


# the fixes of the blind reviewer's and the review tool's findings (the expectation of P6, its note "The fixes"; decision 69)

HINT_LINE = ("kit: trailer:{}: if that trailer's identity is yours, or the pair of a model you use, add it to .privacy-kit/identities, "
             "as Git records it")
ELSE = "Else Where <else" + "@" + "example.com>"
UNPLACED = "message: review: a trailer Git reads is not one the kit can place; write each trailer as Key: value on a line of its own"


def fake_term(name):
    g = random.Random(f"P6:{name}")
    return "".join(g.choice("bcdfghjklmnpqrstvwxz") for _ in range(7))


def test_an_exception_never_lifts_a_term_in_the_commit_mode(repo, capsys):  # EX-T2 (R-01)
    import hashlib
    import json
    listed(repo)
    t = fake_term("EX-T2")
    Path("list.txt").write_text(f"{t}\n")
    stage(".privacy-kit/exceptions.json", json.dumps([
        {"path": "a.txt", "type": "private_term", "sha256": hashlib.sha256(t.encode()).hexdigest(), "reason": "EX-T2"}]))
    stage("a.txt", f"{t}\n")
    code = main(["--terms", "list.txt", "commit"])
    out = capsys.readouterr()
    assert (code, out.out.splitlines(), out.err.splitlines()) == (
        4, [], ["kit: .privacy-kit/exceptions.json: exception 1: of the type private_term, which no exception lifts (PLAN.md, 2.5)"])


def test_a_comment_shaped_like_an_identity_is_no_identity(repo, capsys):  # ID20 (R-02)
    listed(repo)
    t = fake_term("ID20")
    Path("list.txt").write_text(f"{t}\n")
    comment = f"# {t.capitalize()} Other <{planted.email(random.Random('P6:ID20'))}>"
    Path(".privacy-kit/identities").write_text(f"{comment}\n{IDENTITY}\n")
    scanned = main(["--terms", "list.txt", "scan", ".privacy-kit/identities"]), capsys.readouterr().out.splitlines()
    git("add", "--", ".privacy-kit/identities")
    committed = main(["--terms", "list.txt", "commit"]), capsys.readouterr().out.splitlines()
    assert (scanned, committed) == ((1, found(".privacy-kit/identities:1: email, private_term")),) * 2


def test_an_identities_list_with_crlf_is_read(repo, capsys):  # ID21 (the tool's eighth)
    other = outside(random.Random("P6:ID21"))
    Path(".privacy-kit").mkdir()
    Path(".privacy-kit/identities").write_bytes(f"{IDENTITY}\r\n{other}\r\n".encode())
    git("add", "--", ".privacy-kit/identities")
    git("commit", "-q", "-m", "the identities list, with CRLF")
    stage("a.txt", "one\n")
    assert (run(capsys, "commit")[:2], run(capsys, "scan", ".privacy-kit/identities")[:2]) == (
        (0, ["kit: clean: 1 file"]), (0, ["kit: clean: 1 file"]))


def test_the_identities_file_is_the_list_however_its_path_is_written(repo, capsys):  # ID22 (the tool's seventh)
    listed(repo, IDENTITY, outside(random.Random("P6:ID22")))
    assert run(capsys, "scan", "./.privacy-kit/identities")[:2] == (0, ["kit: clean: 1 file"])


def test_a_listed_trailer_after_a_line_of_hyphens_passes(repo, capsys):  # TR1 (R-03)
    other = outside(random.Random("P6:TR1"))
    listed(repo, IDENTITY, other)
    assert message(capsys, f"A subject\n\nA body.\n\n---\n\nMore of the body.\n\nCo-Authored-By: {other}\n") == (0, [MESSAGE_CLEAN], [])


def test_a_trailer_off_the_list_after_a_line_of_hyphens_is_refused(repo, capsys):  # TR2 (R-03)
    listed(repo)
    assert message(capsys, f"A subject\n\nA body.\n\n---\n\nMore of the body.\n\nCo-Authored-By: {ELSE}\n") == (
        1, found("trailer:9: identity"), [HINT_LINE.format(9)])


@pytest.mark.parametrize("separator", ["\r", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", " ", " "],
                         ids=["cr", "vt", "ff", "fs", "gs", "rs", "nel", "ls", "ps"])
def test_two_identities_in_a_trailer_by_any_separator(repo, capsys, separator):  # TR3 (R-04): ID17 by its separator
    listed(repo)
    assert message(capsys, f"A subject\n\nCo-authored-by: {IDENTITY}{separator}{ELSE}\n")[:2] == (1, found("trailer:3: identity"))


def test_a_trailer_that_cannot_be_placed_goes_to_review(repo, capsys, monkeypatch):  # TR4 (the tool's third; the reviewer's fourth doubt)
    # decision 79: no configuration reaches the trailers' reading, so the command's output is given in process, a trailer
    # the message does not hold as Git writes it, as a Git of another version that read it otherwise would give it
    listed(repo)
    real = gitindex.run

    def answered(args, data=None, inherit=False, trailers=False):  # the command's output alone
        if args[:1] == ["interpret-trailers"]:
            return subprocess.CompletedProcess(args, 0, f"Co-authored-by: {ELSE}\n".encode(), b"")
        return real(args, data, inherit, trailers)
    monkeypatch.setattr(gitindex, "run", answered)
    assert message(capsys, f"A subject\n\nCo-authored-by={ELSE}\n")[:2] == (3, [UNPLACED, "kit: review: 1 file"])


def test_a_folded_trailer_is_read_whole(repo, capsys):  # TR5 (the tool's fifth)
    other = outside(random.Random("P6:TR5"))
    listed(repo, IDENTITY, other)
    assert (message(capsys, f"A subject\n\nCo-authored-by:\n {other}\n"), message(capsys, f"A subject\n\nCo-authored-by:\n {ELSE}\n")) == (
        (0, [MESSAGE_CLEAN], []), (1, found("trailer:3: identity"), [HINT_LINE.format(3)]))


def test_a_commit_s_own_trailer_configuration_is_not_read(repo, capsys, monkeypatch):  # VW12 (decision 79)
    listed(repo)
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'trailer.separators'='#'")
    code, out, err = message(capsys, "A subject\n\nA body.\n\nCo-authored-by: Other One <other@example.org>\n")
    assert (code, out) == (1, found("trailer:5: identity"))


def test_a_commit_s_own_git_c_identity_is_the_committer_s(repo, capsys, monkeypatch):  # CR1 (decision 79, its note of 21:04)
    listed(repo)
    git("config", "user.name", "Kit Test")
    git("config", "user.email", "kit@example.com")  # the repository's own identity, on the list
    other = "other" + "@" + "example.org"  # as Git gives a pre-commit hook a commit's own `git -c user.email=<other>`: the author's
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", other)  # variables set to it, the committer's not, the setting in GIT_CONFIG_PARAMETERS
    monkeypatch.delenv("GIT_COMMITTER_NAME")
    monkeypatch.delenv("GIT_COMMITTER_EMAIL")
    stage("a.txt", "one\n")
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", f"'user.email'='{other}'")
    assert run(capsys, "commit")[:2] == (1, found("author: identity", "committer: identity"))


def test_a_git_dir_apart_from_its_work_tree_is_read(tmp_path, capsys, monkeypatch):  # CR2 (decision 79, its note of 21:04)
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    apart, tree = tmp_path / "apart.git", tmp_path / "tree"
    tree.mkdir()
    monkeypatch.setenv("GIT_DIR", str(apart))  # as Git names a git dir apart to its hooks
    monkeypatch.setenv("GIT_WORK_TREE", str(tree))
    monkeypatch.chdir(tree)
    git("-c", "init.defaultBranch=main", "init", "-q")
    listed(tree)
    value = planted.token(random.Random("P7:CR2"), "ghp_").reveal()
    stage("k.txt", f"key {value}\n")
    assert run(capsys, "commit")[:2] == (1, found("k.txt:1: token"))
