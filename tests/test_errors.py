"""An error that escapes a mode (R-05; decision 69, the root of a family's third time; the expectation of P6, its note "The
fixes", F6): every file the kit reads, in every mode that reads it, through each malformed shape, ends with exit 3 or 4 and
the kit's own lines, never a traceback (TB1); any error that escapes a mode ends with exit 4 and one fixed line, the mode and
the error's type, never its message (TB2); and R-05's own cases end with the line that names their file (TB3).

TB1 and TB3 run the kit as a process, as a hook runs it; the terms are fake, every value is built at run time, and no test
reads the owner's list (tests/conftest.py).
"""
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

from privacy_kit import cli
from repos import ENVIRONMENT, listed

SRC = str(Path(__file__).resolve().parent.parent / "src")
NOT_UTF8 = b"\xff\xfe\xfa not text\n"
DEEP_JSON = "[" * 100_000
DEEP_TOML = "private_terms = " + "[" * 100_000 + "\n"
FIXED = "kit: {}: stopped by an unexpected error ({}); nothing passed: run it again, and keep the files as they are if it stays"


def kit(folder, *args):
    done = subprocess.run([sys.executable, "-m", "privacy_kit", *args], cwd=folder, capture_output=True,
                          env={**os.environ, **ENVIRONMENT, "PYTHONPATH": SRC, "GIT_CEILING_DIRECTORIES": str(Path(folder).parent)})
    return done.returncode, done.stdout.decode("utf-8", "replace").splitlines(), done.stderr.decode("utf-8", "replace").splitlines()


def put(folder, name, data):
    path = Path(folder, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    if data is None:
        path.mkdir()  # a folder at the file's path
    else:
        path.write_bytes(data if isinstance(data, bytes) else data.encode())


def repository(folder):
    for args in (["-c", "init.defaultBranch=main", "init", "-q"],):
        subprocess.run(["git", "-C", str(folder), *args], capture_output=True, check=True)
    listed(Path(folder))


def stage(folder, name, data):
    put(folder, name, data)
    subprocess.run(["git", "-C", str(folder), "add", "--", name], capture_output=True, check=True,
                   env={**os.environ, **ENVIRONMENT})


EXCEPTIONS, CONFIGURATION, IDENTITIES = ".privacy-kit/exceptions.json", ".privacy-kit/config.toml", ".privacy-kit/identities"
SHAPES = [  # (the mode, the file, its shape), for every file each mode reads
    ("scan", EXCEPTIONS, None), ("scan", EXCEPTIONS, NOT_UTF8), ("scan", EXCEPTIONS, DEEP_JSON),
    ("scan", CONFIGURATION, None), ("scan", CONFIGURATION, NOT_UTF8), ("scan", CONFIGURATION, DEEP_TOML),
    ("scan", "terms", None), ("scan", "terms", NOT_UTF8),
    ("commit", EXCEPTIONS, NOT_UTF8), ("commit", EXCEPTIONS, DEEP_JSON), ("commit", CONFIGURATION, NOT_UTF8),
    ("commit", CONFIGURATION, DEEP_TOML), ("commit", IDENTITIES, NOT_UTF8), ("commit", "terms", None),
    ("message", "message", None), ("message", CONFIGURATION, DEEP_TOML), ("message", IDENTITIES, NOT_UTF8),
    ("message", "terms", NOT_UTF8),
]


def shape_id(shape):
    mode, name, data = shape
    form = "folder" if data is None else "not-utf8" if data == NOT_UTF8 else "deep"
    return f"{mode}-{name.rsplit('/', 1)[-1]}-{form}"


@pytest.mark.parametrize("mode, name, data", SHAPES, ids=[shape_id(s) for s in SHAPES])
def test_a_malformed_file_never_ends_in_a_traceback(tmp_path, mode, name, data):  # TB1, the class
    folder = tmp_path / "work"
    folder.mkdir()
    terms = ["--no-private-terms"]
    if mode != "scan":
        repository(folder)
    if name == "terms":
        put(folder, "list.txt", data)
        terms = ["--terms", "list.txt"]
    elif name == "message":
        put(folder, "msg.txt", data)
    elif mode == "scan":
        put(folder, name, data)
    else:
        stage(folder, name, data)
    if mode == "scan":
        put(folder, "a.txt", "one\n")
        args = [*terms, "scan", "a.txt"]
    elif mode == "commit":
        stage(folder, "a.txt", "one\n")
        args = [*terms, "commit"]
    else:
        if name != "message":
            put(folder, "msg.txt", "A subject\n")
        args = [*terms, "hook", "commit-msg", "--", "msg.txt"]
    code, out, err = kit(folder, *args)
    escaped = [line for line in out + err if line.startswith(("Traceback", "  File "))]
    assert (code in (3, 4), escaped, bool(out + err)) == (True, [], True)


def test_an_unexpected_error_ends_with_one_fixed_line(tmp_path, monkeypatch, capsys):  # TB2, the root
    monkeypatch.chdir(tmp_path)
    term = "".join(random.Random("P6:TB2").choice("bcdfghjklmnpqrstvwxz") for _ in range(7))

    def broken(path):
        raise ValueError(f"a message holding {term}")
    monkeypatch.setattr(cli, "on_disk", broken)
    Path("a.txt").write_text("one\n")
    try:
        code = cli.main(["--no-private-terms", "scan", "a.txt"])
    except Exception as error:
        code = type(error).__name__
    out = capsys.readouterr()
    assert (code, out.err.splitlines(), term in out.out + out.err) == (4, [FIXED.format("scan", "ValueError")], False)


@pytest.mark.parametrize("name, data, line", [
    (CONFIGURATION, None, "kit: .privacy-kit/config.toml: unreadable"),
    (EXCEPTIONS, None, "kit: .privacy-kit/exceptions.json: unreadable"),
    (CONFIGURATION, DEEP_TOML, "kit: .privacy-kit/config.toml: not TOML")], ids=["config-folder", "exceptions-folder", "config-deep"])
def test_the_scan_modes_unreadable_lists_are_named(tmp_path, name, data, line):  # TB3 (R-05)
    put(tmp_path, name, data)
    put(tmp_path, "a.txt", "one\n")
    code, out, err = kit(tmp_path, "--no-private-terms", "scan", "a.txt")
    assert (code, out, [e for e in err if "private terms: off" not in e]) == (4, [], [line])
