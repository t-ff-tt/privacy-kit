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
    """The kit's exit code and its lines; an exception that escapes it, by its class's name, so that a Git error left uncaught
    dies at the case's assertion (the expectation of P6, G)."""
    try:
        code = main(["--no-private-terms", *args])
    except Exception as error:
        code = type(error).__name__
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


def test_a_list_line_git_would_write_otherwise_never_matches(repo, capsys):  # ID16
    listed(repo, IDENTITY.replace(" <", "  <"))
    stage("a.txt", "one\n")
    assert run(capsys, "commit")[:2] == (1, found("author: identity", "committer: identity"))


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
