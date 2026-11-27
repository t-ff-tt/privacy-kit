"""The one reader of the kit's own text files (R-06; decision 69, the owner's precision; the expectation of P6, its note "The
fixes", F4): the terms list, the identities list, the configuration and the exceptions list are decoded by one function, which
drops a leading byte order mark and turns each CRLF into a line feed; no other place decodes a file's bytes; and the commit
message keeps its own reading, a content's (RD1 to RD4).

Each case runs the kit in process from a folder of its own; the terms are fake, drawn from consonants at run time, and every
other value is built at run time; no test reads the owner's list (tests/conftest.py).
"""
import ast
import hashlib
import json
import random
import subprocess
from pathlib import Path

import pytest

from evaluation import planted
from privacy_kit.cli import main
from repos import ENVIRONMENT, IDENTITY

BOM = b"\xef\xbb\xbf"
MISSING = ("~/.config/privacy-kit/private-terms.txt: review: the private terms list is missing, and this repository requires "
           "it; write it, one term a line")
SRC = Path(__file__).resolve().parent.parent / "src" / "privacy_kit"


def fake(name):
    g = random.Random(f"P6:{name}")
    return "".join(g.choice("bcdfghjklmnpqrstvwxz") for _ in range(7))


@pytest.fixture
def here(tmp_path, monkeypatch):
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)
    return tmp_path


def git(*args):
    return subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                          capture_output=True, check=True).stdout


def lines(text, form):
    """The text's bytes in a form: with a leading byte order mark, or with CRLF line ends."""
    data = text.encode()
    return BOM + data if form == "bom" else data.replace(b"\n", b"\r\n")


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out.splitlines()


def through_terms(capsys, form):
    first, second = fake("RD-terms-1"), fake("RD-terms-2")
    Path("list.txt").write_bytes(lines(f"{first}\n{second}\n", form))
    Path("a.txt").write_text(f"{first}\n")
    Path("b.txt").write_text(f"{second}\n")
    return run(capsys, "--terms", "list.txt", "scan", "a.txt", "b.txt"), (
        1, ["a.txt:1: private_term", "b.txt:1: private_term", "kit: blocked: 2 findings"])


def through_identities(capsys, form):
    git("-c", "init.defaultBranch=main", "init", "-q")
    Path(".privacy-kit").mkdir()
    Path(".privacy-kit/identities").write_bytes(lines(f"{IDENTITY}\n", form))
    git("add", "--", ".privacy-kit/identities")
    git("commit", "-q", "-m", "the identities list")
    Path("a.txt").write_text("one\n")
    git("add", "--", "a.txt")
    return run(capsys, "--no-private-terms", "commit"), (0, ["kit: clean: 1 file"])


def through_configuration(capsys, form):
    Path(".privacy-kit").mkdir()
    Path(".privacy-kit/config.toml").write_bytes(lines('private_terms = "required"\n', form))
    Path("a.txt").write_text("one\n")
    return run(capsys, "scan", "a.txt"), (3, [MISSING, "kit: review: 1 file"])


def through_exceptions(capsys, form):
    address = planted.email(random.Random("P6:RD-exceptions"))
    Path(".privacy-kit").mkdir()
    listed = [{"path": "a.txt", "type": "email", "sha256": hashlib.sha256(address.encode()).hexdigest(), "reason": "RD"}]
    Path(".privacy-kit/exceptions.json").write_bytes(lines(json.dumps(listed, indent=1) + "\n", form))
    Path("a.txt").write_text(f"{address}\n")
    return run(capsys, "--no-private-terms", "scan", "a.txt"), (0, ["kit: clean: 1 file"])


THROUGH = {"terms": through_terms, "identities": through_identities, "configuration": through_configuration,
           "exceptions": through_exceptions}


@pytest.mark.parametrize("which", list(THROUGH))
def test_a_byte_order_mark_never_turns_a_check_off(here, capsys, which):  # RD1 (R-06)
    got, wanted = THROUGH[which](capsys, "bom")
    assert got == wanted


@pytest.mark.parametrize("which", list(THROUGH))
def test_crlf_line_ends_are_read_as_line_feeds(here, capsys, which):  # RD2
    got, wanted = THROUGH[which](capsys, "crlf")
    assert got == wanted


# where the kit decodes bytes: the reader of its own text files, the contents' and the message's decoding, and Git's outputs
DECODED = {("lists", "text", "decode"), ("engine", "decode", "decode"), ("cli", "required_by", "tomllib.loads"),
           ("exceptions", "load", "json.loads"), ("gitindex", "identity", "decode"), ("gitindex", "indexed", "decode"),
           ("gitindex", "parsed_trailers", "decode"), ("gitindex", "staged", "decode"), ("install", "recorded", "decode"),
           # P7: Git's outputs and objects, and the lines Git gives the pre-push; no kit's own text file (the expectation of P7, A, D)
           ("gitindex", "kinds", "decode"), ("gitindex", "commits", "decode"), ("gitindex", "pairs", "decode"),
           ("gitindex", "headers", "decode"), ("gitindex", "refs", "decode"), ("gitindex", "remote_objects", "decode"),
           ("cli", "pushed", "decode")}


def decoding_sites():
    """Each place of the kit's source that decodes bytes or parses a file's text: (module, function, the call)."""
    found = set()
    for path in sorted(SRC.glob("*.py")):
        tree = ast.parse(path.read_text())
        for function in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            for node in ast.walk(function):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    called = node.func
                    if called.attr in ("decode", "read_text"):
                        found.add((path.stem, function.name, called.attr))
                    elif called.attr in ("loads", "load") and isinstance(called.value, ast.Name) and called.value.id in ("json", "tomllib"):
                        found.add((path.stem, function.name, f"{called.value.id}.{called.attr}"))
    return found


def test_no_file_is_decoded_outside_the_reader():  # RD3: the reader's guard, so that the next reader is born right
    assert decoding_sites() == DECODED


def test_the_message_keeps_its_own_reading(here, capsys):  # RD4: a byte order mark and CRLF in the message
    git("-c", "init.defaultBranch=main", "init", "-q")
    Path(".privacy-kit").mkdir()
    Path(".privacy-kit/identities").write_text(f"{IDENTITY}\n")
    git("add", "--", ".privacy-kit/identities")
    git("commit", "-q", "-m", "the identities list")
    value = planted.cpf(random.Random("P6:RD4"))
    shown = f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"
    Path("msg.txt").write_bytes(BOM + b"Revis\xe3o\r\n\r\nsee " + shown.encode() + b"\r\n\r\nCo-authored-by: " + IDENTITY.encode() + b"\r\n")
    # P7 (decision 78, (b)): a byte of Latin-1, which the lists' reader refuses and a content's reading takes, so that a mutant
    # reading the message as a list dies here
    assert run(capsys, "--no-private-terms", "hook", "commit-msg", "--", "msg.txt") == (1, ["message:3: cpf", "kit: blocked: 1 finding"])


def test_the_readers_own_contract():  # RD5: what the next reader of a kit's text file gets, whatever its own rule
    from privacy_kit import lists
    try:
        lists.text(b"\xff")
        refused = False
    except UnicodeDecodeError:
        refused = True
    assert (lists.text(BOM + b"a\r\nb\r\n"), lists.text(b"a\rb\n"), refused) == ("a\nb\n", "a\rb\n", True)
