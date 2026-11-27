"""The CI's steps, run before each push (decision 73, (b); the expectation of P7, G).

Reads every `run` step of every job of `.github/workflows/*.yml`, each command once, in the order it first appears, so that a
matrix never makes a step run twice nor be skipped; a `uses` step (the checkout, the setup of Python) is the runner's, not a
command. It reads only the shape the workflows use: a step's keys among name, uses, with and run, a `run` of one line with no
expression in it; anything else stops it, as a step it cannot read, never skipped. Then, unless --list, it runs the commands
one by one in a throwaway clone of `HEAD`, the working tree's loose files left out as the CI's checkout leaves them, with a
throwaway virtual environment of this Python first on the PATH and pip's configuration files off, as on the CI's runner; it
stops at the first step that fails. No step at all is a failure, never a clean run.
Usage: python tools/ci_steps.py [--list] [--repo PATH]
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINE = re.compile(r"(?P<indent> *)(?P<dash>- )?(?P<key>[A-Za-z0-9_-]+):(?: +(?P<value>.*?))?(?: +#.*)? *")  # a comment after a space
KEYS = {"name", "uses", "with", "run"}


class Unread(Exception):
    """A step the tool cannot read: its job, its number and why."""


def steps(text):
    """Every job's `run` commands, each once, in the order they first appear."""
    commands, job, inside, item, step = [], None, None, None, None
    for raw in text.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        found = LINE.fullmatch(raw)
        indent = len(raw) - len(raw.lstrip(" "))
        if inside is not None and indent <= inside:  # the steps' block ends
            finish(job, step, commands)
            inside, item, step = None, None, None
        if inside is None:
            if found and indent == 2 and not found.group("dash"):
                job = found.group("key")
            if found and found.group("key") == "steps" and found.group("value") is None:
                inside = indent
            continue
        if found and found.group("dash"):  # a new step
            finish(job, step, commands)
            item = indent
            step = {"number": (step or {}).get("number", 0) + 1, "keys": {}}
            add(job, step, found)
        elif found and step is not None and indent == item + 2:
            add(job, step, found)
        elif step is not None and indent > item + 2 and step.get("last") == "with":
            continue  # a value of `with`, the runner's
        else:
            raise Unread(f"job {job}, step {(step or {}).get('number', 0)}: a line it does not know")
    finish(job, step, commands)
    return commands


def add(job, step, found):
    key, value = found.group("key"), found.group("value")
    where = f"job {job}, step {step['number']}"
    if key not in KEYS:
        raise Unread(f"{where}: a key it does not know: {key}")
    if key == "run" and (value is None or value[:1] in ("|", ">")):
        raise Unread(f"{where}: a block run")
    if key == "run" and "${{" in value:
        raise Unread(f"{where}: an expression in a command")
    step["keys"][key], step["last"] = value, key


def finish(job, step, commands):
    if step is None:
        return
    if "run" not in step["keys"] and "uses" not in step["keys"]:
        raise Unread(f"job {job}, step {step['number']}: neither run nor uses")
    command = step["keys"].get("run")
    if command is not None and command not in commands:
        commands.append(command)


def workflows(repo):
    return [path.read_text() for path in sorted((Path(repo) / ".github" / "workflows").glob("*.yml"))]


def run(commands, repo):
    """Each command in a throwaway clone of the repository's HEAD, a fresh virtual environment first on the PATH; the
    number of the step that failed, or None."""
    with tempfile.TemporaryDirectory() as work:
        clone, environment = Path(work) / "clone", Path(work) / "venv"
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(repo), str(clone)], check=True)
        venv.EnvBuilder(with_pip=True).create(environment)
        env = {**os.environ, "PATH": f"{environment / 'bin'}{os.pathsep}{os.environ.get('PATH', '')}",
               "VIRTUAL_ENV": str(environment), "PIP_CONFIG_FILE": os.devnull}
        env.pop("PYTHONPATH", None)
        for number, command in enumerate(commands, 1):
            done = subprocess.run(command, shell=True, cwd=clone, env=env)
            print(f"step {number}: {command}: exit {done.returncode}", flush=True)
            if done.returncode:
                return number
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ci_steps")
    parser.add_argument("--list", action="store_true", help="print the steps, run none")
    parser.add_argument("--repo", default=str(ROOT), help="the repository whose workflows and HEAD are read")
    args = parser.parse_args(argv)
    commands = []
    try:
        for text in workflows(args.repo):
            commands += [command for command in steps(text) if command not in commands]
    except Unread as why:
        print(f"ci_steps: a step it cannot read: {why}")
        return 1
    if not commands:
        print("ci_steps: no run step in the workflows")
        return 1
    if args.list:
        print("\n".join([f"step {n}: {command}" for n, command in enumerate(commands, 1)] + [f"ci_steps: {len(commands)} steps"]))
        return 0
    failed = run(commands, args.repo)
    if failed:
        print(f"ci_steps: step {failed} failed: {commands[failed - 1]}")
        return 1
    print(f"ci_steps: {len(commands)} step{'' if len(commands) == 1 else 's'}, all passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
