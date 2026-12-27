"""What the kit could not read never comes out as clean (the expectation of P13b, A and D; decisions 170, 173 and 174): a file whose text it does
not see, a PDF or a Git LFS pointer, in the four modes; and a list or a configuration of its own that the system, or the index, does not give, step
by step of its path.

Each case runs the kit in process, in a folder or a repository of its own, and checks the exit code and the lines. Every value and every term is
built at run time. A folder with no permission is read by root all the same, so each such case has a twin where the test itself raises the refusal,
and none is skipped. No case reads the owner's list: each sets the home folder, or the account's, to one of its own.
"""
import base64
import builtins
import errno
import hashlib
import io
import json
import os
import pwd
import random
from types import SimpleNamespace

import pytest

from evaluation import planted
import test_p11_proofs
from privacy_kit import gitindex
from repos import committed, git, made, write
from test_p11_proofs import NO_TERMS, OFF, WAY, push, run
from tools import corpus

here = test_p11_proofs.here  # its fixture: an empty folder, the current one
MODES = ("scan", "commit", "push", "repository")
A_PDF = "a PDF, whose own text may be compressed, so that a search does not see it"
A_POINTER = "a Git LFS pointer, and not the file it stands for, which the kit did not read"
UNREADABLE = "~/.config/privacy-kit/private-terms.txt: review: the private terms list is unreadable; make it readable"
REQUIRED = {".privacy-kit/config.toml": 'private_terms = "required"\n'}
CONFLICT = "kit: {}: in conflict in the index, so there is no version of it to read; resolve it and stage it, then run again"
TERM = "Cora\u00e7\u00e3o do Vale"  # invented


def cpf(name):
    d = planted.cpf(random.Random(f"P13b:{name}"))
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


def pdf(name, start=b"", closed=True):
    """A PDF with no NUL byte whose one text holds a CPF, encoded as a writer of PDFs may leave it, or in clear."""
    text = f"BT (CPF {cpf(name)}) Tj ET".encode()
    filtered = (b" /Filter /ASCII85Decode", base64.a85encode(text) + b"~>") if closed else (b"", text)
    return start + b"%PDF-1.4\n1 0 obj\n<< /Length 9" + filtered[0] + b" >>\nstream\n" + filtered[1] + b"\nendstream\nendobj\n%%EOF\n"


def pointer(address="https://git-lfs.github.com/spec/v1", ext="", after=""):
    digest = hashlib.sha256(b"P13b:pointer").hexdigest()
    return f"version {address}\n{ext}oid sha256:{digest}\nsize 12345\n{after}".encode()


def excepting(name, data):
    return [{"path": name, "type": "review", "sha256": hashlib.sha256(data).hexdigest(), "reason": "read by a person"}]


def four(here, capsys, monkeypatch, name, data, exceptions=None):
    """The four modes over one new file: each one's exit, and its lines on that file, the commit's id taken off."""
    first = made(here, {".privacy-kit/exceptions.json": json.dumps(exceptions)} if exceptions else None)
    write(here, {name: data})
    answers = [run(capsys, NO_TERMS, "scan", name), run(capsys, NO_TERMS, "commit")]
    tip = committed(here, {name: data})
    answers += [push(capsys, monkeypatch, tip, first), run(capsys, NO_TERMS, "repository")]
    return {mode: (code, [line.removeprefix(f"{tip[:12]} ") for line in out if name in line and "kit: exception" not in line]) for mode, (code, out, _) in zip(MODES, answers)}


def the_four(code, *lines):
    return dict.fromkeys(MODES, (code, list(lines)))


# A. A PDF and a Git LFS pointer


@pytest.mark.parametrize("start", [b"", b"\xef\xbb\xbf", b"\r\n\n \t"], ids=["first", "after a byte order mark", "after blank lines"])
def test_a_pdf_whose_text_is_encoded_goes_to_review(here, capsys, monkeypatch, start):  # A1
    assert four(here, capsys, monkeypatch, "report.dat", pdf("A1", start)) == the_four(3, f"report.dat: review: {A_PDF}; {WAY}")


def test_a_pdf_with_a_cpf_in_clear_is_blocked_and_in_review(here, capsys, monkeypatch):  # A2
    assert four(here, capsys, monkeypatch, "report.dat", pdf("A2", closed=False)) == the_four(1, "report.dat:5: cpf", f"report.dat: review: {A_PDF}; {WAY}")


def test_a_pdf_s_exception_never_lifts_what_was_found(here, capsys, monkeypatch):  # A3
    data = pdf("A3", closed=False)
    assert four(here, capsys, monkeypatch, "report.dat", data, excepting("report.dat", data)) == the_four(1, "report.dat:5: cpf")


def test_a_pdf_with_a_nul_is_binary(here, capsys, monkeypatch):  # A4
    assert four(here, capsys, monkeypatch, "report.pdf", pdf("A4", closed=False) + b"\0") == the_four(3, f"report.pdf: review: binary; {WAY}")


EXT = f"ext-0-foo sha256:{'0a' * 32}\n"
POINTERS = {"the address of today": pointer(), "the one before it": pointer("https://hawser.github.com/spec/v1"), "the first one": pointer("http://git-media.io/v/2"),
            "with an extension's line": pointer(ext=EXT), "with CRLF line ends": pointer().replace(b"\n", b"\r\n"),
            # what Git LFS's own reader takes too (its lfs/pointer.go), whatever its specification asks (A5b)
            "with blank lines before and after it": b"\n\r\n" + pointer(after="\u00a0\n\n"), "with blank lines inside it": pointer().replace(b"\n", b"\n\r\n\n"), "its extension's line first": EXT.encode() + pointer(),
            "its extension's line before the size": pointer().replace(b"size", EXT.encode() + b"size"), "another sign in its extension's name": pointer(ext=EXT.replace("foo", "a/b")), "a sign before its size": pointer().replace(b"size ", b"size +")}


@pytest.mark.parametrize("form", POINTERS)
def test_a_git_lfs_pointer_goes_to_review(here, capsys, monkeypatch, form):  # A5, A5b
    assert four(here, capsys, monkeypatch, "model.bin", POINTERS[form]) == the_four(3, f"model.bin: review: {A_POINTER}; {WAY}")


def texts():
    """Files that only speak of one: each with the line that it blocks by, or none."""
    more = "".join(f"ext-{n}-{'abcdefgh'[n]}{'x' * 60} sha256:{'0b' * 32}\n" for n in range(8))
    return {"the first line quoted in the middle": (b"see:\n" + pointer(), None), "the first line and no more": (b"version https://git-lfs.github.com/spec/v1\nand so on\n", None),
            "past 1,023 bytes": (pointer(ext=more), None), "one line more, with a token": (pointer(after=f"key {planted.token(random.Random('P13b:A6'), 'ghp_').reveal()}\n"), "a.txt:4: token"),
            "a PDF's mark past the start": (b"a PDF starts by %PDF-1.4\n", None)}


@pytest.mark.parametrize("form", ["the first line quoted in the middle", "the first line and no more", "past 1,023 bytes", "one line more, with a token", "a PDF's mark past the start"])
def test_a_text_that_speaks_of_one_is_a_text(here, capsys, monkeypatch, form):  # A6
    data, line = texts()[form]
    assert (len(data) > 1023 or "1,023" not in form, four(here, capsys, monkeypatch, "a.txt", data)) == (True, the_four(1, line) if line else the_four(0))


def test_a_message_that_starts_as_a_pdf_is_a_message(here, capsys):  # A6
    made(here)
    (here / "msg.txt").write_text("%PDF-1.4 is what a PDF starts by\n")
    assert run(capsys, NO_TERMS, "hook", "commit-msg", "--", "msg.txt") == (0, ["kit: clean: the message"], [])


@pytest.mark.parametrize("built", [lambda: pdf("A7"), pointer], ids=["a PDF", "a pointer"])
def test_a_whole_file_exception_lifts_the_review_of_its_own_bytes_alone(here, capsys, monkeypatch, tmp_path, built):  # A7
    data = built()
    changed = data.replace(b"5\n", b"6\n", 1) if data.startswith(b"version") else data.replace(b"1.4", b"1.5", 1)
    lifted = four(here, capsys, monkeypatch, "f.dat", data, excepting("f.dat", data))
    other = tmp_path / "other"
    other.mkdir()
    monkeypatch.chdir(other)
    again = four(other, capsys, monkeypatch, "f.dat", changed, excepting("f.dat", data))
    assert (lifted, again) == (the_four(0), the_four(3, f"f.dat: review: {A_POINTER if data.startswith(b'version') else A_PDF}; {WAY}"))


def counted(folder):
    """Why each file of a corpus goes to review, in their order, or None for one that is read."""
    return 0, [why for _, _, why in corpus.files_of(folder / "manifest.json", folder)], []


def test_the_corpus_counts_as_the_kit_does(tmp_path):  # A8: what the measure of the public corpus takes for read
    folder = tmp_path / "o__r/top"
    folder.mkdir(parents=True)
    for name, data in {"a.pdf": b"%PDF-1.4\nno NUL here\n", "b.txt": b"one\n", "c.bin": b"\0"}.items():
        (folder / name).write_bytes(data)
    (tmp_path / "manifest.json").write_text(json.dumps([{"repository": "o/r"}]))
    assert counted(tmp_path) == (0, ["pdf", None, "binary"], [])  # each in review by its own cause (P14)


# D. What could not be read is never "not there": the terms list, step by step of its path

STEPS = {"the folder above the home": "above", "the home": "above/home", ".config": "above/home/.config", "its folder": "above/home/.config/privacy-kit",
         "the list": "above/home/.config/privacy-kit/private-terms.txt"}


def listed(tmp_path, monkeypatch, data=None):
    """A home folder of the case's own, whose list holds the term, and a file that holds it too."""
    listing = tmp_path / STEPS["the list"]
    listing.parent.mkdir(parents=True)
    listing.write_bytes(f"{TERM}\n".encode() if data is None else data)
    monkeypatch.setenv("HOME", str(tmp_path / STEPS["the home"]))
    (tmp_path / "r/a.txt").write_text(f"see {TERM} here\n", encoding="utf-8")
    return listing


def test_the_list_s_own_control(here, tmp_path, monkeypatch, capsys):  # D0: with nothing in its way, the term blocks
    listed(tmp_path, monkeypatch)
    assert run(capsys, "scan", "a.txt") == (1, ["a.txt:1: private_term", "kit: blocked: 1 finding"], [])


@pytest.mark.parametrize("step", STEPS)
def test_a_step_that_may_not_be_read_is_never_missing(here, tmp_path, monkeypatch, capsys, step):  # D2, D3
    listed(tmp_path, monkeypatch)
    target = tmp_path / STEPS[step]
    mode = target.stat().st_mode
    target.chmod(0)
    try:
        reads_all = os.geteuid() == 0
        assert run(capsys, "scan", "a.txt") == ((1, ["a.txt:1: private_term", "kit: blocked: 1 finding"], []) if reads_all else (3, [UNREADABLE, "kit: review: 1 file"], []))
    finally:
        target.chmod(mode)


@pytest.mark.parametrize("way", ["to nothing", "to itself"])
@pytest.mark.parametrize("step", STEPS)
def test_a_step_that_is_a_link_that_leads_nowhere_is_never_missing(here, tmp_path, monkeypatch, capsys, step, way):  # D6
    listed(tmp_path, monkeypatch)
    target = tmp_path / STEPS[step]
    target.rename(tmp_path / "away")
    target.symlink_to(target if way == "to itself" else tmp_path / "nothing")
    assert run(capsys, "scan", "a.txt") == (3, [UNREADABLE, "kit: review: 1 file"], [])


def refuse(monkeypatch, folder):
    """The system's refusal of whatever stands under a folder, whoever runs the test."""
    def refusing(real):
        def refused(path, *args, **more):
            if isinstance(path, (str, os.PathLike)) and str(path).startswith(str(folder)):
                raise PermissionError(errno.EACCES, "refused")
            return real(path, *args, **more)
        return refused
    for place, name in ((builtins, "open"), (io, "open"), (os, "stat"), (os, "lstat")):
        monkeypatch.setattr(place, name, refusing(getattr(place, name)))


@pytest.mark.parametrize("form", ["by default", "by --terms", "required"])
def test_a_refusal_is_said_as_one(here, tmp_path, monkeypatch, capsys, form):  # D2, D3: raised by the test, in the list's three forms
    listing = listed(tmp_path, monkeypatch)
    if form == "required":
        write_plain(here, REQUIRED)
    refuse(monkeypatch, listing.parent)
    shown = UNREADABLE.replace("~/.config/privacy-kit/private-terms.txt", str(listing)) if form == "by --terms" else UNREADABLE
    assert run(capsys, *(["--terms", str(listing)] if form == "by --terms" else []), "scan", "a.txt") == (3, [shown, "kit: review: 1 file"], [])


def write_plain(folder, files):
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)


@pytest.mark.parametrize("form", ["its folder", ".config", "the home", "a home that is no folder"])
def test_a_list_that_is_not_there_turns_the_check_off_and_says_so(here, tmp_path, monkeypatch, capsys, form):  # D5
    listed(tmp_path, monkeypatch)
    if form == "a home that is no folder":
        monkeypatch.setenv("HOME", os.devnull)
    else:
        (tmp_path / STEPS[form]).rename(tmp_path / "away")
    assert run(capsys, "scan", "a.txt") == (0, ["kit: clean: 1 file"], [OFF])


@pytest.mark.parametrize("step", [".config", "its folder"])
def test_a_file_where_a_folder_should_stand_is_never_missing(here, tmp_path, monkeypatch, capsys, step):  # D5b: as Git writes a link, with core.symlinks off
    listed(tmp_path, monkeypatch)
    (tmp_path / STEPS[step]).rename(tmp_path / "away")
    (tmp_path / STEPS[step]).write_text("../dotfiles/config")
    assert run(capsys, "scan", "a.txt") == (3, [UNREADABLE, "kit: review: 1 file"], [])


@pytest.mark.parametrize("home", ["", "home"], ids=["empty", "relative"])
def test_a_home_that_names_no_folder_is_the_account_s(here, tmp_path, monkeypatch, capsys, home):  # D10
    listed(tmp_path, monkeypatch)
    monkeypatch.setattr(pwd, "getpwuid", lambda uid: SimpleNamespace(pw_dir=str(tmp_path / STEPS["the home"])))
    monkeypatch.setenv("HOME", home)
    assert run(capsys, "scan", "a.txt") == (1, ["a.txt:1: private_term", "kit: blocked: 1 finding"], [])


def test_a_home_by_half_a_path_still_has_its_own_list(here, tmp_path, monkeypatch, capsys):  # D10c: where v1.0.0, and a shell's `~`, look
    listed(tmp_path, monkeypatch)
    monkeypatch.setattr(pwd, "getpwuid", lambda uid: SimpleNamespace(pw_dir=str(tmp_path)))  # the account's own home holds no list
    monkeypatch.setenv("HOME", os.path.relpath(tmp_path / STEPS["the home"], here))
    assert run(capsys, "scan", "a.txt") == (1, ["a.txt:1: private_term", "kit: blocked: 1 finding"], [])


def test_a_home_of_no_account_holds_no_list(here, tmp_path, monkeypatch, capsys):  # D10b: HOME empty, and a user that the system does not know, as in a container
    def unknown(uid):
        raise KeyError(uid)
    listed(tmp_path, monkeypatch)
    monkeypatch.setattr(pwd, "getpwuid", unknown)
    monkeypatch.setenv("HOME", "")
    assert run(capsys, "scan", "a.txt") == (0, ["kit: clean: 1 file"], [OFF])


def test_a_list_in_utf_16_with_no_mark_is_unreadable(here, tmp_path, monkeypatch, capsys):  # D11
    listed(tmp_path, monkeypatch, "Blue Heron\n".encode("utf-16-le"))
    (here / "a.txt").write_text("see Blue Heron here\n")
    assert run(capsys, "scan", "a.txt") == (3, [UNREADABLE, "kit: review: 1 file"], [])


def test_a_nul_in_a_comment_of_the_list_is_no_term(here, tmp_path, monkeypatch, capsys):  # D11b
    listed(tmp_path, monkeypatch, b"# one\0two\nBlue Heron\n")
    (here / "a.txt").write_text("see Blue Heron here\n")
    assert run(capsys, "scan", "a.txt") == (1, ["a.txt:1: private_term", "kit: blocked: 1 finding"], [])


# D. The kit's own files in the index, in a conflict; and on disk, in the scan mode


def conflicted(here, name, *texts):
    """A file with no version of its own in the index, as a merge leaves it: two sides, and no base."""
    lines = [f"0 {'0' * 40}\t{name}"] + [f"100644 {git(here, 'hash-object', '-w', '--stdin', data=text.encode()).decode().strip()} {stage}\t{name}" for stage, text in zip((2, 3), texts)]
    git(here, "update-index", "--index-info", data="".join(f"{line}\n" for line in lines).encode())


FILES = {".privacy-kit/config.toml": ('private_terms = "required"\n', ""), ".privacy-kit/exceptions.json": ("[]\n", "[ ]\n"),
         ".privacy-kit/identities": ("Kit Test <kit@example.com>\n", "Out Side <out@example.org>\n")}


@pytest.mark.parametrize("mode", ["commit", "message", "push", "repository"])
@pytest.mark.parametrize("name", FILES, ids=["the configuration", "the exceptions", "the identities"])
def test_a_file_of_the_kit_s_in_conflict_is_never_missing(here, capsys, monkeypatch, name, mode):  # D7
    tip = made(here, {name: FILES[name][0]} if "identities" not in name else None)
    conflicted(here, name, *FILES[name])
    (here / "msg.txt").write_text("a message\n")
    answer = push(capsys, monkeypatch, tip, flags=()) if mode == "push" else run(capsys, *{"commit": ["commit"], "message": ["hook", "commit-msg", "--", "msg.txt"], "repository": ["repository"]}[mode])
    reads = not (mode == "message" and "exceptions" in name)  # the message mode reads no exception
    assert answer == ((4, [], [CONFLICT.format(name)]) if reads else (0, ["kit: clean: the message"], [OFF]))


@pytest.mark.parametrize("name", list(FILES)[:2], ids=["the configuration", "the exceptions"])
def test_a_list_of_the_folder_s_that_is_a_link_to_nothing_stops_the_scan(here, capsys, name):  # D8
    (here / ".privacy-kit").mkdir()
    (here / name).symlink_to(here / "nothing")
    (here / "a.txt").write_text("one\n")
    assert run(capsys, "scan", "a.txt") == (4, [], [f"kit: {name}: unreadable"])


def test_the_folder_s_own_lists_are_unreadable_under_a_file_of_that_name(here, capsys):  # D8b
    (here / ".privacy-kit").write_text("../shared")
    (here / "a.txt").write_text("one\n")
    assert run(capsys, "scan", "a.txt") == (4, [], ["kit: .privacy-kit/exceptions.json: unreadable"])


@pytest.mark.parametrize("clone", ["whole", "partial"])
def test_a_file_in_conflict_is_never_left_out_of_a_commit_in_silence(here, capsys, tmp_path, monkeypatch, clone):  # D9: and nothing is asked of a partial clone's remote
    made(here)
    if clone == "partial":
        git(here, "config", "uploadpack.allowFilter", "true")
        git(tmp_path, "clone", "-q", "--filter=blob:none", f"file://{here}", "thin")
        monkeypatch.chdir(tmp_path / "thin")
    conflicted(tmp_path / "thin" if clone == "partial" else here, "c.txt", "ours\n", "theirs\n")
    asked, real = [], gitindex.run
    monkeypatch.setattr(gitindex, "run", lambda args, *given, **more: asked.append("pack-objects" in args) or real(args, *given, **more))
    assert (run(capsys, NO_TERMS, "commit"), any(asked)) == ((3, ["c.txt: review: in conflict; resolve it and stage it", "kit: review: 1 file"], []), False)
