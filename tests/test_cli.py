"""The chain, end to end, with the test detector (PLAN.md, 2.4; the expectation of P0).

Each case checks the whole output, line by line: the place, the line and the types of
each finding, and their count; never only the exit code.
"""
import importlib
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from canary import CANARY, MARKER, detector, plant, seeded
from privacy_kit.cli import main
from privacy_kit.findings import Hit, redact_path

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def write(folder, name, data):
    (folder / name).write_bytes(data if isinstance(data, bytes) else data.encode())


def run(capsys, paths, detectors=(CANARY,)):
    code = main(["scan", *paths], detectors=list(detectors))
    out = capsys.readouterr()
    return code, out.out.splitlines(), out.err


def kit(*args, cwd):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    return subprocess.run([sys.executable, "-m", "privacy_kit", *args], cwd=cwd, env=env, capture_output=True, text=True)


def test_clean_file_exits_0(here, capsys):
    write(here, "a.txt", "nothing here\n")
    assert run(capsys, ["a.txt"])[:2] == (0, ["kit: clean: 1 file"])


def test_finding_shows_path_line_and_type_never_the_value(here, capsys):
    value = plant(seeded())
    write(here, "a.txt", f"one\ntwo\nkey {value.reveal()} end\n")
    code, out, err = run(capsys, ["a.txt"])
    assert (code, out) == (1, ["a.txt:3: canary", "kit: blocked: 1 finding"])
    assert value.reveal() not in "\n".join(out) + err


def test_two_hits_of_one_type_on_one_line_are_one_finding(here, capsys):
    rng = seeded()
    write(here, "a.txt", f"{plant(rng).reveal()} and {plant(rng).reveal()}\n")
    assert run(capsys, ["a.txt"])[:2] == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])


def test_two_types_on_one_line_are_one_finding_with_both(here, capsys):
    rng = seeded()
    write(here, "a.txt", f"x\n{plant(rng).reveal()} {plant(rng, 'marker', 'KITMARKER-').reveal()}\n")
    assert run(capsys, ["a.txt"], (CANARY, MARKER))[:2] == (1, ["a.txt:2: canary, marker", "kit: blocked: 1 finding"])


def test_one_hit_with_two_types_is_one_finding(here, capsys):
    write(here, "a.txt", plant(seeded()).reveal() + "\n")
    twin = detector("twin", "KITCANARY-")
    assert run(capsys, ["a.txt"], (CANARY, twin))[:2] == (1, ["a.txt:1: canary, twin", "kit: blocked: 1 finding"])


def test_lines_split_at_newline_only(here, capsys):
    write(here, "a.txt", f"a\r\nb\rc\x0cd e\n{plant(seeded()).reveal()}\n")
    assert run(capsys, ["a.txt"])[:2] == (1, ["a.txt:3: canary", "kit: blocked: 1 finding"])


def test_findings_on_two_lines_are_two_findings_in_order(here, capsys):
    rng = seeded()
    write(here, "a.txt", f"{plant(rng).reveal()}\n\n{plant(rng).reveal()}\n")
    assert run(capsys, ["a.txt"])[:2] == (1, ["a.txt:1: canary", "a.txt:3: canary", "kit: blocked: 2 findings"])


def test_value_in_path_is_a_finding_in_the_path(here, capsys):
    name = f"data-{plant(seeded()).reveal()}.csv"
    write(here, name, "clean\n")
    assert run(capsys, [name])[:2] == (1, ["data-[canary].csv: in the path: canary", "kit: blocked: 1 finding"])


def test_content_line_shows_the_redacted_path(here, capsys):
    rng = seeded()
    a, b = plant(rng), plant(rng)
    write(here, f"{a.reveal()}.txt", f"\n{b.reveal()}\n")
    code, out, err = run(capsys, [f"{a.reveal()}.txt"])
    assert (code, out) == (1, ["[canary].txt: in the path: canary", "[canary].txt:2: canary", "kit: blocked: 2 findings"])
    assert a.reveal() not in "\n".join(out) + err and b.reveal() not in "\n".join(out) + err


def test_overlapping_path_hits_are_one_redaction():
    hits = [Hit(2, 12, "canary"), Hit(4, 6, "marker"), Hit(11, 13, "twin")]
    assert redact_path("ab0123456789cd", hits) == "ab[canary, marker, twin]d"


def test_block_wins_over_review(here, capsys):
    write(here, "a.txt", plant(seeded()).reveal() + "\n")
    code, out, _ = run(capsys, ["a.txt", "missing.txt"])
    assert (code, out) == (1, ["a.txt:1: canary", "missing.txt: review: unreadable", "kit: blocked: 1 finding; 1 file in review"])


def test_unreadable_file_goes_to_review(here, capsys):
    assert run(capsys, ["missing.txt"])[:2] == (3, ["missing.txt: review: unreadable", "kit: review: 1 file"])


def test_invalid_utf8_goes_to_review_until_p2(here, capsys):
    write(here, "a.txt", b"\xff\xfe " + plant(seeded()).reveal().encode() + b"\n")
    assert run(capsys, ["a.txt"])[:2] == (3, ["a.txt: review: not valid UTF-8", "kit: review: 1 file"])


def test_review_line_shows_the_redacted_path(here, capsys):
    value = plant(seeded())
    code, out, err = run(capsys, [f"gone-{value.reveal()}.txt"])
    assert (code, out) == (1, ["gone-[canary].txt: in the path: canary", "gone-[canary].txt: review: unreadable",
                               "kit: blocked: 1 finding; 1 file in review"])
    assert value.reveal() not in "\n".join(out) + err


def test_no_rule_is_a_configuration_error(here):
    write(here, "a.txt", "anything\n")
    done = kit("scan", "a.txt", cwd=here)
    assert (done.returncode, done.stdout) == (4, "") and "no rule" in done.stderr


def test_usage_error_exits_2(here):
    done = kit(cwd=here)
    assert done.returncode == 2 and "usage: kit" in done.stderr


def test_version(here):
    done = kit("--version", cwd=here)
    assert (done.returncode, done.stdout) == (0, "kit 0.1.0.dev0\n")


def test_kit_command_points_at_main(capsys):
    target = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["scripts"]["kit"]
    module, name = target.split(":")
    with pytest.raises(SystemExit) as done:
        getattr(importlib.import_module(module), name)(["--version"])
    assert (target, done.value.code, capsys.readouterr().out) == ("privacy_kit.cli:main", 0, "kit 0.1.0.dev0\n")
