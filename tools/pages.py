"""The command blocks of the pages that whoever adopts the kit follows (decisions 173, (5), and 176; P14's expectation, D): each fenced `sh` or `yaml` block of docs/usage.md and of docs/false-alarms.md, run as the page writes it,
in a throwaway HOME where the kit is installed from the checkout given, against what the page says of it. A block's name stands in a comment right above it, `<!-- run: NAME -->`; a block with no name, a name with no case in CASES and a case
with no block are problems, so that no command enters a page unproved. The clone's `--branch` is left out, as in tools/clean_clone.py, and its address is the checkout's; of the CI's example, the kit's own command runs on a whole
clone, a shallow one and a partial one. Prints each block's name and whether it does what its page says; never a command's output.
Usage: python tools/pages.py --from-checkout DIR [--only NAME ...]   (exit 1 on any problem)"""
import argparse
import hashlib
import json
import os
import random
import re
import shlex
import string
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("docs/usage.md", "docs/false-alarms.md")
FENCE = re.compile(r"(?:^<!-- run: ([a-z-]+) -->\n)?^```(?:sh|yaml)\n(.*?)^```$", re.M | re.S)
KEPT = ("PATH", "LANG", "LC_ALL", "TMPDIR", "PIP_NO_INDEX", "PIP_FIND_LINKS")
ME = "Ana Example <ana@example.com>"
OWN = "#!/bin/sh\necho {name} >> \"$HOME/own-hooks\"\n"  # a hook of the person's own, which says that it ran


def blocks(text):
    """A page's blocks: each one's name, None when it has none, and its text."""
    return [(m[1], m[2]) for m in FENCE.finditer(text)]


def problems(found, cases):
    """What keeps the pages' blocks and this tool's cases from being the same names, once each."""
    names = [name for name, _ in found if name]
    return ([f"a block with no name, its first line {block.splitlines()[0]!r}" for name, block in found if not name] + [f"{name}: twice" for name in sorted(set(names)) if names.count(name) > 1]
            + [f"{name}: no case" for name in sorted(set(names) - set(cases))] + [f"{name}: no block" for name in sorted(set(cases) - set(names))])


class World:
    """A HOME of its own with the kit in `~/.privacy-kit`, and the repositories that the cases make in it."""

    def __init__(self, folder, checkout):
        self.home, self.checkout = Path(folder).resolve() / "home", Path(checkout).resolve()
        (self.home / ".config/pip").mkdir(parents=True)
        (self.home / ".config/pip/pip.conf").write_text("[install]\nuser = true\n")  # as in tools/clean_clone.py
        self.env = {**{k: os.environ[k] for k in KEPT if k in os.environ}, "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"}
        self.kit = self.home / ".privacy-kit/bin/kit"

    def run(self, *command, at=None):
        return subprocess.run([str(c) for c in command], cwd=at or self.home, env=self.env, capture_output=True, text=True)

    def sh(self, block, at=None):
        """A block, to the letter but for the clone's address and its branch."""
        return self.run("bash", "-c", re.sub(r" --branch \S+", "", block).replace("<repository-url>", shlex.quote(str(self.checkout))), at=at)

    def repository(self, name, install=True):
        """A repository with its identities list in its first commit and, unless told, the kit's hooks."""
        at = self.home / name
        (at / ".privacy-kit").mkdir(parents=True)
        (at / ".privacy-kit/identities").write_text(ME + "\n")
        for command in (("init", "-q", "-b", "main"), ("config", "user.name", "Ana Example"), ("config", "user.email", "ana@example.com"), ("add", "."), ("commit", "-q", "-m", "The list")):
            self.run("git", *command, at=at)
        if install:
            self.run(self.kit, "install", at=at)
        return at

    def commit(self, at, name, text, *flags):
        (at / name).write_text(text)
        self.run("git", "add", name, at=at)
        return self.run("git", "commit", "-q", "-m", "A file", *flags, at=at)

    def ran(self):
        """The person's own hooks that ran since the last time this was asked."""
        log = self.home / "own-hooks"
        said = log.read_text().split() if log.exists() else []
        log.unlink(missing_ok=True)
        return said


def token():
    """A GitHub token's shape, built at run time and never printed."""
    return "g" + "hp_" + "".join(random.SystemRandom().choice(string.ascii_letters + string.digits) for _ in range(36)) + "\n"


def beside_yours(world, at, block, folder):
    """A hook of the person's own under each name in `folder`, and then the page's block: both run, the kit's first at the push alone; the kit stops a token at each; and a second run of the block changes nothing."""
    for name in ("pre-commit", "commit-msg", "pre-push"):
        (at / folder / name).write_text(OWN.format(name=name))
        (at / folder / name).chmod(0o755)
    remote = world.home / f"{at.name}.git"
    world.run("git", "init", "-q", "--bare", remote)
    world.run("git", "remote", "add", "origin", remote, at=at)
    done = world.sh(block, at)
    state = lambda: {p.name: p.read_bytes() for p in sorted((at / folder).iterdir()) if p.is_file()}
    before = state()
    again = world.sh(block, at)
    clean, ran = world.commit(at, "a.txt", "one\n"), world.ran()
    sent, went = world.run("git", "push", "-q", "origin", "main", at=at), world.ran()
    refused, tried = world.commit(at, "b.txt", token()), world.ran()
    world.commit(at, "b.txt", token(), "--no-verify")
    world.ran()
    stopped, held = world.run("git", "push", "-q", "origin", "main", at=at), world.ran()
    return (done.returncode, again.returncode, state() == before, clean.returncode, ran, sent.returncode, went, refused.returncode != 0, "b.txt:1: token" in refused.stdout + refused.stderr, tried,
            stopped.returncode != 0, held) == (0, 0, True, 0, ["pre-commit", "commit-msg"], 0, ["pre-push"], True, True, ["pre-commit"], True, [])


def joined(world, block):
    return beside_yours(world, world.repository("joined", install=False), block, ".git/hooks")


def husky(world, block):
    at = world.repository("husky", install=False)
    (at / ".husky/_").mkdir(parents=True)
    for name in ("pre-commit", "commit-msg", "pre-push"):  # what husky 9 keeps there: a file that runs the person's own by `sh -e`
        (at / ".husky/_" / name).write_text('#!/bin/sh\nsh -e ".husky/$(basename "$0")" "$@"\n')
        (at / ".husky/_" / name).chmod(0o755)
    world.run("git", "config", "core.hooksPath", ".husky/_", at=at)
    return beside_yours(world, at, block, ".husky")


def try_yours(world, block):
    at, remote = world.repository("tried"), world.home / "tried.git"
    world.run("git", "init", "-q", "--bare", remote)
    world.run("git", "remote", "add", "origin", remote, at=at)
    head = world.run("git", "rev-parse", "HEAD", at=at).stdout
    done = world.sh(block, at)
    said = (done.stdout + done.stderr).splitlines()
    last = [line for line in said if line.startswith("kit: ")][-1:]
    return ("author: identity" in said, "trailer:3: identity" in said, bool(last) and not last[0].endswith(" 0 names"), world.run("git", "rev-parse", "HEAD", at=at).stdout == head) == (True, True, True, True)


def take_out(world, block):
    at = world.repository("left")
    (at / ".git/hooks/pre-push.mine").write_text(OWN.format(name="pre-push"))
    done = world.sh(block, at)
    left = sorted(p.name for p in (at / ".git/hooks").iterdir() if not p.name.endswith(".sample"))
    return (done.returncode, left, world.run("git", "ls-files", at=at).stdout) == (0, ["pre-push"], "")


def terms_folder(world, block):
    return world.sh(block).returncode == 0 and (world.home / ".config/privacy-kit").is_dir()


def take_out_terms(world, block):
    (world.home / ".config/privacy-kit").mkdir(parents=True, exist_ok=True)
    (world.home / ".config/privacy-kit/private-terms.txt").write_text("Blue Heron\n")
    return world.sh(block).returncode == 0 and not (world.home / ".config/privacy-kit").exists()


def take_out_kit(world, block):  # the last of all: no other case has a kit after it
    return world.sh(block).returncode == 0 and not (world.home / ".privacy-kit").exists()


def update(world, block):
    at = world.repository("updated")
    done, status = world.sh("set -e\n" + block), world.run(world.kit, "status", at=at)  # each command counts, and not the last alone
    return (done.returncode, status.returncode, status.stdout.splitlines()[-1:]) == (0, 0, ["kit: the 3 hooks are active"])


def history(world, block):
    """A history of more people than the one who commits now: another author, a co-author, a sign-off and a tagger."""
    at = world.repository("history", install=False)
    others = [f"{name} Example <{name.lower()}@example.com>" for name in ("Bia", "Caio", "Duda")]
    world.commit(at, "a.txt", "one\n", "-m", f"Co-authored-by: {others[0]}\nSigned-off-by: {others[1]}", "--author", others[2])
    world.run("git", "-c", "user.name=Eva Example", "-c", "user.email=eva@example.com", "tag", "-a", "v0", "-m", "A tag", at=at)
    first = world.run(world.kit, "--no-private-terms", "repository", at=at).returncode
    done = world.sh(block, at)
    return (first, done.returncode, world.run(world.kit, "--no-private-terms", "repository", at=at).returncode) == (1, 0, 0)


def ci(world, block):
    """The example's own command of the kit, on a whole clone, a shallow one and a partial one of a history where a token came in and went out (decision 173, (5))."""
    command = re.search(r"^      - run: (kit .*)$", block, re.M)
    at = world.repository("source", install=False)
    for text in (token(), "clean\n"):
        world.commit(at, "a.txt", text)
    world.run("git", "config", "uploadpack.allowFilter", "true", at=at)
    said = []
    for name, *flags in (("whole",), ("shallow", "--depth", "1"), ("partial", "--filter=blob:none")):
        world.run("git", "clone", "-q", *flags, f"file://{at}", world.home / name)
        done = world.sh(f"{shlex.quote(str(world.kit.parent))}/{command[1]}" if command else "false", world.home / name)
        said.append((done.returncode, bool(re.search(r"a\.txt:1: token$", done.stdout, re.M))))
    return said == [(1, True), (4, False), (1, True)] and "fetch-depth: 0" in block


def whole_file(world, block):
    at = world.repository("picture")
    (at / "logo.png").write_bytes(b"\x89PNG\0\1")
    world.run("git", "add", "logo.png", at=at)
    digits = world.sh(block, at).stdout.split()[:1]
    (at / ".privacy-kit/exceptions.json").write_text(json.dumps([{"path": "logo.png", "type": "review", "sha256": "".join(digits), "reason": "a picture"}]))
    world.run("git", "add", ".", at=at)
    return digits == [hashlib.sha256(b"\x89PNG\0\1").hexdigest()] and world.run("git", "commit", "-q", "-m", "A picture", at=at).returncode == 0


def clean_exceptions(world, block):
    """A list of two entries, one of them for a file that no longer needs it: what the kit then names tells the two apart."""
    at, value = world.repository("grown", install=False), token()
    world.commit(at, "old.txt", value)
    entry = lambda path, text: {"path": path, "type": "token", "sha256": hashlib.sha256(text.strip().encode()).hexdigest(), "reason": "a test"}
    world.commit(at, ".privacy-kit/exceptions.json", json.dumps([entry("old.txt", value), entry("gone.txt", "nothing")]))
    done = world.sh(block, at)
    return (done.returncode, "old.txt:1: token" in done.stdout, "gone.txt" in done.stdout, len(json.loads((world.home / "exceptions-before.json").read_text()))) == (1, True, False, 2)


CASES = {"terms-folder": terms_folder, "update": update, "history": history, "ci": ci, "joined": joined, "husky": husky, "try-yours": try_yours, "take-out": take_out, "whole-file": whole_file,
         "clean-exceptions": clean_exceptions, "take-out-terms": take_out_terms, "take-out-kit": take_out_kit}


def main(argv=None):
    parser = argparse.ArgumentParser(description="the pages' command blocks, run as they are written")
    parser.add_argument("--from-checkout", required=True)
    parser.add_argument("--only", nargs="+", choices=sorted(CASES), default=sorted(CASES, key=list(CASES).index))
    args = parser.parse_args(argv)
    found = [block for page in PAGES for block in blocks((ROOT / page).read_text(encoding="utf-8"))]
    wrong = problems(found, CASES)
    with tempfile.TemporaryDirectory(prefix="pages-") as folder:
        world = World(folder, args.from_checkout)
        made = [world.run(sys.executable, "-m", "venv", world.home / ".privacy-kit"), world.run(world.home / ".privacy-kit/bin/pip", "install", "-q", "--no-user", world.checkout)]
        if any(step.returncode for step in made):
            wrong.append("the kit was not installed")
        for name in [] if wrong else args.only:
            right = CASES[name](world, dict(found)[name])
            print(f"pages: {name}: {'as its page says' if right else 'NOT AS ITS PAGE SAYS'}", flush=True)
            wrong += [] if right else [name]
    for problem in wrong:
        print(f"pages: {problem}")
    print(f"pages: {len(found)} blocks, {len(wrong)} problems")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
