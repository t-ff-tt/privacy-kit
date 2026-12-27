"""The CI and the tool that runs it before each push (decisions 73 and 79; the expectation of P7, F and G, and its note "The
fixes", D): the workflow, on push alone, runs one command step, `bash tools/ci.sh`, on each Python of its matrix; the tool
checks that the workflow is its expected text, alone in its folder, and runs the same script in a throwaway clone of HEAD. So
no step of the CI is left out of the acceptance, nor run otherwise, by construction.

The workflow's and the script's cases read this repository's own files (a mutant's copy reads its own); the tool's runs build
repositories of the test's own, with no hook and no signing.
"""
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from repos import made  # noqa: E402


def tool():
    """The tool, imported in each case, so that the red run gives each case its own reason (P6's report)."""
    import ci_steps
    return ci_steps

COMMANDS = ['python -m pip install ".[dev]"', "kit --version",  # each pin in the `dev` extra alone; what fails in seconds, first (P11's F)
            "ruff check src tests tools evaluation", "mypy src",  # the type checker (P12's TY1; decision 178)
            "python tools/clock_times.py",  # decision 110's check (P9's CT6)
            "python tools/excerpts.py",  # decision 112's check over this repository's own list (P9's B)
            "python tools/readme.py",  # its numbers against their records and the kit measured (P11's E)
            "python -m pytest --assert=plain --tb=short", "python tools/none_check.py", "kit --no-private-terms repository",
            "python tools/clean_clone.py --from-checkout .",  # the README's install, to the letter (P10's CC8)
            "python tools/pages.py --from-checkout ."]  # and the pages' command blocks (P14's D)


def test_the_workflow_is_its_expected_text():  # CI1
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert (tool().check(ROOT), text == tool().WORKFLOW) == ([], True)


def repository(folder, script, extra=None):
    """A repository of the test's own: the expected workflow, this script as tools/ci.sh, and any extra files."""
    made(folder, {".github/workflows/ci.yml": tool().WORKFLOW, "tools/ci.sh": script, **(extra or {})})
    return folder


def test_a_second_workflow_fails_the_check(tmp_path, capsys):  # CI2
    repo = repository(tmp_path / "r", "true\n", {".github/workflows/other.yaml": "on: [push]\n"})
    code = tool().main(["--check", "--repo", str(repo)])
    assert (tool().check(repo), code, capsys.readouterr().out.splitlines()[-1]) == (
        ["ci_steps: a workflow beside ci.yml: other.yaml"], 1, "ci_steps: a workflow beside ci.yml: other.yaml")


def test_the_script_runs_the_ci_s_steps_and_stops_at_an_error():  # CI3
    text = (ROOT / "tools" / "ci.sh").read_text()
    first = [line for line in text.splitlines() if line.strip() and not line.startswith("#")][0]  # before any command (21:04)
    assert (tool().commands(text), first) == (COMMANDS, "set -euo pipefail")


def test_a_failing_script_fails_the_tool(tmp_path, capfd):  # CS3
    repo = repository(tmp_path / "r", "exit 3\n")
    code = tool().main(["--repo", str(repo)])
    assert (code, capfd.readouterr().out.splitlines()[-1]) == (1, "ci_steps: tools/ci.sh failed: exit 3")


def test_the_script_runs_in_a_clone_of_head(tmp_path, capfd):  # CS6
    repo = repository(tmp_path / "r", "echo committed\n")
    (repo / "tools" / "ci.sh").write_text("exit 1\n")  # changed in the working tree, never committed
    code = tool().main(["--repo", str(repo)])
    out = capfd.readouterr().out.splitlines()
    assert (code, "committed" in out, out[-1]) == (0, True, "ci_steps: tools/ci.sh passed")


def test_the_script_stops_at_a_failing_command_as_actions_bash_e_does(tmp_path, capfd):  # CS7
    text = (ROOT / "tools" / "ci.sh").read_text()
    head = "".join(line + "\n" for line in text.splitlines() if not tool().commands(line))  # its own lines but the commands
    repo = repository(tmp_path / "r", head + "false; true\necho after-the-failure\n")
    code = tool().main(["--repo", str(repo)])
    assert (code, "after-the-failure" in capfd.readouterr().out) == (1, False)


def test_the_ci_s_script_runs_with_the_runner_s_switches():  # EC1 (decision 91): CI and GITHUB_ACTIONS, as Actions sets them
    env = tool().runner_environment(Path("/v"))
    assert (env.get("CI"), env.get("GITHUB_ACTIONS")) == ("true", "true")


def test_a_tool_s_version_is_pinned_in_one_place():  # LN2 (the expectation of P11, F): the `dev` extra; and the linter's rules, whole
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    lint = project["tool"].get("ruff", {}).get("lint", {})
    assert (project["project"]["optional-dependencies"]["dev"], [c for c in tool().commands((ROOT / "tools" / "ci.sh").read_text()) if "==" in c],
            lint.get("select"), lint.get("ignore"), lint.get("mccabe"), project["tool"].get("mypy", {}).get("check_untyped_defs")) == (
        ["pytest==9.2.0", "ruff==0.17.8", "mypy==2.5.0"], [], ["E9", "F", "B", "C90"], ["B905"], {"max-complexity": 20}, True)
