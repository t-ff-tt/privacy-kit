"""What the kit prints of an exception and of a path (the expectation of P13b, B and G; decisions 9 and 174): an exception's fields and a path's
neighbours hidden with the value; a sign that the terminal lacks, escaped; and an exception whose key is given twice, refused.

Each case runs the kit in process, from a folder or a repository of its own; every planted value is built at run time.
"""
import hashlib
import io
import json
import random
import sys
import unicodedata

import pytest

import test_p11_proofs
from canary import raises
from evaluation import planted
from privacy_kit import cli
from repos import IDENTITY, git, made, write
from test_p11_proofs import NO_TERMS, run

here = test_p11_proofs.here  # its fixture: an empty folder, the current one
AT = "@"


def cpf(name):
    d = planted.cpf(random.Random(f"P13b:{name}"))
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def token(name):
    return planted.token(random.Random(f"P13b:{name}"), "ghp_").reveal()


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def exceptions(*entries):
    return {".privacy-kit/exceptions.json": json.dumps([{"path": path, "type": kind, "sha256": digest, "reason": reason} for path, kind, digest, reason in entries])}


# B. What is printed of an exception and of a path


def test_an_exception_s_fields_hide_what_a_finding_hides(here, capsys):  # B1: the list's own content stops the run, and what is printed of it hides the same
    digest = sha("a value")
    made(here, exceptions((f"notes {cpf('B1')}.txt", f"ana{AT}fazenda-b1.com.br", digest, f"the client is {cpf('B1r')}, by ana{AT}fazenda-b1.com.br")))
    code, out, err = run(capsys, NO_TERMS, "repository")
    assert (code, out[1:], err) == (1, ["kit: exceptions: 1", f"kit: exception: notes [cpf].txt: [email]: {digest}: the client is [cpf], by [email]", "kit: identities: 1",
                                        f"kit: identity: {IDENTITY}", "kit: blocked: 1 finding"], [])


def test_a_field_whose_search_fails_is_never_printed(here, capsys):  # B1b
    digest = sha("a value")
    made(here, exceptions(("KITRAISE.txt", "KITRAISE", digest, "KITRAISE, a reason")))
    out = run(capsys, NO_TERMS, "repository", detectors=(raises,))[1]
    assert [line for line in out if line.startswith("kit: exception:")] == [f"kit: exception: [not searched]: [not searched]: {digest}: [not searched]"]


PATHS = {"an address after an accented letter": ("cv/jo\u00e3o{at}fazenda-b2.com.br.txt", "cv/[email]"), "the same, decomposed": ("cv/joa\u0303o{at}fazenda-b2.com.br.txt", "cv/[email]"),
         "a term that ends in an accent, decomposed": ("docs/Vale do Capibaribe\u0301.md", "docs/[private_term].md"),
         "a home folder's name, decomposed": ("bkp (/{home}/joa\u0303o.silva/x).txt", "bkp ([home_path]/x).txt")}


@pytest.mark.parametrize("form", PATHS)
def test_a_bracket_leaves_no_letter_of_the_value_beside_it(here, capsys, tmp_path, form):  # B2, B2b, B2c
    made(here)
    path, shown = PATHS[form]
    path = path.format(at=AT, home="Users")
    oid = git(here, "hash-object", "-w", "--stdin", data=b"one\n").decode().strip()
    git(here, "update-index", "-z", "--index-info", data=f"100644 {oid} 0\t{path}\0".encode())  # by the index, since a Mac composes a name on its disk
    (tmp_path / "terms.txt").write_text(unicodedata.normalize("NFC", "Vale do Capibaribe\u0301\n"))
    code, out, _ = run(capsys, "--terms", str(tmp_path / "terms.txt"), "commit")
    assert (code, [line.split(": ")[0] for line in out[:-1]]) == (1, [shown])


def test_an_exception_s_excerpt_does_not_change_with_the_bracket(here, capsys):  # B4: taken on v1.0.0, over what its rule takes
    path = f"cv/jo\u00e3o{AT}fazenda-b2.com.br.txt"
    made(here, exceptions((path, "email", sha(f"o{AT}fazenda-b2.com.br.txt"), "a test")))
    write(here, {path: "one\n"})
    assert run(capsys, NO_TERMS, "commit") == (0, ["kit: clean: 1 file"], [])


def on_screen(monkeypatch, encoding, *args):
    """The kit on a terminal of this encoding: its exit, its output's lines and its error's."""
    out, err = (io.TextIOWrapper(io.BytesIO(), encoding=encoding, write_through=True, errors=errors) for errors in ("strict", "backslashreplace"))
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", err)
    code = cli.main([NO_TERMS, *args])
    return code, *(screen.buffer.getvalue().decode(encoding).splitlines() for screen in (out, err))


def test_a_sign_that_the_terminal_lacks_comes_out_escaped(here, monkeypatch):  # B3: the encoding set by the case, since each system and each Python picks its own
    name = "caf\u00e9 \u20ac.txt"
    (here / name).write_text(f"key {token('B3')}\n")
    assert on_screen(monkeypatch, "latin-1", "scan", name)[:2] == (1, ["caf\u00e9 \\u20ac.txt:1: token", "kit: blocked: 1 finding"])


# G. An exception's key given twice


@pytest.mark.parametrize("mode", ["scan", "commit", "repository"])
def test_an_exception_s_key_given_twice_is_refused(here, capsys, mode):  # G1
    value = cpf("G1")
    text = f'[{{"path": "a.txt", "path": "b.txt", "type": "cpf", "sha256": "{sha(value)}", "reason": "a test"}}]'
    made(here, {".privacy-kit/exceptions.json": text, "b.txt": f"by {value} here\n"})
    assert run(capsys, NO_TERMS, *(["scan", "b.txt"] if mode == "scan" else [mode])) == (4, [], ["kit: .privacy-kit/exceptions.json: exception 1: a key given twice"])
