"""The chain, end to end, with the test detector (PLAN.md, 2.4; the expectation of P0).

Each case checks the whole output, line by line: the place, the line and the types of
each finding, and their count; never only the exit code.
"""
import importlib
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path

import pytest

from canary import CANARY, MARKER, SLASHED, detector, plant, seeded, slashed
from privacy_kit.cli import main
from privacy_kit.findings import Hit, content_findings, redact_path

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
    assert (code, out) == (1, ["a.txt:1: canary", "missing.txt: review: unreadable; make it readable, or leave it out", "kit: blocked: 1 finding; 1 file in review"])


def test_unreadable_file_goes_to_review(here, capsys):
    assert run(capsys, ["missing.txt"])[:2] == (3, ["missing.txt: review: unreadable; make it readable, or leave it out", "kit: review: 1 file"])


def test_review_line_shows_the_redacted_path(here, capsys):
    value = plant(seeded())
    code, out, err = run(capsys, [f"gone-{value.reveal()}.txt"])
    assert (code, out) == (1, ["gone-[canary].txt: in the path: canary", "gone-[canary].txt: review: unreadable; make it readable, or leave it out",
                               "kit: blocked: 1 finding; 1 file in review"])
    assert value.reveal() not in "\n".join(out) + err


def test_no_rule_is_a_configuration_error(here, capsys):  # in process from P4, since the kit has rules: the list emptied
    write(here, "a.txt", "anything\n")
    code = main(["scan", "a.txt"], detectors=[])
    assert (code, capsys.readouterr()) == (4, ("", "kit: no rule to check with: a run with no rule is never clean\n"))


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


# The shown path (the expectation of P2, S1 to S7): no printed path can fake a line of output.

def shown(here, capsys, name, detectors=(CANARY,)):
    (here / name).write_text(plant(seeded(7)).reveal() + "\n")
    return run(capsys, [name], detectors)[:2]


def test_a_newline_in_a_path_is_escaped(here, capsys):  # S1
    assert shown(here, capsys, "a\nb.txt") == (1, ["a\\x0ab.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_terminal_escape_in_a_path_is_escaped(here, capsys):  # S2
    assert shown(here, capsys, "\x1b[31m.txt") == (1, ["\\x1b[31m.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_backslash_in_a_path_is_doubled(here, capsys):  # S3
    assert shown(here, capsys, "a\\x0ab.txt") == (1, ["a\\\\x0ab.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_bidirectional_override_in_a_path_is_escaped(here, capsys):  # S4
    assert shown(here, capsys, "a\u202eb.txt") == (1, ["a\\u202eb.txt:1: canary", "kit: blocked: 1 finding"])


def test_the_hits_are_replaced_before_the_escape(here, capsys):  # S5
    name = f"\x1b-{plant(seeded()).reveal()}.txt"
    assert shown(here, capsys, name) == (1, ["\\x1b-[canary].txt: in the path: canary", "\\x1b-[canary].txt:1: canary",
                                              "kit: blocked: 2 findings"])


def test_a_value_across_a_slash_is_found(here, capsys):  # S6, doubt 12: a path is read whole
    value = slashed(seeded())
    folder, name = value.reveal().split("/")
    (here / folder).mkdir()
    (here / folder / f"{name}.txt").write_text("clean\n")
    assert run(capsys, [f"{value.reveal()}.txt"], (SLASHED,))[:2] == (1, ["[slashed].txt: in the path: slashed",
                                                                          "kit: blocked: 1 finding"])


def test_a_c1_line_break_in_a_path_is_escaped(here, capsys):  # S7: U+0085, a line break to Python
    assert shown(here, capsys, "a\x85b.txt") == (1, ["a\\x85b.txt:1: canary", "kit: blocked: 1 finding"])


@pytest.mark.clock
def test_a_dense_file_is_grouped_in_time():  # DN1, the expectation of P5 (P2's reviewer, R-04): a file's lines counted once
    text = "".join(f"line {n:06d} of a file\n" for n in range(45_000))
    hits = [Hit(at, at + 1, "line") for at in range(0, len(text), len(text) // 45_000)]
    start = time.monotonic()
    grouped = content_findings("dense.txt", text, hits)
    seconds = time.monotonic() - start
    assert (len(text) < 1 << 20, len(grouped), str(grouped[0]), str(grouped[-1]), seconds < 1) == (
        True, 45_000, "dense.txt:1: line", "dense.txt:45000: line", True)


def test_an_absolute_path_is_searched_relative(here, capsys):  # SC1, the expectation of P5, its note of 16:18
    value = plant(seeded())
    write(here, "a.txt", f"key {value.reveal()} end\n")
    code, out, err = run(capsys, [str(here / "a.txt")])
    assert (code, out) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])
