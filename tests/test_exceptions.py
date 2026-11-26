"""The exceptions list (PLAN.md, 2.7; decisions 13 and 43; the expectation of P2).

`kit scan` reads `.privacy-kit/exceptions.json` from the current folder; the commit mode reads
it from the index. Each case checks the whole output and the exit code.
"""
import hashlib
import json
import subprocess

import pytest

from canary import CANARY, STALL, plant, seeded, trap
from privacy_kit import engine
from privacy_kit.cli import main
from repos import ENVIRONMENT, listed

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".privacy-kit").mkdir()
    return tmp_path


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def excepting(folder, *items):
    (folder / ".privacy-kit" / "exceptions.json").write_text(json.dumps(list(items)))


def exception(path, kind, digest, reason="a test's own value, not a person's"):
    return {"path": path, "type": kind, "sha256": digest, "reason": reason}


def run(capsys, paths, detectors=(CANARY,)):
    code = main(["scan", *paths], detectors=list(detectors))
    return code, capsys.readouterr().out.splitlines()


def test_an_exception_lifts_its_excerpt(here, capsys):  # X1
    value = plant(seeded())
    (here / "a.txt").write_text(f"id {value.reveal()}\n")
    excepting(here, exception("a.txt", "canary", sha(value.reveal())))
    assert run(capsys, ["a.txt"]) == (0, ["kit: clean: 1 file"])


def test_an_exception_for_another_path(here, capsys):  # X2
    value = plant(seeded())
    (here / "a.txt").write_text(f"id {value.reveal()}\n")
    excepting(here, exception("b.txt", "canary", sha(value.reveal())))
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def test_an_exception_for_another_type(here, capsys):  # X3
    value = plant(seeded())
    (here / "a.txt").write_text(f"id {value.reveal()}\n")
    excepting(here, exception("a.txt", "marker", sha(value.reveal())))
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def test_an_exception_for_another_excerpt(here, capsys):  # X4
    rng = seeded()
    kept, gone = plant(rng), plant(rng)
    (here / "a.txt").write_text(f"{gone.reveal()} {kept.reveal()}\n")
    excepting(here, exception("a.txt", "canary", sha(gone.reveal())))
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def test_an_exception_lifts_a_hit_in_the_path(here, capsys):  # X5
    value = plant(seeded())
    (here / f"data-{value.reveal()}.csv").write_text("clean\n")
    excepting(here, exception(f"data-{value.reveal()}.csv", "canary", sha(value.reveal())))
    assert run(capsys, [f"data-{value.reveal()}.csv"]) == (0, ["kit: clean: 1 file"])


def test_a_whole_file_exception_lifts_review(here, capsys):  # X6
    data = b"\0\1\2 a binary file\n"
    (here / "bin.dat").write_bytes(data)
    excepting(here, exception("bin.dat", "review", sha(data)))
    assert run(capsys, ["bin.dat"]) == (0, ["kit: clean: 1 file"])


def test_a_whole_file_exception_for_other_bytes(here, capsys):  # X7
    data = b"\0\1\2 a binary file\n"
    (here / "bin.dat").write_bytes(data + b"changed\n")
    excepting(here, exception("bin.dat", "review", sha(data)))
    assert run(capsys, ["bin.dat"]) == (3, [f"bin.dat: review: binary; {WAY}", "kit: review: 1 file"])


def test_a_whole_file_exception_lifts_no_finding(here, capsys):  # X8
    data = f"id {plant(seeded()).reveal()}\n"
    (here / "a.txt").write_text(data)
    excepting(here, exception("a.txt", "review", sha(data)))
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def test_unreadable_cannot_be_excepted(here, capsys):  # X9
    excepting(here, exception("missing.txt", "review", sha(b"")))
    assert run(capsys, ["missing.txt"]) == (3, ["missing.txt: review: unreadable; make it readable, or leave it out",
                                                "kit: review: 1 file"])


def test_a_whole_file_exception_lifts_a_stalled_search(here, capsys, monkeypatch):  # X10
    monkeypatch.setattr(engine, "TIMEOUT", 0.3)
    (here / "trap.txt").write_text(trap())
    excepting(here, exception("trap.txt", "review", sha(trap())))
    assert run(capsys, ["trap.txt"], (CANARY, STALL)) == (0, ["kit: clean: 1 file"])


MALFORMED = {
    "not JSON": ("[{", "not JSON"),
    "not a list": ('{"path": "a.txt"}', "not a list"),
    "not an object": ('["a.txt"]', "exception 1 is not an object"),
    "a key missing": (json.dumps([{"path": "a.txt", "type": "canary", "sha256": "0" * 64}]), "exception 1: its keys"),
    "a key unknown": (json.dumps([{"path": "a.txt", "type": "canary", "sha256": "0" * 64, "reason": "r", "line": "1"}]),
                      "exception 1: its keys"),
    "an empty reason": (json.dumps([{"path": "a.txt", "type": "canary", "sha256": "0" * 64, "reason": ""}]),
                        "exception 1: each value"),
    "a short sha256": (json.dumps([{"path": "a.txt", "type": "canary", "sha256": "0" * 63, "reason": "r"}]),
                       "exception 1: its sha256"),
    "too deep": ("[" * 100000, "not JSON"),  # the reviewer's R-06
}


@pytest.mark.parametrize("text, reason", MALFORMED.values(), ids=MALFORMED.keys())
def test_a_malformed_list_is_a_configuration_error(here, capsys, text, reason):  # X11
    (here / ".privacy-kit" / "exceptions.json").write_text(text)
    (here / "a.txt").write_text(f"{plant(seeded()).reveal()}\n")
    try:
        code = main(["scan", "a.txt"], detectors=[CANARY])
    except Exception as error:  # a crash is an outcome too, told apart at the assertion
        code = type(error).__name__
    out = capsys.readouterr()
    assert (code, out.out, reason in out.err) == (4, "", True)


def test_an_empty_list_excepts_nothing(here, capsys):  # X12
    excepting(here)
    (here / "a.txt").write_text(f"{plant(seeded()).reveal()}\n")
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def git(folder, *args):
    subprocess.run(["git", "-C", str(folder), "-c", "init.defaultBranch=main", *args], capture_output=True, check=True)


def identified(folder, monkeypatch):
    """The tests' identity and its list in the index, which the commit mode reads from P6 (decision 67)."""
    for key, value in ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    listed(folder)


def test_the_list_itself_is_searched(here, capsys, monkeypatch):  # X13
    git(here, "init", "-q")
    identified(here, monkeypatch)
    other = plant(seeded(5))
    text = "[\n" + json.dumps(exception("b.txt", "canary", "0" * 64, f"see {other.reveal()}")) + "\n]\n"
    (here / ".privacy-kit" / "exceptions.json").write_text(text)
    (here / "a.txt").write_text("clean\n")
    git(here, "add", ".")
    code = main(["commit"], detectors=[CANARY])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [".privacy-kit/exceptions.json:2: canary",
                                                               "kit: blocked: 1 finding"])


def test_the_commit_mode_reads_the_list_from_the_index(here, capsys, monkeypatch):  # X14
    git(here, "init", "-q")
    identified(here, monkeypatch)
    value = plant(seeded())
    (here / "a.txt").write_text(f"id {value.reveal()}\n")
    git(here, "add", "a.txt")
    excepting(here, exception("a.txt", "canary", sha(value.reveal())))
    first = (main(["commit"], detectors=[CANARY]), capsys.readouterr().out.splitlines())
    git(here, "add", ".privacy-kit/exceptions.json")
    second = (main(["commit"], detectors=[CANARY]), capsys.readouterr().out.splitlines())
    assert (first, second) == ((1, ["a.txt:1: canary", "kit: blocked: 1 finding"]), (0, ["kit: clean: 2 files"]))
