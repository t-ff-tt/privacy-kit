"""The corpus's tool at P14 (the expectation of P14, C; decisions 170 and 172): what is in clear in a PDF and in a Git LFS pointer is searched, each in review by its own cause; and one run reads each file by two versions of the
kit, so that a new alarm and one that is gone are counted apart. Every value is built at run time; the corpus is the stand-in of tests/test_corpus.py, and the other kit is this one's copy with two rules changed."""
import shutil
from pathlib import Path

import pytest

from caught import caught
from test_corpus import filler, line_of, stand_in
from test_personal import rng, word
from tools import corpus

KEY, ROOT = "pass" + "word", Path(__file__).resolve().parent.parent


def assigned(name, size=12):
    return f'{KEY} = "{word(rng(name), size)}"\n'.encode()


def ran(tmp_path, capsys, files, *more, action="versions"):
    folder, manifest = stand_in(tmp_path, files)
    code = caught((SystemExit,), lambda: corpus.main([action, "--folder", str(folder), "--manifest", str(manifest), *map(str, more)]))
    return code, capsys.readouterr().out.splitlines()


PDF, POINTER = b"%PDF-1.7\n", b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"0" * 64 + b"\nsize 12\n"


@pytest.mark.parametrize("action, alarm", [("secrets", "password_assignment: 1 file, 1 finding; files by class: tests 0, docs and examples 0, the rest 1"), ("measure", "home_path: 1 file, 1 finding")], ids=["secrets", "measure"])
def test_what_a_pdf_has_in_clear_is_searched(tmp_path, capsys, action, alarm):  # R-08 of P13b's review
    files = filler(3) + [("a.pdf", PDF + assigned("pdf") + b"/home/" + word(rng("home"), 7).encode() + b"/x\n"), ("b.bin", POINTER)]
    code, out = ran(tmp_path, capsys, files, action=action)
    assert (code, line_of(out, f"{action}: "), alarm in out) == (
        0, f"{action}: files read: 3; in review: 2 (over 1 MiB 0, binary 0, unreadable 0, by its search 0, a PDF 1, a Git LFS pointer 1)", True)


@pytest.fixture
def other(tmp_path):
    """The `src/` of another kit: this one's, whose shortest password has 6 characters and whose secrets hold no `.env` file."""
    shutil.copytree(ROOT / "src", tmp_path / "other", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    path = tmp_path / "other/privacy_kit/rules.py"
    text = path.read_text()
    assert (text.count("\nMINIMUM = 8"), text.count(", EnvFile())")) == (1, 1)
    path.write_text(text.replace("\nMINIMUM = 8", "\nMINIMUM = 6").replace(", EnvFile())", ")"))
    return tmp_path / "other"


def test_two_versions_read_each_file_in_one_run(tmp_path, capsys, other):  # decision 172
    code, out = ran(tmp_path, capsys, filler(3) + [("tests/a.py", assigned("both")), ("src/b.py", assigned("short", 7)), ("docs/.env", b"A=b\n")], "--before", other)
    against = [line.removeprefix("against the other kit, ") for line in out if line.startswith("against the other kit, ") and not line.endswith("0 files, there 0; with an alarm more 0 (tests 0, docs and examples 0, the rest 0), with one less 0")]
    assert (code, str(line_of(out, "secrets: ")).split(";")[0], str(line_of(out, "the other kit: ")).split(";")[0], line_of(out, "password_assignment: "), against) == (
        0, "secrets: files read: 6", "the other kit: files read: 6", "password_assignment: 1 file, 1 finding; files by class: tests 1, docs and examples 0, the rest 0",
        ["env_file: 1 file, there 0; with an alarm more 1 (tests 0, docs and examples 1, the rest 0), with one less 0",
         "password_assignment: 1 file, there 2; with an alarm more 0 (tests 0, docs and examples 0, the rest 0), with one less 1"])


def test_a_version_that_is_not_the_one_given_is_refused(tmp_path, capsys):  # a folder with no kit: this one's would answer in its place
    assert ran(tmp_path, capsys, filler(3), "--before", tmp_path / "none") == (1, ["corpus: 1 repository; 3 files; all match", "a version did not answer for every file"])


def test_the_two_versions_print_no_value_nor_path(tmp_path, capsys, other):
    files = filler(3) + [("src/unusual_name.py", assigned("printed"))]
    code, out = ran(tmp_path, capsys, files, "--before", other)
    assert (code, [part for part in ("unusual_name", assigned("printed").decode().split('"')[1]) if part in "\n".join(out)]) == (0, [])


def test_the_files_with_an_e_mail_more_say_how_its_sign_is_written(tmp_path, capsys, other):  # decision 191: so that the e-mail's limit is judged with no hit opened
    path = other / "privacy_kit/personal.py"
    path.write_text(path.read_text().replace("Phone(), Email(), HomePath()", "Phone(), HomePath()"))
    address = lambda name, sign: f"{word(rng(name), 7)}{sign}{word(rng(name + '-domain'), 8)}.com.br\n".encode()
    files = filler(3) + [("a.txt", address("a", "%40") + address("b", "&#64;")), ("b.json", address("c", "\\u0040") + address("d", "@")), ("c.txt", address("e", "@"))]
    code, out = ran(tmp_path, capsys, files, "--before", other)
    assert (code, [line for line in out if line.startswith("of the ")]) == (
        0, ["of the 3 with an e-mail more, its at sign written with an escape (%40, \\u0040, &#64;): in each new one 1, in some of them 1, in none 1"])
