"""The CI, run before each push as the CI runs it (decisions 73 and 79; the expectation of P7, G, and its note "The fixes", D).

The workflow has one command step, `bash tools/ci.sh`, which runs the CI's script on each Python of its matrix. This tool
clones HEAD into a throwaway folder, the working tree's loose files left out as the CI's checkout leaves them; checks there
that the workflow is its expected text, WORKFLOW, alone in its folder; and runs the same script there, with a throwaway virtual
environment of this Python first on the PATH and pip's configuration files off, as on the CI's runner. So a step outside the
acceptance, or one run otherwise, is impossible by construction, and the tool reads no YAML. The script stops at its first
failing command by its own `set -euo pipefail`, as Actions' `bash -e` does.
Usage: python tools/ci_steps.py [--check] [--repo PATH]
"""
import argparse
import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = "tools/ci.sh"
WORKFLOW = '''# The CI (PLAN.md, 2.10; decisions 73 and 79): on every push, on Ubuntu, with Python 3.13, the floor, and 3.15, the newest;
# the whole history, which the whole-repository mode reads; and one command step, the CI's script, which the acceptance runs
# too, in a throwaway clone of HEAD, before each push (tools/ci_steps.py, which also checks that this file is its expected
# text, alone in its folder): so no step of the CI is left out of the acceptance, nor run otherwise, by construction.
# And on macOS, with the same two Pythons, by decision 146: four jobs, each the same steps.
name: tests
on: [push]
permissions:
  contents: read
jobs:
  tests:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest]
        python-version: ["3.13", "3.15"]
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0
        with:
          python-version: ${{ matrix.python-version }}
      - name: The CI's one script, which the acceptance runs too (decision 79)
        run: bash tools/ci.sh
'''  # the workflow, whole: the one source the test of it compares (decision 79)


def check(repo):
    """What keeps a repository's workflows from being the CI's one: the text of `.github/workflows/ci.yml`, and any other
    file beside it."""
    folder = Path(repo) / ".github" / "workflows"
    workflow = folder / "ci.yml"
    problems = [] if workflow.is_file() and workflow.read_text() == WORKFLOW else [
        "ci_steps: .github/workflows/ci.yml is not the expected workflow"]
    others = sorted(path.name for path in folder.iterdir() if path.name != "ci.yml") if folder.is_dir() else []
    return problems + [f"ci_steps: a workflow beside ci.yml: {name}" for name in others]


def commands(text):
    """The script's commands: its lines that are not blank, a comment or a shell option."""
    return [line.strip() for line in text.split("\n") if line.strip() and not line.strip().startswith(("#", "set "))]


def run(clone):
    """The script, in the clone, a throwaway virtual environment of this Python first on the PATH; its exit code."""
    with tempfile.TemporaryDirectory() as work:
        environment = Path(work) / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        return subprocess.run(["bash", SCRIPT], cwd=clone, env=runner_environment(environment)).returncode


def runner_environment(environment):
    """The script's environment, as on the CI's runner: the throwaway virtual environment first on the PATH, pip's
    configuration files off, and the runner's own switches, `CI` and `GITHUB_ACTIONS`, which change what the suite's tools
    print (decision 91)."""
    env = {**os.environ, "PATH": f"{environment / 'bin'}{os.pathsep}{os.environ.get('PATH', '')}",
           "VIRTUAL_ENV": str(environment), "PIP_CONFIG_FILE": os.devnull, "CI": "true", "GITHUB_ACTIONS": "true"}
    env.pop("PYTHONPATH", None)
    return env


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ci_steps")
    parser.add_argument("--check", action="store_true", help="check the workflow alone, run nothing")
    parser.add_argument("--repo", default=str(ROOT), help="the repository whose HEAD is checked and run")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as work:
        clone = Path(work) / "clone"
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(args.repo), str(clone)], check=True)
        problems = check(clone)
        if problems:
            print("\n".join(problems), flush=True)
            return 1
        print("ci_steps: the workflow is the expected one, alone in its folder", flush=True)
        if args.check:
            return 0
        code = run(clone)
    print(f"ci_steps: {SCRIPT} " + ("passed" if code == 0 else f"failed: exit {code}"), flush=True)
    return 1 if code else 0


if __name__ == "__main__":
    sys.exit(main())
