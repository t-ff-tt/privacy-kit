"""What v1.0.0 already does right and no test of its own held (the expectation of P11, A; decision 160). Every case is born green, with no red:
each is proved by its mutants, the defects that the suite of before let by, or caught at a case of something else.

Each case runs the kit in process, from a folder or a repository of its own (tests/repos.py), but the two that need the installed hooks, whose
kit runs from a venv of the test's; each checks the exit code and every line of the output, but MP17, its exits and its three files. Every planted
value is built at run time from a seeded generator and none is printed; no line here spells a value that the rules look for.
"""
import hashlib
import io
import json
import os
import random
import shutil
import string
import subprocess
import sys
from pathlib import Path

import pytest

from canary import STALL, Unborn, raises, trap
from evaluation import planted
from privacy_kit import cli
from privacy_kit.cli import main
from repos import EMAIL, ENVIRONMENT, FILE, IDENTITY, NAME, committed, git, made, takes, write
from venvs import make_venv

AT, DASHES, LISTED = "@", "-" * 5, "~/.config/privacy-kit/private-terms.txt"
NO_TERMS, OFF_FLAG = "--no-private-terms", "kit: private terms: off: --no-private-terms"
OFF = f"kit: private terms: off: no list at {LISTED}"
REQUIRED = {".privacy-kit/config.toml": 'private_terms = "required"\n'}
MISSING = f"{LISTED}: review: the private terms list is missing, and this repository requires it; write it, one term a line"
BINARY = "message: review: binary; write the message as text"
WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
GIT_FAILED = "kit: a Git command failed: git {}; check the repository and Git, then run again"
MALFORMED = "kit: .privacy-kit/exceptions.json: not JSON"
LISTS = ["kit: exceptions: 0", "kit: identities: 1", f"kit: identity: {IDENTITY}"]  # the whole-repository mode's, printed before its summary
OTHER = "Other One <other" + AT + "example.org>"
WHO = f"{NAME} <{EMAIL}> 1700000000 +0000"


@pytest.fixture
def here(tmp_path, monkeypatch):
    """An empty folder of the test's own, the current one, under a Git with the tests' identity and no system configuration."""
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    git(tmp_path, "init", "-q", "--bare", "remote.git")  # what a new ref asks: a remote that has nothing (P13a)
    folder = tmp_path / "r"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def run(capsys, *args, detectors=None):
    """The kit's exit code, its standard output's lines and its standard error's, the flag's off line apart."""
    code = main(list(args), detectors=detectors)
    out = capsys.readouterr()
    return code, out.out.splitlines(), [line for line in out.err.splitlines() if line != OFF_FLAG]


def push(capsys, monkeypatch, local, remote=None, ref="refs/heads/main", flags=(NO_TERMS,), detectors=None):
    """The push mode on the one line Git gives the hook for this ref: a new one, unless the remote's object is given."""
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(f"{ref} {local} {ref} {remote or '0' * len(local)}\n".encode())))
    return run(capsys, *flags, "hook", "pre-push", "--", "origin", "../remote.git", detectors=detectors)


def drawn(name, alphabet=string.ascii_letters + string.digits, size=12):
    rng = random.Random(f"P11:{name}")
    return "".join(rng.choice(alphabet) for _ in range(size))


def token(name):
    return planted.token(random.Random(f"P11:{name}"), "ghp_").reveal()


def failing_git(tmp_path, monkeypatch, where):
    """A `git` first on the PATH that fails where this test of the shell's holds, and is Git's own anywhere else."""
    script = tmp_path / "failing" / "git"
    script.parent.mkdir()
    script.write_text(f'#!/bin/sh\nif {where}; then exit 128; fi\nexec "{shutil.which("git")}" "$@"\n')
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{script.parent}{os.pathsep}{os.environ['PATH']}")


def hooked(here, tmp_path, *modes):
    """The kit run from a venv outside the repository, as its hooks run it, in each of these modes: their exits."""
    python = make_venv(tmp_path / "venv")
    return [subprocess.run([str(python), "-I", "-m", "privacy_kit", mode], cwd=here, capture_output=True).returncode for mode in modes]


# The private terms list


def test_a_push_names_a_required_list_that_is_missing(here, capsys, monkeypatch):  # MP1
    assert push(capsys, monkeypatch, made(here, REQUIRED), flags=()) == (3, [MISSING, "kit: review: 1 place"], [])


def test_the_whole_repository_names_a_required_list_that_is_missing(here, capsys):  # MP2
    made(here, REQUIRED)
    assert run(capsys, "repository") == (3, [MISSING, *LISTS, "kit: review: 1 place"], [])


def test_a_list_that_is_a_link_to_nothing_is_unreadable_never_off(here, capsys, monkeypatch, own_home):  # MP3
    listing = own_home / ".config" / "privacy-kit" / "private-terms.txt"
    listing.parent.mkdir(parents=True)
    listing.symlink_to(own_home / "nowhere")
    assert push(capsys, monkeypatch, made(here), flags=()) == (
        3, [f"{LISTED}: review: the private terms list is unreadable; make it readable", "kit: review: 1 place"], [])


# What a search that fails, or a content that is no text, does to a push and to the history


def test_a_name_whose_search_fails_is_said_and_never_shown(here, capsys, monkeypatch):  # MP4
    assert push(capsys, monkeypatch, made(here), ref="refs/heads/topic-KITRAISE", detectors=(raises,)) == (
        3, ["ref [a name not searched]: review: its search failed; rename it", "kit: review: 1 place"], [])


@pytest.mark.parametrize("built, why", [(lambda: ("KITRAISE\n", (raises,)), "failed"), (lambda: (trap(), (*cli.RULES, STALL)), "passed 2 s")], ids=["failed", "time"])
def test_a_message_whose_search_ends_badly_refuses_the_push(here, capsys, monkeypatch, built, why):  # MP5: what it reads built at the call, so that this file imports
    made(here)
    text, detectors = built()
    brought = committed(here, {"a.txt": "one\n"}, message=text)
    assert push(capsys, monkeypatch, brought, detectors=detectors) == (
        3, [f"{brought[:12]} message: review: its search {why}", "kit: review: 1 place"], [])


def test_an_old_message_with_a_nul_goes_to_review(here, capsys):  # MP6
    made(here)
    tree = git(here, "rev-parse", "HEAD^{tree}").decode().strip()
    body = f"tree {tree}\nauthor {WHO}\ncommitter {WHO}\n\na mess".encode() + b"\0age\n"
    oid = git(here, "hash-object", "-t", "commit", "-w", "--stdin", "--literally", data=body).decode().strip()
    git(here, "update-ref", "refs/heads/main", oid)
    assert run(capsys, NO_TERMS, "repository") == (3, [f"{oid[:12]} {BINARY}", *LISTS, "kit: review: 1 place"], [])


def test_a_tag_s_message_in_utf_16_goes_to_review_under_its_name(here, capsys, monkeypatch):  # MP7
    body = f"object {made(here)}\ntype commit\ntag v9\ntagger {WHO}\n\n".encode() + "a message\n".encode("utf-16")
    oid = git(here, "hash-object", "-t", "tag", "-w", "--stdin", "--literally", data=body).decode().strip()
    assert push(capsys, monkeypatch, oid, ref="refs/tags/v9") == (3, [f"tag v9: {BINARY}", "kit: review: 1 place"], [])


def test_a_file_where_a_link_was_is_read(here, capsys):  # MP8
    made(here)
    (here / "a.txt").symlink_to("nowhere")
    git(here, "add", "a.txt")
    git(here, "commit", "-q", "-m", "a link")
    (here / "a.txt").unlink()
    second = committed(here, {"a.txt": f"key {token('MP8')}\n"})
    assert run(capsys, NO_TERMS, "repository") == (1, [f"{second[:12]} a.txt:1: token", *LISTS, "kit: blocked: 1 finding"], [])


DATA = b"\0" + random.Random("P11:image").randbytes(64)


def image(here, **changed):
    """A repository whose first commit holds a binary file and one exception for its bytes, of the type `review` and at its path unless
    changed: the commit's id, and the lists as the whole-repository mode prints them."""
    data = DATA
    entry = {"path": "image.bin", "type": "review", "sha256": hashlib.sha256(data).hexdigest(), "reason": "a test", **changed}
    first = made(here, {"image.bin": data, ".privacy-kit/exceptions.json": json.dumps([entry])})
    return first, ["kit: exceptions: 1", f"kit: exception: {entry['path']}: {entry['type']}: {entry['sha256']}: a test", *LISTS[1:]]


def test_a_whole_file_exception_lifts_a_binary_of_the_history(here, capsys):  # MP9
    _, lists = image(here)
    assert run(capsys, NO_TERMS, "repository") == (0, [*lists, "kit: clean: 1 commit, 3 files, 0 tags, 1 name"], [])


@pytest.mark.parametrize("changed", [{"path": "other.bin"}, {"type": "email"}], ids=["path", "type"])
def test_a_whole_file_exception_is_of_its_path_and_its_type(here, capsys, changed):  # MP10
    first, lists = image(here, **changed)
    assert run(capsys, NO_TERMS, "repository") == (3, [f"{first[:12]} image.bin: review: binary; {WAY}", *lists, "kit: review: 1 place"], [takes(f"{first[:12]} image.bin", DATA)])


def test_commit_all_shows_the_message_the_list_it_commits(here, tmp_path):  # MP11, through the installed hooks
    made(here)
    installed = hooked(here, tmp_path, "install")
    (here / FILE).write_text(f"{IDENTITY}\n{OTHER}\n")
    done = subprocess.run(["git", "commit", "-q", "-a", "-m", f"two\n\nCo-authored-by: {OTHER}"], capture_output=True, text=True)
    assert (installed, done.returncode, done.stderr.splitlines()) == ([0], 0, [OFF, "kit: clean: 1 file", OFF, "kit: clean: the message"])


def test_a_child_that_cannot_start_sends_to_review(here, capsys):  # MP12
    Path("a.txt").write_text("one\n")
    assert run(capsys, NO_TERMS, "scan", "a.txt", detectors=[Unborn()]) == (
        3, ["[a path whose search failed]: review: its path's search failed; rename it", "kit: review: 1 file"], [])


# The rules' forms: {v} a drawn value, {w} the end of a key's name, {u} what follows a URL's scheme, {at} an at sign, {o} a drawn domain's name

BLOCKS = {
    "url-digit-host": ("a.txt", "u postgres{u}app:{v}{at}10.0.0.7/x\n", "url_credentials"),  # MP13
    "url-ipv6-host": ("a.txt", "u postgres{u}app:{v}{at}[::1]/x\n", "url_credentials"),
    "url-scheme": ("a.txt", "u postgresql+psycopg2{u}app:{v}{at}db.internal/x\n", "url_credentials"),
    **{name: (name, "pass{w} = {v}\n", "password_assignment")  # MP14
       for name in ("a.ini", "a.yaml", "a.yml", "a.toml", "a.properties", "a.conf", "A.INI")},
    **{f"email-{name}": ("a.txt", f"by {text} here\n", "email") for name, text in {  # MP15
        "underscore": "ana_maria{at}{o}.com.br", "hyphen": "ana-maria{at}{o}.com.br", "plus": "ana+lista{at}{o}.com.br",
        "percent": "ana%maria{at}{o}.com.br", "digit": "ana7{at}{o}.com.br", "capital": "Ana{at}{o}.com.br",
        "domain-digit": "ana{at}{o}7.com.br", "domain-hyphen": "ana{at}minha-{o}.com.br", "domain-capital": "ana{at}E{o}.com.br",
        "long-top": "ana{at}{o}.technology", "local": "ana{at}{o}.local"}.items()},
    "json-glued": ("a.json", '{{"pass{w}":"{v}"}}\n', "password_assignment"),  # MP19
    "landline-six": ("a.txt", "n 55116{n}7 here\n", "phone"),  # MP29
}
PASSES = {
    "pgp-public": ("key.asc", "{d}BEGIN PGP PUBLIC KEY BLOCK{d}\n\n{v}\n{d}END PGP PUBLIC KEY BLOCK{d}\n"),  # MP25
    "ignored-env": (".gitignore", ".env"),  # MP26, with no line end
    "comparison": ("a.sh", "if [[ $x && {t}en=={v} ]]; then :; fi\n"),  # MP27, glued and with no quotes, the one form that tells
    "equal-digits": ("a.txt", "n 5511" + "9" * 9 + " here\n"),  # MP28
}


def scan(capsys, name, form):
    """A file of this name and form, its values drawn, read by the scan mode."""
    Path(name).write_text(form.format(v=drawn(form), w="word", t="tok", u="://", at=AT, d=DASHES, n=drawn(form, string.digits, 6),
                                      o=drawn(form, string.ascii_lowercase, 14)))
    return run(capsys, NO_TERMS, "scan", name)


@pytest.mark.parametrize("case", BLOCKS)
def test_these_forms_block(here, capsys, case):  # MP13, MP14, MP15, MP19 and MP29
    name, form, kind = BLOCKS[case]
    assert scan(capsys, name, form) == (1, [f"{name}:1: {kind}", "kit: blocked: 1 finding"], [])


@pytest.mark.parametrize("case", PASSES)
def test_these_forms_pass(here, capsys, case):  # MP25 to MP28
    assert scan(capsys, *PASSES[case]) == (0, ["kit: clean: 1 file"], [])


# The repository's own shapes, and the doors that fail closed


def test_install_makes_the_hooks_folder(here, tmp_path):  # MP17
    git(here, "init", "-q", "--template=")
    before = (here / ".git" / "hooks").exists()
    exits = hooked(here, tmp_path, "install", "status")
    assert (before, exits, sorted(p.name for p in (here / ".git").glob("hooks/*"))) == (False, [0, 0], ["commit-msg", "pre-commit", "pre-push"])


def test_a_repository_of_sha_256_objects_is_read(here, capsys, monkeypatch):  # MP18
    git(here, "-c", "init.defaultBranch=main", "init", "-q", "--object-format=sha256")
    first = made(here)
    new = push(capsys, monkeypatch, first)
    second = committed(here, {"t.txt": f"key {token('MP18')}\n"})
    assert (len(first), new, push(capsys, monkeypatch, second, first), push(capsys, monkeypatch, "0" * 64, first)) == (
        64, (0, ["kit: clean: 1 commit, 1 file, 0 tags, 1 name"], []), (1, [f"{second[:12]} t.txt:1: token", "kit: blocked: 1 finding"], []),
        (0, ["kit: clean: 0 commits, 0 files, 0 tags, 0 names"], []))  # the last, a branch deleted


def test_a_git_that_cannot_read_the_trailers_stops_the_run(here, tmp_path, capsys, monkeypatch):  # MP20
    made(here)
    trailed = f"a message\n\nSigned-off-by: {IDENTITY}\n"  # with neither key, Git is not asked at all (P12's SH1)
    tip = committed(here, {"a.txt": "one\n"}, message=trailed)
    Path("msg.txt").write_text(trailed)
    failing_git(tmp_path, monkeypatch, '[ "$1" = interpret-trailers ]')
    stopped = (4, [], [GIT_FAILED.format("interpret-trailers")])
    assert (run(capsys, NO_TERMS, "hook", "commit-msg", "--", "msg.txt"), push(capsys, monkeypatch, tip)) == (stopped, stopped)


def test_a_git_that_cannot_read_the_configuration_stops_the_run(here, tmp_path, capsys, monkeypatch):  # MP21
    tip = made(here, REQUIRED)
    failing_git(tmp_path, monkeypatch, 'case "$*" in *:.privacy-kit/config.toml) true ;; *) false ;; esac')
    stopped = (4, [], [GIT_FAILED.format("rev-parse")])
    assert (run(capsys, "commit"), push(capsys, monkeypatch, tip, flags=())) == (stopped, stopped)


def test_a_message_with_a_nul_goes_to_review(here, capsys):  # MP22
    made(here)
    Path("msg.txt").write_bytes(b"a mess\0age\n")
    assert run(capsys, NO_TERMS, "hook", "commit-msg", "--", "msg.txt") == (3, [BINARY, "kit: review: 1 file"], [])


def test_a_malformed_exceptions_list_stops_the_history_s_modes(here, capsys, monkeypatch):  # MP23
    tip = made(here, {".privacy-kit/exceptions.json": "[{\n"})
    assert (push(capsys, monkeypatch, tip), run(capsys, NO_TERMS, "repository")) == ((4, [], [MALFORMED]), (4, [], [MALFORMED]))


def test_a_token_in_the_identities_list_blocks(here, capsys):  # MP24
    made(here)
    write(here, {FILE: f"{IDENTITY}\n{token('MP24')} <other{AT}example.org>\n"})
    assert run(capsys, NO_TERMS, "commit") == (1, [f"{FILE}:2: token", "kit: blocked: 1 finding"], [])
