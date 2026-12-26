"""What the kit prints and says (the expectation of P13b, B, C, E and G; decisions 9, 141, 170 and 174): an exception's fields and a path's
neighbours hidden with the value; a sign that the terminal lacks; one file however it is written; the sha256 that a file in review asks of its
exception, after the summary, with its commit; how much a long reading holds, before it; a folder and a path that is not there, each by its name;
and what `kit --help` says the kit stops.

Each case runs the kit in process, from a folder or a repository of its own; every planted value is built at run time.
"""
import hashlib
import io
import json
import os
import random
import subprocess
import sys
import unicodedata

import pytest

import privacy_kit
import test_p11_proofs
from canary import raises
from caught import caught
from evaluation import planted
from privacy_kit import cli, gitindex
from repos import IDENTITY, committed, git, made, takes, write
from test_p11_proofs import NO_TERMS, OFF_FLAG, WAY, push, run
from tools import readme
from venvs import SRC

here = test_p11_proofs.here  # its fixture: an empty folder, the current one
AT = "@"
IMAGE = b"\0\1\2"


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
    first = made(here, exceptions((f"notes {cpf('B1')}.txt", f"ana{AT}fazenda-b1.com.br", digest, f"the client is {cpf('B1r')}, by ana{AT}fazenda-b1.com.br")))
    code, out, err = run(capsys, NO_TERMS, "repository")
    assert (code, out, err) == (1, [f"{first[:12]} .privacy-kit/exceptions.json:1: cpf, email", "kit: exceptions: 1", f"kit: exception: notes [cpf].txt: [email]: {digest}: the client is [cpf], by [email]",
                                   "kit: identities: 1", f"kit: identity: {IDENTITY}", "kit: blocked: 1 finding"], [])


def test_a_field_whose_search_fails_is_never_printed(here, capsys):  # B1b
    digest = sha("a value")
    first = made(here, exceptions(("KITRAISE.txt", "KITRAISE", digest, "KITRAISE, a reason")))
    code, out, _ = run(capsys, NO_TERMS, "repository", detectors=(raises,))
    assert (code, out[0], [line for line in out if line.startswith("kit: exception:")]) == (
        3, f"{first[:12]} .privacy-kit/exceptions.json: review: its search failed; {WAY}", [f"kit: exception: [not searched]: [not searched]: {digest}: [not searched]"])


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


def in_process(capsys, *args):
    """The kit's exit, a usage error's too, and its two outputs' lines."""
    code = caught((SystemExit,), lambda: cli.main(list(args)))
    out = capsys.readouterr()
    return int(code.rpartition(" ")[2]) if isinstance(code, str) else code, out.out.splitlines(), out.err.splitlines()


# C. One file, however it is written; and a typed path that is no file


@pytest.mark.parametrize("typed, written", [("./b.md", "b.md"), ("b.md", "./b.md"), (".//b.md", "b.md"), ("./b.md", "./b.md")],
                         ids=["typed with ./", "written with ./", "typed with a doubled slash", "both with ./"])
def test_a_file_is_one_however_it_is_written(here, capsys, typed, written):  # C1, C1b
    write_plain(here, {"b.md": f"by {cpf('C1')} here\n", **exceptions((written, "cpf", sha(cpf("C1")), "a test"))})
    assert run(capsys, NO_TERMS, "scan", typed) == (0, ["kit: clean: 1 file"], [])


def write_plain(folder, files):
    for name, data in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data if isinstance(data, bytes) else data.encode())


@pytest.mark.parametrize("typed, written", [("./logo.png", "logo.png"), ("logo.png", "./logo.png")], ids=["typed with ./", "written with ./"])
def test_a_whole_file_s_exception_is_of_one_file_however_it_is_written(here, capsys, typed, written):  # C1d
    write_plain(here, {"logo.png": IMAGE, **exceptions((written, "review", sha(IMAGE), "a test"))})
    assert run(capsys, NO_TERMS, "scan", typed) == (0, ["kit: clean: 1 file"], [])


@pytest.mark.parametrize("there", [False, True], ids=["no file there", "a clean file there"])
def test_a_typed_path_is_searched_as_it_was_typed(here, capsys, there):  # C1e: a URL typed where a path goes, whose `//` its rule reads
    word = planted.secret(random.Random("P13b:C1e"))
    path, shown = f"https://user:{word}{AT}10.0.0.5/backup.sql", f"https://user:[url_credentials]{AT}10.0.0.5/backup.sql"
    if there:
        write_plain(here, {path: "one\n"})
    code, out, _ = run(capsys, NO_TERMS, "scan", path)
    assert (code, out[0], word in "".join(out)) == (1, f"{shown}: in the path: url_credentials", False)


def test_a_finding_is_shown_under_the_path_as_it_was_typed(here, capsys):  # C1e
    write_plain(here, {"b.md": f"by {cpf('C1e')} here\n"})
    assert run(capsys, NO_TERMS, "scan", "./b.md") == (1, ["./b.md:1: cpf", "kit: blocked: 1 finding"], [])


def test_a_step_back_after_a_link_is_never_folded(here, capsys, tmp_path):  # C1c: link/../b.md is the neighbour of where the link leads
    write_plain(tmp_path, {"away/inner/x": "one\n", "away/b.md": f"by {cpf('C1c')} here\n"})
    write_plain(here, {"b.md": "one\n", **exceptions(("b.md", "cpf", sha(cpf("C1c")), "a test"))})
    (here / "link").symlink_to(tmp_path / "away/inner")
    assert run(capsys, NO_TERMS, "scan", "link/../b.md") == (1, ["link/../b.md:1: cpf", "kit: blocked: 1 finding"], [])


def test_a_folder_and_a_path_that_is_not_there_are_said(here, capsys):  # C10
    write_plain(here, {"docs/a.txt": "one\n"})
    (here / "gone").symlink_to(here / "nothing")
    assert run(capsys, NO_TERMS, "scan", "docs", "none.txt", "gone") == (3, [
        "docs: review: a folder; name the files inside it", "none.txt: review: not there; name a file that is there", "gone: review: unreadable; make it readable, or leave it out",
        "kit: review: 3 files"], [])


# C. The sha256 that a file in review asks of its exception


KIT = "import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit.cli import main; sys.exit(main(sys.argv[2:]))"


def in_one_pipe(*args):
    """The kit as a process, its two outputs in one pipe, as a terminal shows them."""
    done = subprocess.run([sys.executable, "-c", KIT, str(SRC), NO_TERMS, *args],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return done.returncode, done.stdout.splitlines(), []


def test_the_sha256_of_a_file_in_review_is_said_after_the_summary(here):  # C2
    write_plain(here, {"logo.png": IMAGE, "a.txt": "one\n"})
    code, out, _ = in_one_pipe("scan", "logo.png", "a.txt")
    assert (code, out[-3:]) == (3, [f"logo.png: review: binary; {WAY}", "kit: review: 1 file", takes("logo.png", IMAGE)])


def test_each_version_s_sha256_is_said_with_its_commit(here, capsys, monkeypatch):  # C2b (N-03), and an exception for each lets it pass
    first = made(here)
    old, new = committed(here, {"logo.png": IMAGE}), committed(here, {"logo.png": IMAGE + b"\3"})
    said = [takes(f"{old[:12]} logo.png", IMAGE), takes(f"{new[:12]} logo.png", IMAGE + b"\3")]
    pushed, whole = push(capsys, monkeypatch, new, first), run(capsys, NO_TERMS, "repository")
    causes = [f"{oid[:12]} logo.png: review: binary; {WAY}" for oid in (old, new)]
    assert [[line for line in out if " logo.png: " in line] for _, out, _ in (pushed, whole)] == [causes, causes]
    digests = [line.rsplit(" ", 1)[1] for line in said]
    write(here, exceptions(*[("logo.png", "review", digest, "a test") for digest in digests]))
    assert (pushed[0], pushed[2], whole[0], whole[2], push(capsys, monkeypatch, new, first)[0]) == (3, said, 3, said, 0)


@pytest.mark.parametrize("mode", ["scan", "commit", "push"])
def test_past_the_bytes_read_for_it_the_way_to_take_the_sha256_is_said(here, capsys, monkeypatch, mode):  # C2c
    first, big = made(here), b"\1" * ((1 << 20) + 1)
    monkeypatch.setattr(cli, "BYTES", len(big), raising=False)  # the first is read, and the second is past it
    write(here, {"a.bin": big, "b.bin": big + b"\2"})
    oid = git(here, "rev-parse", ":b.bin").decode().strip()
    where = ""
    if mode == "push":
        tip = committed(here, {})
        where, answer = f"{tip[:12]} ", push(capsys, monkeypatch, tip, first)
    else:
        answer = run(capsys, NO_TERMS, *({"scan": ["scan", "a.bin", "b.bin"], "commit": ["commit"]}[mode]))
    way = "shasum -a 256, of the file itself" if mode == "scan" else f"git cat-file blob {oid} | shasum -a 256"
    assert answer[1][:2] == [f"{where}{name}: review: over 1 MiB; {WAY}" for name in ("a.bin", "b.bin")]
    assert (answer[0], answer[2]) == (3, [takes(f"{where}a.bin", big), f"kit: {where}b.bin: its whole-file exception's sha256: {way}"])
    if mode != "scan":  # the way it says gives the digits that the exception takes
        assert subprocess.run(way, shell=True, capture_output=True, text=True).stdout.split()[0] == sha(big + b"\2")


def unheard(how, *args):
    """The kit as a process whose output nobody hears: closed, as by `>&-`, or a pipe whose reader has left, as in `| :`. Its exit, and the kit's own
    lines on its error."""
    ours, its = os.pipe()
    os.close(ours)
    shell = ["/bin/sh", "-c", 'exec "$@" >&-', "sh"] if how == "closed" else []
    done = subprocess.run([*shell, sys.executable, "-c", KIT, str(SRC), NO_TERMS, *args], stdout=its, stderr=subprocess.PIPE, text=True)
    os.close(its)
    return done.returncode, [], [line for line in done.stderr.splitlines() if line.startswith("kit: ")]


@pytest.mark.parametrize("name, code", [("clean.txt", 0), ("blocked.txt", 1), ("logo.png", 3)], ids=["clean", "blocked", "in review"])
def test_a_closed_output_changes_no_exit(here, name, code):  # C2d: there, the kit has no standard output at all
    write_plain(here, {"clean.txt": "one\n", "blocked.txt": f"by {cpf('C2d')} here\n", "logo.png": IMAGE})
    assert unheard("closed", "scan", name) == (code, [], [OFF_FLAG] + ([takes(name, IMAGE)] if code == 3 else []))


def test_a_reader_that_left_changes_nothing_of_a_clean_run(here):  # C2e: by Python's own exit for an output that it could not end
    write_plain(here, {"clean.txt": "one\n"})
    assert unheard("its reader left", "scan", "clean.txt") == (120, [], [OFF_FLAG])


# C. A long reading, said before it


@pytest.mark.parametrize("mode", ["push", "repository"])
def test_a_long_reading_says_how_much_before_it(here, capsys, monkeypatch, mode):  # C11: the limit set low, so that the case reads little
    monkeypatch.setattr(cli, "LONG", 2, raising=False)
    first = made(here)
    short, tip = committed(here, {"a.txt": "1\n", "b.txt": "2\n"}), committed(here, {"c.txt": "3\n"})
    small, before, real = push(capsys, monkeypatch, short, first), [], gitindex.sizes

    def asked(*given):  # what is out before the first content is asked for
        out = capsys.readouterr().err
        before.append(out.splitlines()[-1:])
        print(out, end="", file=sys.stderr)
        return real(*given)
    monkeypatch.setattr(gitindex, "sizes", asked)
    answer = push(capsys, monkeypatch, tip, first) if mode == "push" else run(capsys, NO_TERMS, "repository")
    line = f"kit: reading {'2 commits and 3' if mode == 'push' else '3 commits and 4'} files before anything else is said"
    assert (small[2], before, answer[0], answer[2]) == ([], [[line]], 0, [line])


# E. What the kit says of itself


def helped(capsys):
    with pytest.raises(SystemExit) as ended:
        cli.main(["--help"])
    return ended.value.code, [" ".join(part.split()) for part in capsys.readouterr().out.split("\n\n")], []


def test_the_help_and_the_package_say_the_listed_shapes(capsys):  # E1 (decision 141): the README's own source
    said, sentence = helped(capsys), f"{readme.GATE} {readme.WHAT}."
    assert (sentence in " ".join(said[1]), " ".join(privacy_kit.__doc__.split())) == (True, sentence)


# G. An exception's key given twice


@pytest.mark.parametrize("mode", ["scan", "commit", "repository"])
def test_an_exception_s_key_given_twice_is_refused(here, capsys, mode):  # G1
    value = cpf("G1")
    text = f'[{{"path": "a.txt", "path": "b.txt", "type": "cpf", "sha256": "{sha(value)}", "reason": "a test"}}]'
    made(here, {".privacy-kit/exceptions.json": text, "b.txt": f"by {value} here\n"})
    assert run(capsys, NO_TERMS, *(["scan", "b.txt"] if mode == "scan" else [mode])) == (4, [], ["kit: .privacy-kit/exceptions.json: exception 1: a key given twice"])


# F. What nobody uses is out


def test_the_push_hook_takes_no_list_to_write(here, capsys, monkeypatch):  # F1 (decision 179)
    tip = made(here)
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(f"refs/heads/main {tip} refs/heads/main {'0' * 40}\n".encode())))
    code, _, err = in_process(capsys, NO_TERMS, "hook", "pre-push", "--read-list", os.devnull, "--", "origin", "../remote.git")
    assert (code, "unrecognized arguments: --read-list" in err[-1]) == (2, True)
