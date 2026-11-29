"""AF2, G: the product's missing proofs (the triage's 2.2): the span of the password and of the URL's password, over which an
exception's sha256 is taken (PLAN.md, 2.7); the message mode with the required list missing; and the whole-repository mode's
set of pairs, by a history whose two branches bring the same file. Each of these passed on the code before AF2 (no red), and
each is proved by its mutant (decision 78).

Every value is built at run time from a seeded generator; no key is written followed by a sign and a literal.
"""
import hashlib
import json
import random
import string
import subprocess
from pathlib import Path

import pytest

from evaluation import planted
from evaluation.masked import MaskedValue
from privacy_kit.cli import main
from repos import ENVIRONMENT, committed, git, listed, made

ALNUM = string.ascii_letters + string.digits
KEY = "pass" + "word"
SCHEME = "postgres"


def value(seed, size=12):
    rng = random.Random(f"AF2:{seed}")
    return MaskedValue("value", "".join(rng.choice(ALNUM) for _ in range(size)))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def scan_with(capsys, name, text, kind, excerpt):
    """`kit scan` of one file with an exceptions list naming one excerpt of it, by its sha256."""
    Path(name).write_text(text)
    Path(".privacy-kit").mkdir(exist_ok=True)
    Path(".privacy-kit/exceptions.json").write_text(json.dumps(
        [{"path": name, "type": kind, "sha256": sha(excerpt), "reason": "a test's own value"}]))
    code = main(["--no-private-terms", "scan", name])
    return code, capsys.readouterr().out.splitlines()


def test_a_password_s_exception_is_taken_over_its_value_alone(tmp_path, capsys, monkeypatch):  # AS1
    monkeypatch.chdir(tmp_path)
    secret = value("AS1").reveal()
    text = f"{KEY} = {chr(34)}{secret}{chr(34)}\n"
    by_value = scan_with(capsys, "a.py", text, "password_assignment", secret)
    by_whole = scan_with(capsys, "a.py", text, "password_assignment", text.rstrip("\n"))
    assert (by_value, by_whole) == ((0, ["kit: clean: 1 file"]),
                                    (1, ["a.py:1: password_assignment", "kit: blocked: 1 finding"]))


def test_a_url_s_exception_is_taken_over_its_password_alone(tmp_path, capsys, monkeypatch):  # AS2
    monkeypatch.chdir(tmp_path)
    secret = value("AS2").reveal()
    credentials = f"{SCHEME}:" + f"//app:{secret}@"
    text = f"DATABASE = {chr(34)}{credentials}db.test:5432/main{chr(34)}\n"
    by_value = scan_with(capsys, "a.py", text, "url_credentials", secret)
    by_whole = scan_with(capsys, "a.py", text, "url_credentials", credentials)
    assert (by_value, by_whole) == ((0, ["kit: clean: 1 file"]), (1, ["a.py:1: url_credentials", "kit: blocked: 1 finding"]))


MISSING = ("~/.config/privacy-kit/private-terms.txt: review: the private terms list is missing, and this repository requires it; "
           "write it, one term a line")


def test_the_message_mode_requires_the_list_the_repository_requires(tmp_path, capsys, monkeypatch):  # AM1
    for key, held in ENVIRONMENT.items():
        monkeypatch.setenv(key, held)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q"], check=True, capture_output=True)
    listed(tmp_path)
    Path(".privacy-kit/config.toml").write_text('private_terms = "required"\n')
    git(tmp_path, "add", "--", ".privacy-kit/config.toml")
    Path("msg.txt").write_text("A change\n")
    code = main(["hook", "commit-msg", "--", "msg.txt"])
    out = capsys.readouterr()
    assert (code, out.out.splitlines(), out.err.splitlines()) == (3, [MISSING, "kit: review: 1 file"], [])


@pytest.fixture
def here(tmp_path, monkeypatch):
    for key, held in ENVIRONMENT.items():
        monkeypatch.setenv(key, held)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    folder = tmp_path / "r"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def test_two_branches_bringing_the_same_file_give_one_finding(here, capsys):  # AR1: the set of pairs (cli.py, `seen`)
    made(here, {"a.txt": "one\n"})
    token = planted.token(random.Random("AF2:AR1"), "ghp_").reveal()
    git(here, "checkout", "-q", "-b", "topic")
    committed(here, {"t.txt": f"key {token}\n"}, message="On the topic\n")  # two commits, not one object: their messages differ
    git(here, "checkout", "-q", "main")
    committed(here, {"t.txt": f"key {token}\n"}, message="On main\n")
    code = main(["--no-private-terms", "repository"])
    out = capsys.readouterr().out.splitlines()
    assert (code, len([line for line in out if line.endswith(" t.txt:1: token")]), out[-1]) == (1, 1, "kit: blocked: 1 finding")
