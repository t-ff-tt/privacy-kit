"""The clean clone, by the README (P10's expectation, G; AGENTS.md, 10, "A clean clone, following the README, runs"): the README's
one block marked for the clean clone, run to the letter in one shell, in a throwaway folder with a HOME of its own, its URL's
placeholder replaced by the source given; with `--from-checkout`, the CI's run, the clone command's `--branch` left out, since
the checkout is the clone; and with a pip that is set to install for the user, which a virtual environment refuses unless told
otherwise. The block's last command is `kit status`, whose exit is the status. Then, in the folder the block
leaves the shell in, a value built at run time, a token of one of the kit's vendors, is committed, and must be refused by the
token rule: the commit exits other than 0 and the kit's finding line names the planted file and `token`. Prints the count of
commands, each one's exit, the refusal and the status; never the value, nor the commands' own output.
Usage: python tools/clean_clone.py --source <a path or a URL> [--readme README.md] [--workdir DIR]
       python tools/clean_clone.py --from-checkout <the checkout's folder> [--readme README.md] [--workdir DIR]   (exit 1 on any)"""
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- the clean clone runs this block -->"
PLACEHOLDER = "<repository-url>"  # no apostrophe, so that the block pastes into a shell (decision 137, its note)
FENCE = "`" * 3
PLANTED = "planted.txt"
KEPT = ("PATH", "LANG", "LC_ALL", "TMPDIR", "PIP_NO_INDEX", "PIP_FIND_LINKS")  # the run's environment, by an allow-list
BUILD = ("import random, re\n"  # a GitHub token's shape, built at run time, never printed: a prefix and 36 letters or digits
         "draw, letters = random.SystemRandom(), 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'\n"
         "while True:\n"
         "    body = ''.join(draw.choice(letters) for _ in range(36))\n"
         "    if not re.search(r'(?i:example)|(.)\\1{7}', body):\n"
         "        break\n"
         "open('" + PLANTED + "', 'w').write('g' + 'hp_' + body + '\\n')\n")


def block(text):
    """The commands of the README's one block marked for the clean clone, one a line, blank lines and comments left out."""
    marks = text.count(MARK)
    if marks == 0:
        raise ValueError("the README holds no block marked for the clean clone")
    if marks > 1:
        raise ValueError(f"the README holds {marks} blocks marked for the clean clone")
    found = re.search(re.escape(MARK) + r"\n" + FENCE + r"[a-z]*\n(.*?)\n" + FENCE, text, re.S)
    if not found:
        raise ValueError("the marked block is not a fenced block right after its mark")
    commands = [line for line in found.group(1).splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if not commands or not commands[-1].rstrip().endswith("kit status"):
        raise ValueError("the block's last command is not `kit status`")
    return commands


def script(commands, source, from_checkout=False):
    """One bash script: each command in turn, in one shell, its exit written to the status file, the first that fails ending
    it; then the planted value's commit, its exit and the kit's finding lines for it written there too."""
    lines = ["set -u"]
    for n, command in enumerate(commands, 1):
        command = command.replace(PLACEHOLDER, shlex.quote(source))
        if from_checkout and n == 1 and command.startswith("git clone"):
            command = re.sub(r" --branch \S+", "", command)
        lines += [command, f'st=$?; echo "command {n}: exit $st" >> "$STATUS"; [ $st -eq 0 ] || exit 100']
    lines += [f'"$BUILDER" -I -c {shlex.quote(BUILD)}', f"git add {PLANTED}",
              'git commit -q -m planted > "$COMMIT_LOG" 2>&1; echo "commit: exit $?" >> "$STATUS"',
              f'echo "token lines: $(grep -c -x "{PLANTED}:1: token" "$COMMIT_LOG")" >> "$STATUS"']
    return "\n".join(lines) + "\n"


def run(readme_text, source, workdir, from_checkout=False):
    """The block run in the work folder; (the commands, their exits, the commit's exit or None, its token lines)."""
    commands = block(readme_text)
    workdir.mkdir(parents=True, exist_ok=True)
    home, status, log = workdir / "home", workdir / "status.txt", workdir / "commit.log"
    (home / ".config/pip").mkdir(parents=True, exist_ok=True)
    (home / ".config/pip/pip.conf").write_text("[install]\nuser = true\n")  # as people who use Homebrew's or Debian's Python may have it: pip then refuses a virtual environment, unless told --no-user (P14)
    env = {k: os.environ[k] for k in KEPT if k in os.environ}
    env.update({"HOME": str(home), "STATUS": str(status), "COMMIT_LOG": str(log), "BUILDER": sys.executable})
    status.write_text("")
    with open(workdir / "commands.log", "w") as output:
        subprocess.run(["bash", "-c", script(commands, source, from_checkout)], cwd=workdir, env=env, stdout=output,
                       stderr=subprocess.STDOUT)
    exits, commit, tokens = [], None, 0
    for line in status.read_text().splitlines():
        if line.startswith("command "):
            exits.append(int(line.rsplit(" ", 1)[1]))
        elif line.startswith("commit: exit "):
            commit = int(line.rsplit(" ", 1)[1])
        elif line.startswith("token lines: "):
            tokens = int(line.rsplit(" ", 1)[1] or 0)
    return commands, exits, commit, tokens


def main(argv=None):
    parser = argparse.ArgumentParser(description="the clean clone, by the README's marked block")
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("--source")
    where.add_argument("--from-checkout")
    parser.add_argument("--readme", default=str(ROOT / "README.md"))
    parser.add_argument("--workdir")
    args = parser.parse_args(argv)
    try:
        text = Path(args.readme).read_text(encoding="utf-8")
        block(text)
    except ValueError as error:
        print(f"clean_clone: {error}")
        return 1
    workdir = Path(args.workdir).resolve() if args.workdir else Path(tempfile.mkdtemp(prefix="clean-clone-"))
    try:
        source = args.source or str(Path(args.from_checkout).resolve())
        commands, exits, commit, tokens = run(text, source, workdir, from_checkout=bool(args.from_checkout))
    finally:
        if not args.workdir:
            shutil.rmtree(workdir, ignore_errors=True)
    print(f"clean_clone: commands: {len(commands)}")
    for n, code in enumerate(exits, 1):
        print(f"clean_clone: command {n}: exit {code}")
    whole = len(exits) == len(commands) and all(code == 0 for code in exits)
    refused = whole and commit not in (None, 0) and tokens >= 1
    if whole:
        print(f"clean_clone: refused: {'yes, by token' if refused else 'no'}")
    if len(exits) == len(commands):
        print(f"clean_clone: status: {exits[-1]}")
    return 0 if refused else 1


if __name__ == "__main__":
    sys.exit(main())
