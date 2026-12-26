"""`kit install` and `kit status` (PLAN.md, 2.9; decisions 7, 23, 48 and 50).

`kit install` writes the pre-commit, the commit-msg and the pre-push hooks into the repository's
common hooks folder, the one every worktree shares, each running the Python that ran it, by
Python's isolated mode, so that neither the repository nor the environment can put another kit in
its place. It never writes over a hook, nor under a `core.hooksPath`, nor from a kit that lives
inside the repository, whose hooks would run the code being edited. `kit status` says whether each
hook is the kit's and would run. Nothing here deletes a file.
"""
import os
import shlex
import subprocess
import sys
from pathlib import Path

from privacy_kit.findings import CONFIG

NAMES = ("pre-commit", "commit-msg", "pre-push")
TEXT = """#!/bin/sh
# The privacy kit's {name} hook, written by kit install; kit status checks it byte by byte. Do not edit.
python={python}
if [ ! -x "$python" ]; then
  echo "privacy kit: {name}: blocked: the kit's Python is gone: $python; install the kit again, move the kit's hooks away and run kit install" >&2
  exit 1
fi
exec "$python" -I -m privacy_kit hook {name} -- "$@"
"""
NOT_A_REPO = "kit: not a Git repository: the kit's hooks live in a repository's hooks folder"
HOOKSPATH = "kit: core.hooksPath is set: Git would not run the kit's hooks; unset it, then run kit install again"
INSIDE = ("kit: this kit runs from inside the repository: its hooks would run the code being edited; "
          "install the kit outside the repository, from a fixed commit, and run that kit's install")
NOT_THIS_KIT = ("kit: the hooks' Python does not import this kit: run as the hooks run it, isolated, it finds another "
                "privacy_kit or none; install the kit into that Python, then run its kit install")
WORKTREES = "kit: git worktree list failed: the kit cannot tell whether it runs from inside the repository"


def git(*args, **more):
    done = subprocess.run(["git", *args], capture_output=True, text=True, **more)
    return done.stdout.rstrip("\n") if done.returncode == 0 else None


def hook_text(name, python):
    return TEXT.format(name=name, python=shlex.quote(python))


def folder():
    """The common hooks folder, which every worktree shares, or None outside a working tree."""
    if git("rev-parse", "--show-toplevel") is None:
        return None
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "hooks"


def taken(path):
    return os.path.lexists(path)  # a dangling link is a hook too


def hookspath_set():
    return git("config", "--get", "core.hooksPath") is not None  # any scope Git reads


def inside(root, common):
    """Whether this kit lives inside any worktree of the repository; None when Git cannot list them, which refuses too, never passes. In a
    submodule, or with its Git folder apart, the list names that folder and not the tree (decision 174): so the tree of now is asked first, and
    Git, from the kit's own folder, whether it stands in this same repository, with none of Git's own variables, since a GIT_DIR there, as a
    clone's post-checkout hook has it, answers for the repository of now."""
    package = Path(__file__).resolve().parent
    listed = git("worktree", "list", "--porcelain", "-z")
    if listed is None:
        return None
    its = git("-C", str(package), "-c", "safe.directory=*", "rev-parse", "--path-format=absolute", "--git-common-dir",
              env={key: value for key, value in os.environ.items() if not key.startswith("GIT_")})
    if its is not None and Path(its).resolve() == common.resolve():
        return True
    trees = [root.resolve()] + [Path(item[len("worktree "):]).resolve() for item in listed.split("\0") if item.startswith("worktree ")]
    return any(tree == package or tree in package.parents for tree in trees)


def imported(python):
    """The `privacy_kit/__init__.py` that this Python imports when run as the hooks run it, isolated, or None."""
    done = subprocess.run([python, "-I", "-c", "import privacy_kit; print(privacy_kit.__file__)"], capture_output=True, text=True)
    found = done.stdout.strip()
    return Path(found).resolve() if done.returncode == 0 and found else None


def install():
    """`kit install`: every refusal is checked before any write; a hook is created only if it does not exist."""
    hooks = folder()
    if hooks is None:
        print(NOT_A_REPO, file=sys.stderr)
        return CONFIG
    refusals = [f"kit: {name}: already exists: the kit never overwrites a hook; move it away, then run kit install again"
                for name in NAMES if taken(hooks / name)]
    refusals += [HOOKSPATH] if hookspath_set() else []
    where = inside(Path(git("rev-parse", "--show-toplevel")), hooks.parent)
    refusals += [WORKTREES] if where is None else [INSIDE] if where else []
    refusals += [NOT_THIS_KIT] if imported(sys.executable) != Path(__file__).resolve().parent / "__init__.py" else []
    if refusals:
        print("\n".join(refusals), file=sys.stderr)
        return CONFIG
    hooks.mkdir(exist_ok=True)
    for name in NAMES:
        try:
            handle = os.open(hooks / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)  # executable only once written
        except FileExistsError:  # it appeared after the check: still never overwritten, and nothing removed
            print(f"kit: {name}: appeared while installing: the kit never overwrites a hook", file=sys.stderr)
            return CONFIG
        try:
            with os.fdopen(handle, "wb") as written:  # bytes, as kit status compares them
                written.write(hook_text(name, sys.executable).encode())
        except OSError:
            print(f"kit: {name}: its write failed: the file is left with no execute bit, so Git does not run it; "
                  "move it away, then run kit install again", file=sys.stderr)
            return CONFIG
        os.chmod(hooks / name, 0o755)  # whatever the umask
        print(f"installed: {name}", flush=True)
    print(f"kit: {len(NAMES)} hooks installed; they run {sys.executable}")
    return 0


def recorded(path, name):
    """The Python a hook runs, when its bytes are exactly the kit's text for that Python; else None. Bytes,
    not text, since reading text turns a CRLF into a newline, and Git cannot run a hook whose first line
    ends in a carriage return."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    lines = data.split(b"\n")
    if len(lines) < 3 or not lines[2].startswith(b"python="):
        return None
    try:
        words = shlex.split(lines[2][len(b"python="):].decode())
    except (ValueError, UnicodeDecodeError):
        return None
    return words[0] if len(words) == 1 and data == hook_text(name, words[0]).encode() else None


def one(path, name):
    """A hook's state, and whether it is the kit's and would run."""
    if not taken(path):
        return "missing", False
    python = recorded(path, name)
    if python is None:
        return "not the kit's", False
    if not os.access(path, os.X_OK):
        return "the kit's, but not executable", False
    if not os.access(python, os.X_OK):
        return f"the kit's, but its Python is gone: {python}", False
    if imported(python) is None:
        return f"the kit's, but its Python does not import the kit: {python}", False
    return f"the kit's; it runs {python}", True


def status():
    """`kit status`: exit 0 only when the three hooks are the kit's and Git runs them."""
    hooks = folder()
    if hooks is None:
        print(NOT_A_REPO, file=sys.stderr)
        return CONFIG
    hookspath = hookspath_set()
    lines = ["core.hooksPath is set: Git does not run the hooks in this folder"] if hookspath else []
    active = 0
    for name in NAMES:
        line, ok = one(hooks / name, name)
        lines.append(f"{name}: {line}")
        active += ok and not hookspath
    lines.append(f"kit: the {len(NAMES)} hooks are active" if active == len(NAMES) else f"kit: {active} of {len(NAMES)} hooks active")
    print("\n".join(lines))
    return 0 if active == len(NAMES) else 1
