"""The engine's limits, measured (PLAN.md, 2.3; decision 8; the expectation of P2).

Runs `kit commit` as a process, from its start to its end, in a temporary repository: on a
commit of 10 files and one of 1,000, made of the kit's own files, and on the trap alone; and, on
the kit's own files, the largest against the size limit and the slowest search, in this process,
against the time limit; and a dense file, just under the size limit, its every line a formatted CPF, a formatted phone and an
address, which must end blocked, not in review, within the 1,000 files' limit (P5; P2's reviewer, R-04). Each against the
limit 2.3 said beforehand; exits 1 past any. The detectors are the kit's rules, from P4, and the tests' stall, which the trap
file is built for. With
--python, it also times the pre-commit hook as the hooks run it, `<python> -I -m privacy_kit hook
pre-commit`, on the small commit, against that commit's limit, since a hook's start is part of every
commit; the hook must pass (P3's expectation; P2's reviewer, R-08 c). Prints only times, counts and
exit codes.
Usage: python tools/timing.py [--small] [--limits TEN THOUSAND TRAP] [--python PYTHON]
"""
import argparse
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests"), str(ROOT)]

from canary import STALL, trap  # noqa: E402
from evaluation import digits  # noqa: E402
from privacy_kit.cli import RULES  # noqa: E402
from privacy_kit.engine import SIZE_LIMIT, TIMEOUT, decode  # noqa: E402

DETECTORS = (*RULES, STALL)
SKIP = {".git", ".venv", "__pycache__", ".pytest_cache", ".claude", ".DS_Store"}
RUN = ("import sys; sys.path[:0] = {paths!r}; from timing import DETECTORS; "  # one list of detectors, for every measure
       "from privacy_kit.cli import main; sys.exit(main(['commit'], detectors=list(DETECTORS)))")


def own_files():
    """The kit's own files, by path, outside the folders that are not the kit's."""
    return sorted(path for path in ROOT.rglob("*") if path.is_file() and not any(
        part in SKIP or part.endswith(".egg-info") for part in path.relative_to(ROOT).parts))


def staged(folder, files):
    """A new repository in the folder, with these (name, bytes) staged."""
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", folder], check=True)
    for name, data in files:
        (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
        (Path(folder) / name).write_bytes(data)
    subprocess.run(["git", "-C", folder, "add", "-A"], check=True)


def hook_time(python, files):
    """The pre-commit hook run by this Python, as the hooks run it, on these files staged: its seconds, its
    exit code, and whether the kit ran, by a line of the kit's own on its output (P3's reviewer, R-05)."""
    with tempfile.TemporaryDirectory() as folder:
        staged(folder, files)
        start = time.monotonic()
        done = subprocess.run([python, "-I", "-m", "privacy_kit", "hook", "pre-commit", "--"], cwd=folder, capture_output=True)
        seconds = time.monotonic() - start
        said = (done.stdout + done.stderr).decode(errors="replace").splitlines()
        return seconds, done.returncode, any(line.startswith(("privacy kit: pre-commit: ", "kit: ")) for line in said)


def commit_time(files):
    """`kit commit` on these (name, bytes), staged in a new repository: its seconds, its exit code
    and its summary line, which says how many files it read."""
    with tempfile.TemporaryDirectory() as folder:
        staged(folder, files)
        code = RUN.format(paths=[str(ROOT / "src"), str(ROOT / "tests"), str(ROOT), str(ROOT / "tools")])
        start = time.monotonic()
        done = subprocess.run([sys.executable, "-c", code], cwd=folder, capture_output=True)
        return time.monotonic() - start, done.returncode, done.stdout.decode().splitlines()[-1:]


def dense(lines):
    """A file whose every line holds a formatted CPF, a formatted phone and an address, from a seed, by the generators'
    check digits, never the kit's; printed by none of the measures."""
    rng, made = random.Random("dense"), []
    for _ in range(lines):
        base = "".join(rng.choice("0123456789") for _ in range(9))
        cpf = base + digits.cpf_digits(base)
        number = "9" + "".join(rng.choice("0123456789") for _ in range(8))
        name = "".join(rng.choice("dglmnrv") + rng.choice("aeiou") for _ in range(3))
        made.append(f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]} ({rng.choice(digits.DDDS)}) {number[:5]}-{number[5:]} "
                    f"{name}.{name[::-1]}" + "@" + f"{name}.com.br")
    return ("\n".join(made) + "\n").encode()


def verdict(label, value, limit, unit, note=""):
    within = value <= limit
    shown, cap = (f"{value:.3f} s", f"{limit:g} s") if unit == "s" else (f"{value} bytes", f"{limit} bytes")
    return within, f"{label}: {shown}{note}; limit {cap}: " + ("within" if within else "past its limit")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="timing")
    parser.add_argument("--small", action="store_true", help="2 and 5 files, for the tool's own tests")
    parser.add_argument("--limits", nargs=3, type=float, default=(1.0, 10.0, 5.0), metavar=("TEN", "THOUSAND", "TRAP"))
    parser.add_argument("--python", help="also time the pre-commit hook run by this Python, as the hooks run it")
    args = parser.parse_args(argv)
    few, many = (2, 5) if args.small else (10, 1000)
    files = [(path.relative_to(ROOT).as_posix(), path.read_bytes()) for path in own_files()]
    results = []
    for count, limit, files_in in ((few, args.limits[0], files[:few]), (many, args.limits[1], [
            (f"n{n:04d}/{files[n % len(files)][0]}", files[n % len(files)][1] + f"\n{n}\n".encode()) for n in range(many)])):
        seconds, code, last = commit_time(files_in)
        read_all = last == [f"kit: clean: {count} files"]  # every file read, none in review, none blocked
        within, line = verdict(f"a commit of {count} files", seconds, limit, "s", f", exit {code}")
        results.append((within and read_all, line if read_all else line + "; not every file read clean"))
    seconds, code, last = commit_time([("trap.txt", trap().encode())])
    within, line = verdict("the trap", seconds, args.limits[2], "s", f", exit {code}")
    results.append((within and code == 3, line if code == 3 else line + "; not in review"))
    results.append(verdict("the largest file", max(len(data) for _, data in files), SIZE_LIMIT, "bytes", f", of {len(files)}"))
    slowest = 0.0
    for path, data in files:
        text = decode(data)
        if text is not None:
            start = time.monotonic()
            for detect in DETECTORS:
                detect(text, "content", path)
            slowest = max(slowest, time.monotonic() - start)
    results.append(verdict("the slowest search", slowest, TIMEOUT, "s", ", in this process"))
    seconds, code, last = commit_time([("dense.txt", dense(100 if args.small else 17_000))])
    blocked = last[0].removeprefix("kit: blocked: ").removesuffix(" findings") if last and "review" not in last[0] else ""
    within, line = verdict("a dense file", seconds, args.limits[1], "s", f", exit {code}, {blocked or 'not'} findings")
    results.append((within and code == 1 and blocked.isdigit(), line if code == 1 and blocked.isdigit() else line + "; not blocked, or in review"))
    if args.python:
        seconds, code, ran = hook_time(args.python, files[:few])
        within, line = verdict("the installed hook", seconds, args.limits[0], "s", f", exit {code}")
        results.append((within and code == 0 and ran, line + ("; the hook did not pass" if code else "" if ran else "; it did not run the kit")))
    within = sum(ok for ok, _ in results)
    kit = ", ".join(detector.type for detector in DETECTORS if detector is not STALL)
    print("\n".join([f"detectors: the kit's rules ({kit}), and the tests' stall for the trap"]
                    + [line for _, line in results] + [f"timing: {len(results)} measures; within their limits: {within}"]))
    return 0 if within == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
