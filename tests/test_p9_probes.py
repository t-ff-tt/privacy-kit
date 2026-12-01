"""The probes' step (decision 121, I-10; decision 115): it does not start unless the reserve's default path is its own real
path and the `--reserve` given; it compares the four probes' lines through R's wrapper and the direct run's three lines with
R's expected ones; it checks, by their names, that no probe's file was left, and counts the reserve's regular files. A fake
wrapper and a fake sandbox, written by the test, stand for R's wrapper and `sandbox-exec`; the home is a stand-in, so that the
default path is a folder of the test's own; the real run of the probes is the run's step, outside the suite.
"""
import importlib
import os
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
WRAPPER = '''import sys
from pathlib import Path
name = Path(sys.argv[1]).name
lines = (Path(sys.argv[1]).parent / "EXPECTED.txt").read_text().splitlines()
line = next(l for l in lines if l.startswith(name + ": "))
print(line if name not in {wrong} else line + " (changed)")
'''
SANDBOX = '''#!{python}
import sys
from pathlib import Path
lines = (Path(sys.argv[-1]).parent / "EXPECTED.txt").read_text().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("It printed then:"))
got = [l.strip() for l in lines[start + 1:start + 4]]
got[-1] += {suffix}
print("\\n".join(got))
'''


def module():
    return importlib.import_module("evaluation.probes_step")


def stand_in(tmp_path, monkeypatch, files=3, wrong=(), link=False, direct_wrong=False):
    """A stand-in home whose reserve's default path holds `files` regular files, a fake wrapper and a fake sandbox, whose
    direct run's last line is changed when `direct_wrong`."""
    home = (tmp_path / "home").resolve()
    reserve = home / ".local" / "share" / "privacy-kit" / "reserve"
    if link:
        real = (tmp_path / "elsewhere").resolve()
        real.mkdir()
        reserve.parent.mkdir(parents=True)
        reserve.symlink_to(real)
    else:
        reserve.mkdir(parents=True)
    for n in range(files):
        (reserve / f"f{n}.txt").write_text("x")
    monkeypatch.setenv("HOME", str(home))
    wrapper = tmp_path / "wrapper.py"
    wrapper.write_text(WRAPPER.format(wrong=set(wrong)))
    sandbox = tmp_path / "sandbox"
    sandbox.write_text(SANDBOX.format(python=sys.executable, suffix=repr(" (changed)" if direct_wrong else "")))
    sandbox.chmod(0o755)
    shell = tmp_path / "wrapper.sh"
    shell.write_text(f'exec "{sys.executable}" -I "{wrapper}" "$1"\n')
    return reserve, shell, sandbox


def step(reserve, shell, sandbox, count):
    return caught((ModuleNotFoundError, AttributeError), lambda: module().main(
        ["--reserve", str(reserve), "--count", str(count), "--wrapper", str(shell), "--sandbox", str(sandbox)]))


def test_a_default_path_through_a_link_runs_no_probe(tmp_path, monkeypatch, capsys):  # PS1
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch, link=True)
    assert (step(reserve, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        4, ["probes: the reserve's default path is not its own real path: no probe run"])


def test_a_reserve_other_than_the_default_path_runs_no_probe(tmp_path, monkeypatch, capsys):  # PS2
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch)
    other = tmp_path / "other"
    other.mkdir()
    assert (step(other, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        4, ["probes: --reserve is not the reserve's default path: no probe run"])


def test_every_line_as_expected_no_probe_file_and_the_files_counted(tmp_path, monkeypatch, capsys):  # PS3
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch)
    assert (step(reserve, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        0, ["probes: lines as expected 4 of 4; direct lines 3 of 3; probe files left 0; regular files 3 of 3; all: yes"])


def test_a_probe_s_file_left_in_the_reserve_is_no(tmp_path, monkeypatch, capsys):  # PS4
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch)
    (reserve / "probe-main.txt").write_text("x")
    assert (step(reserve, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        1, ["probes: lines as expected 4 of 4; direct lines 3 of 3; probe files left 1; regular files 4 of 3; all: no"])


def test_a_probe_s_line_other_than_its_expected_one_is_no(tmp_path, monkeypatch, capsys):  # PS5
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch, wrong=("raises.py",))
    assert (step(reserve, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        1, ["probes: lines as expected 3 of 4; direct lines 3 of 3; probe files left 0; regular files 3 of 3; all: no"])


def test_a_count_of_regular_files_other_than_the_given_one_is_no(tmp_path, monkeypatch, capsys):  # PS6
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch)
    assert (step(reserve, shell, sandbox, 4), capsys.readouterr().out.splitlines()[-1:]) == (
        1, ["probes: lines as expected 4 of 4; direct lines 3 of 3; probe files left 0; regular files 3 of 4; all: no"])


def test_a_direct_line_other_than_its_expected_one_is_no(tmp_path, monkeypatch, capsys):  # PS7
    reserve, shell, sandbox = stand_in(tmp_path, monkeypatch, direct_wrong=True)
    assert (step(reserve, shell, sandbox, 3), capsys.readouterr().out.splitlines()[-1:]) == (
        1, ["probes: lines as expected 4 of 4; direct lines 2 of 3; probe files left 0; regular files 3 of 3; all: no"])
