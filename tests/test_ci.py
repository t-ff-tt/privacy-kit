"""The CI's workflow and the tool that runs its steps before each push (decision 73; the expectation of P7, F and G).

The workflow's cases read this repository's own `.github/workflows/ci.yml` (a mutant's copy reads its own); the tool's
read workflows written at run time, in repositories of the test's own, with no hook and no signing.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from repos import made  # noqa: E402


def tool():
    """The tool, imported in each case, so that the red run gives each case its own reason (P6's report)."""
    import ci_steps
    return ci_steps

COMMANDS = ['python -m pip install . "pytest==9.2.0"', "kit --version", "python -m pytest --assert=plain --tb=short",
            "python tools/none_check.py", "kit --no-private-terms repository"]


def workflow():
    """The repository's workflow, read by the tool's own reader, so that a case is the tool's too (the None-check)."""
    texts = tool().workflows(ROOT)
    return texts[0] if len(texts) == 1 else None


def test_the_tests_run_on_the_floor_and_the_newest_python():  # CI1
    text = workflow()
    assert ('python-version: ["3.13", "3.15"]' in text, "fail-fast: false" in text,
            "python-version: ${{ matrix.python-version }}" in text) == (True, True, True)


def test_the_checkout_fetches_the_whole_history():  # CI2
    assert "fetch-depth: 0" in workflow()


def test_the_whole_repository_mode_runs_without_the_terms():  # CI3
    assert tool().steps(workflow())[-2:] == ["python tools/none_check.py", "kit --no-private-terms repository"]


def test_the_tool_lists_this_repository_s_steps(capsys):  # CS1
    code = tool().main(["--list"])
    assert (code, capsys.readouterr().out.splitlines()) == (
        0, [f"step {n}: {command}" for n, command in enumerate(COMMANDS, 1)] + ["ci_steps: 5 steps"])


TWO_JOBS = """name: tests
on: [push]
jobs:
  first:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v1
        with:
          fetch-depth: 0
      - name: One
        run: echo one
      - run: echo shared
  second:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.13", "3.15"]
    steps:
      - uses: actions/setup-python@v1
        with:
          python-version: ${{ matrix.python-version }}
      - run: echo shared
      - name: Two
        run: echo two
"""


def test_every_job_s_steps_are_read_each_command_once():  # CS2
    assert tool().steps(TWO_JOBS) == ["echo one", "echo shared", "echo two"]


def repository(folder, *commands):
    """A repository of the test's own whose workflow runs these commands, one job."""
    text = "jobs:\n  only:\n    runs-on: ubuntu-latest\n    steps:\n" + "".join(f"      - run: {c}\n" for c in commands)
    made(folder, {".github/workflows/ci.yml": text})
    return folder


def test_a_failing_step_stops_the_tool(tmp_path, capsys):  # CS3
    repo = repository(tmp_path / "r", "true", "false", "touch after.txt")
    code = tool().main(["--repo", str(repo)])
    out = capsys.readouterr().out.splitlines()
    assert (code, [line for line in out if line.startswith("step")], out[-1]) == (
        1, ["step 1: true: exit 0", "step 2: false: exit 1"], "ci_steps: step 2 failed: false")


def test_no_run_step_is_never_clean(tmp_path, capsys):  # CS4
    repo = tmp_path / "r"
    made(repo, {".github/workflows/ci.yml": "jobs:\n  only:\n    steps:\n      - uses: actions/checkout@v1\n"})
    assert (tool().main(["--list", "--repo", str(repo)]), capsys.readouterr().out.splitlines()) == (
        1, ["ci_steps: no run step in the workflows"])


@pytest.mark.parametrize("step, why", [
    ("      - run: |\n          echo one\n", "a block run"),
    ("      - run: echo one\n        env:\n          A: b\n", "a key it does not know: env"),
    ("      - run: echo ${{ matrix.python-version }}\n", "an expression in a command"),
], ids=["block", "key", "expression"])
def test_a_step_it_cannot_read_stops_it(step, why):  # CS5
    text = "jobs:\n  only:\n    steps:\n      - run: echo zero\n" + step
    with pytest.raises(tool().Unread) as raised:
        tool().steps(text)
    assert str(raised.value) == f"job only, step 2: {why}"


def test_the_steps_run_in_a_clone_of_head(tmp_path, capsys):  # CS6
    repo = repository(tmp_path / "r", "test ! -e loose.txt")
    (repo / "loose.txt").write_text("left uncommitted\n")
    code = tool().main(["--repo", str(repo)])
    assert (code, capsys.readouterr().out.splitlines()[-1]) == (0, "ci_steps: 1 step, all passed")
