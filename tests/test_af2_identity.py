"""AF2, D: the kit's reading of an identity (decision 85; PLAN.md, 2.8, its note of 2026-11-28): a line of
`.privacy-kit/identities` that Git would record otherwise is a configuration error, exit 4, with its line's number and never its
name nor its e-mail; the kit follows Git byte by byte, its table taken from `git var` here; the date of `git var`'s identity is
cut by its position, and a trailer's value is trimmed of what Git trims alone.

Every identity outside the reserved domains is built at run time; nothing here writes one whole.
"""
import io
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

from caught import caught
from evaluation import planted
from gits import VERSION
from privacy_kit import identities
from privacy_kit.cli import main
from repos import EMAIL, ENVIRONMENT, IDENTITY, NAME, committed, listed, made

NOT_AS_GIT = "kit: .privacy-kit/identities: line {} is not as Git records it"
CRUD_ENDS = (" ", "\t", "<", ">", '"', "'", ",", ":", ";", "\\")  # Git strips these at a name's ends (decision 85)
EMAIL_ENDS = ('"', "'", ",", ":", ";", "\\")
AT = "@"


def malformed():
    return (identities.Malformed,)


def parsed(*lines):
    """The list's identities as the kit reads them, or the refusal, as a value."""
    return caught(malformed, lambda: identities.parse("".join(f"{line}\n" for line in lines).encode()))


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)
    git("-c", "init.defaultBranch=main", "init", "-q")
    return tmp_path


def git(*args, data=None):
    return subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args], input=data,
                          capture_output=True, check=True).stdout


def stage(name, text):
    Path(name).write_text(text)
    git("add", "--", name)


def run(capsys, *args):
    code = main(["--no-private-terms", *args])
    out = capsys.readouterr()
    return code, out.out.splitlines(), [line for line in out.err.splitlines() if "private terms: off" not in line]


def as_person(monkeypatch, name, email=EMAIL):
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", name)
        monkeypatch.setenv(f"GIT_{role}_EMAIL", email)


@pytest.mark.parametrize("end", CRUD_ENDS, ids=[f"U+{ord(c):04X}" for c in CRUD_ENDS])
def test_a_name_ending_in_a_sign_git_strips_is_refused(repo, capsys, end):  # AI1
    listed(repo, f"{NAME}{end} <{EMAIL}>")
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (4, [], [NOT_AS_GIT.format(1)])


@pytest.mark.parametrize("end", EMAIL_ENDS, ids=[f"U+{ord(c):04X}" for c in EMAIL_ENDS])
def test_an_e_mail_ending_in_a_sign_git_strips_is_refused(repo, capsys, end):  # AI2
    listed(repo, f"{NAME} <{EMAIL}{end}>")
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (4, [], [NOT_AS_GIT.format(1)])


def test_two_spaces_before_the_bracket_are_refused(repo, capsys):  # AI3
    listed(repo, IDENTITY, f"{NAME}  <{EMAIL}>")
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (4, [], [NOT_AS_GIT.format(2)])


def git_records(folder, name, email):
    """Whether `git var GIT_AUTHOR_IDENT` records this name and e-mail as they are."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email, GIT_AUTHOR_DATE="@0 +0000", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_NOSYSTEM="1")
    done = subprocess.run(["git", "-C", str(folder), "var", "GIT_AUTHOR_IDENT"], env=env, capture_output=True)
    return done.returncode == 0 and done.stdout.decode("utf-8", "surrogateescape") == f"{name} <{email}> 0 +0000\n"


def placed(c):
    """Each place of one character in an identity line: (where, name, e-mail)."""
    user, domain = EMAIL.split(AT)
    return [("name start", c + NAME, EMAIL), ("name end", NAME + c, EMAIL), ("name middle", "Kit" + c + "Test", EMAIL),
            ("e-mail start", NAME, c + EMAIL), ("e-mail end", NAME, EMAIL + c), ("e-mail middle", NAME, user + c + AT + domain)]


def test_the_kit_agrees_with_git_on_every_ascii_character(tmp_path):  # AI4: the table from Git, and the empty e-mail
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, capture_output=True)
    cases = [(f"{where}: U+{code:04X}", name, email) for code in range(1, 128) if code != 10
             for where, name, email in placed(chr(code)) if not (where == "name start" and code == ord("#"))]
    cases.append(("an empty e-mail", NAME, ""))
    disagree = []
    for label, name, email in cases:
        line = f"{name} <{email}>"
        kit = parsed(line)
        if (isinstance(kit, set) and line in kit) != git_records(tmp_path, name, email):
            disagree.append(label)
    dots = [] if VERSION >= (2, 42) else [f"{where}: U+002E" for where in ("name start", "name end", "e-mail start", "e-mail end")]  # which an older Git takes out, and the list keeps
    assert (len(cases), disagree) == (756, dots)


def test_a_name_ending_in_a_no_break_space_is_read_as_git_records_it(repo, capsys, monkeypatch):  # AI5
    name = NAME + " "
    listed(repo, IDENTITY, f"{name} <{EMAIL}>")
    as_person(monkeypatch, name)
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (0, ["kit: clean: 1 file"], [])


SPACES = {"no-break space": " ", "ideographic space": "　", "next line": "\u0085"}


@pytest.mark.parametrize("space", SPACES)
def test_a_name_starting_with_a_unicode_space_passes_the_commit_mode(repo, capsys, monkeypatch, space):  # AI5b [commit]
    name = SPACES[space] + NAME
    listed(repo, f"{name} <{EMAIL}>")  # its form alone: the name with the space taken off is on no list
    as_person(monkeypatch, name)
    stage("a.txt", "one\n")
    assert run(capsys, "commit") == (0, ["kit: clean: 1 file"], [])


@pytest.mark.parametrize("space", SPACES)
def test_a_name_starting_with_a_unicode_space_passes_as_a_trailer(repo, capsys, space):  # AI5b [trailer]
    other = f"{SPACES[space]}{NAME} <{EMAIL}>"
    listed(repo, IDENTITY, other)
    Path("msg.txt").write_bytes(f"A change\n\nCo-authored-by: {other}\n".encode())
    assert run(capsys, "hook", "commit-msg", "--", "msg.txt") == (0, ["kit: clean: the message"], [])


@pytest.mark.parametrize("space", SPACES)
def test_a_name_starting_with_a_unicode_space_passes_the_push_mode(tmp_path, capsys, monkeypatch, space):  # AI5b [push]
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    folder = tmp_path / "r"
    other = f"{SPACES[space]}{NAME} <{EMAIL}>"
    made(folder, identities=(IDENTITY, other))
    env = {f"GIT_{role}_{part}": value for role in ("AUTHOR", "COMMITTER")
           for part, value in (("NAME", SPACES[space] + NAME), ("EMAIL", EMAIL))}
    pushed = committed(folder, {"a.txt": "one\n"}, env=env)
    monkeypatch.chdir(folder)
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(f"refs/heads/main {pushed} refs/heads/main {'0' * 40}\n".encode())))
    code = main(["--no-private-terms", "hook", "pre-push", "--", "origin", "../remote.git"])
    out = capsys.readouterr().out.splitlines()
    assert (code, out) == (0, ["kit: clean: 2 commits, 2 files, 0 tags, 1 name"])


def test_a_name_ending_in_jr_is_read(repo):  # AI6
    line = f"{NAME} Jr. <{EMAIL}>"
    assert parsed(line) == {line}


def test_this_repository_s_kind_of_list_is_read(repo):  # AI7: the owner's shape and Claude's four pairs
    noreply = "users.noreply." + "github" + ".com"
    rng = random.Random("AF2:AI7")
    owner = f"Ann Example <{rng.randrange(10**7, 10**8)}+someone{AT}{noreply}>"
    claude = [f"Claude {model} <noreply{AT}anthropic.com>" for model in ("Opus 5.5", "Sonnet 5.5", "Fable 5.2", "Haiku 5.5")]
    assert parsed(owner, *claude) == {owner, *claude}


def test_a_refused_line_prints_its_number_alone(repo, capsys):  # AI8
    address = planted.email(random.Random("AF2:AI8"))
    listed(repo, IDENTITY, f"Out Side  <{address}>")
    stage("a.txt", "one\n")
    code, out, err = run(capsys, "commit")
    printed = "\n".join(out + err)
    assert (code, out, err, address in printed, "Out Side" in printed) == (4, [], [NOT_AS_GIT.format(2)], False, False)
