"""The engine's limits, measured (PLAN.md, 2.3; decision 8; the expectation of P2).

Runs `kit commit` as a process, from its start to its end, in a temporary repository: on a
commit of 10 files and one of 1,000, made of the kit's own files, and on the trap alone; and, on
the kit's own files, the largest against the size limit and the slowest search, in this process,
against the time limit; and a dense file, just under the size limit, its every line a formatted CPF, a formatted phone and an
address, which must end blocked, not in review, within the 1,000 files' limit (P5; P2's reviewer, R-04). Each against the
limit 2.3 said beforehand; exits 1 past any. The detectors are the kit's rules, from P4, the private terms' rule with a fake
list of 25 terms built at run time (P6), and the tests' stall, which the trap file is built for; every kit and hook it runs gets
`--terms` and that list, and a home folder of its own that holds the same list, so that no run reads the owner's (the
expectation of P6). Each repository it makes holds an identities list of its own identity, which the commit mode reads. With
--python, it also times the pre-commit hook as the hooks run it, `<python> -I -m privacy_kit hook
pre-commit`, on the small commit, against that commit's limit, since a hook's start is part of every
commit; the hook must pass (P3's expectation; P2's reviewer, R-08 c). Prints only times, counts and
exit codes. From P7, a generated history of 1,000 commits (20 with --small), made by `git fast-import` from the kit's own files,
each commit after the first changing five of them, read by `kit repository` within the history's limit (2.3: 60 s), clean, its
summary counting every commit; from P12, the same history again with a co-author in every message, as whoever commits with an agent
writes one (decision 173), against the same limit; and, with --python, a whole `git commit` of the small commit's files, its hooks
installed by that Python's `kit install` and its message with a co-author, within the small commit's limit (decision 180). From
P13a, with --python too, a whole `git push` through the same hooks, to a bare repository on this disk, of the last 10 commits of
the history with a co-author in every message: to a branch that the remote has, and as a new branch, whose other 990 the remote has
too; each against a limit the owner set before any measure (decision 173, (4)), 3 s and 5 s. With --files, what is read is another
repository's own files, so that two versions of the kit are timed over the same ones, clean for both (P14).
Usage: python tools/timing.py [--small] [--limits TEN THOUSAND TRAP] [--history-limit SECONDS] [--push-limits KNOWN NEW] [--python PYTHON] [--files REPOSITORY]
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
from privacy_kit import cli, terms  # noqa: E402
from privacy_kit.engine import SIZE_LIMIT, TIMEOUT, decode  # noqa: E402

RUN = ("import sys; sys.path[:0] = {paths!r}; from timing import detectors; "  # one list of detectors, for every measure
       "from privacy_kit.cli import main; sys.exit(main(['--terms', {listing!r}, 'commit'], detectors=list(detectors())))")
HISTORY_RUN = ("import sys; sys.path[:0] = {paths!r}; from timing import detectors; "
               "from privacy_kit.cli import main; sys.exit(main(['--terms', {listing!r}, 'repository'], detectors=list(detectors())))")
NAME, EMAIL = "Kit Timing", "timing@example.com"
CO_AUTHOR = f"Co-authored-by: {NAME} <{EMAIL}>"
CONSONANTS = "bcdfghjklmnpqrstvwxz"


def detectors():
    """The kit's rules and the tests' stall, built when called, never at the import (P5's report: the None-check)."""
    return (*cli.RULES, STALL)


def fake_terms():
    """25 terms of consonants, from a seed, which no file of the kit holds: the list every run of this tool reads."""
    rng = random.Random("timing-terms")
    return "".join("".join(rng.choice(CONSONANTS) for _ in range(9)) + "\n" for _ in range(25))


def environment(folder):
    """A home folder of its own, holding the fake list at the default path, and the identity of the repositories made."""
    home = Path(folder) / "home"
    (home / ".config" / "privacy-kit").mkdir(parents=True, exist_ok=True)
    (home / ".config" / "privacy-kit" / "private-terms.txt").write_text(fake_terms())
    return {**os.environ, "HOME": str(home), "GIT_AUTHOR_NAME": NAME, "GIT_AUTHOR_EMAIL": EMAIL,
            "GIT_COMMITTER_NAME": NAME, "GIT_COMMITTER_EMAIL": EMAIL, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


LIFTED = ("docs/usage.md",)  # GitHub's own public address, which the page tells whoever merges in the browser to list, passes there by this repository's exceptions list, which no tool reads (decision 70)


def own_files(root=ROOT):
    """The kit's own files, by path, from the one source the mutants' copy takes too (the expectation of P6, F11), which
    leaves out the repository's own `.privacy-kit`, and the file that passes by an exception alone, since a measure has no list of them (P14); or another repository's."""
    from mutants import own_files as kit_files
    return sorted(root / name for name in kit_files(root) if root != ROOT or name not in LIFTED)


def staged(folder, files):
    """A new repository in the folder, its identities list committed, with these (name, bytes) staged; the environment its
    runs take, and the fake terms list's path."""
    from repos import listed  # the tests' one way to build a repository with an identities list (the expectation of P6, F11)
    env, repo = environment(folder), str(Path(folder) / "repo")
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", repo], check=True, env=env)
    listed(Path(repo), f"{NAME} <{EMAIL}>")
    folder = repo
    for name, data in files:
        (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
        (Path(folder) / name).write_bytes(data)
    subprocess.run(["git", "-C", folder, "add", "-A"], check=True, env=env)
    return folder, env, str(Path(env["HOME"]) / ".config" / "privacy-kit" / "private-terms.txt")


def hook_time(python, files):
    """The pre-commit hook run by this Python, as the hooks run it, on these files staged: its seconds, its
    exit code, and whether the kit ran, by a line of the kit's own on its output (P3's reviewer, R-05)."""
    with tempfile.TemporaryDirectory() as folder:
        folder, env, listing = staged(folder, files)
        start = time.monotonic()
        done = subprocess.run([python, "-I", "-m", "privacy_kit", "--terms", listing, "hook", "pre-commit", "--"], cwd=folder,
                              env=env, capture_output=True)
        seconds = time.monotonic() - start
        said = (done.stdout + done.stderr).decode(errors="replace").splitlines()
        return seconds, done.returncode, any(line.startswith(("privacy kit: pre-commit: ", "kit: ")) for line in said)


def whole_commit_time(python, files):
    """A whole `git commit` of these files, the kit's hooks installed by this Python's `kit install` and a co-author in its message: its
    seconds, its exit code, and whether both hooks ran the kit and passed, by the kit's own two lines. Each hook runs once before, untimed:
    macOS checks a file the first time it runs, and a repository's hooks are written once, not at each commit."""
    with tempfile.TemporaryDirectory() as folder:
        folder, env, _ = staged(folder, files)
        subprocess.run([python, "-I", "-m", "privacy_kit", "install"], cwd=folder, env=env, capture_output=True)
        hooks, message = Path(folder) / ".git" / "hooks", Path(env["HOME"]) / "message"
        message.write_text("a commit\n")
        for hook, *given in (("pre-commit",), ("commit-msg", str(message))):
            if (hooks / hook).is_file():
                subprocess.run([str(hooks / hook), *given], cwd=folder, env=env, capture_output=True)
        start = time.monotonic()
        done = subprocess.run(["git", "commit", "-q", "-m", "a commit", "-m", CO_AUTHOR], cwd=folder, env=env, capture_output=True)
        seconds = time.monotonic() - start
        said = done.stderr.decode(errors="replace").splitlines()
        return seconds, done.returncode, [f"kit: clean: {len(files)} files", "kit: clean: the message"] == [line for line in said if line.startswith("kit: clean: ")]


def push_times(python, files, commits, own):
    """A whole `git push` of the last `own` commits of a history of `commits`, the rest already on the remote, a bare repository on this
    disk, through the hooks of this Python's `kit install`: to the branch that the remote has, then as a new branch of it; of each its
    seconds, its exit code and the kit's own summary line. The hook runs once before, untimed, as in a whole commit."""
    with tempfile.TemporaryDirectory() as folder:
        env, repo, remote = environment(folder), str(Path(folder) / "repo"), str(Path(folder) / "remote.git")
        run = lambda *args, at=repo: subprocess.run(["git", "-C", at, *args], env=env, capture_output=True, text=True)
        generated(repo, env, files, commits, co_author=True)
        subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", "--bare", remote], check=True, env=env)
        run("remote", "add", "origin", remote)
        run("push", "-q", "origin", f"main~{own}:refs/heads/main")
        subprocess.run([python, "-I", "-m", "privacy_kit", "install"], cwd=repo, env=env, capture_output=True)
        hook, made = Path(repo) / ".git" / "hooks" / "pre-push", []
        if hook.is_file():
            subprocess.run([str(hook), "origin", remote], cwd=repo, env=env, input=b"", capture_output=True)
        for branch in ("main", "new"):
            start = time.monotonic()
            done = run("push", "-q", "origin", f"main:refs/heads/{branch}")
            seconds = time.monotonic() - start
            made.append((seconds, done.returncode, [line for line in (done.stdout + done.stderr).splitlines() if line.startswith("kit: clean: ")]))
            run("update-ref", "refs/heads/main", run("rev-parse", f"main~{own}").stdout.strip(), at=remote)  # as it was, for the next
        return made


def named_kit(python):
    """Whether the kit that this Python runs holds the modules of this repository's, the one that the times name (P11, E)."""
    from measured import same_kit
    folder = subprocess.run([python, "-I", "-c", "import privacy_kit; print(privacy_kit.__path__[0])"], capture_output=True, text=True).stdout.strip()
    return bool(folder) and same_kit(folder, ROOT / "src" / "privacy_kit")


def commit_time(files):
    """`kit commit` on these (name, bytes), staged in a new repository: its seconds, its exit code
    and its summary line, which says how many files it read."""
    with tempfile.TemporaryDirectory() as folder:
        folder, env, listing = staged(folder, files)
        code = RUN.format(paths=[str(ROOT / "src"), str(ROOT / "tests"), str(ROOT), str(ROOT / "tools")], listing=listing)
        start = time.monotonic()
        done = subprocess.run([sys.executable, "-c", code], cwd=folder, env=env, capture_output=True)
        return time.monotonic() - start, done.returncode, done.stdout.decode().splitlines()[-1:]


def generated(repo, env, files, commits, co_author=False):
    """A repository of `commits` commits made by `git fast-import`: the first holds the kit's own files and an identities list of
    this tool's identity, and each next one changes five of them; every message with a co-author, or none."""
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", repo], check=True, env=env)
    who = f"author {NAME} <{EMAIL}> 1700000000 +0000\ncommitter {NAME} <{EMAIL}> 1700000000 +0000\n".encode()
    listing = f"{NAME} <{EMAIL}>\n".encode()
    stream, ending = [], f"\n{CO_AUTHOR}\n" if co_author else ""
    for n in range(commits):
        message = f"commit {n}\n{ending}".encode()
        stream.append(b"commit refs/heads/main\nmark :%d\n" % (n + 1) + who + b"data %d\n" % len(message) + message)
        changed = [(".privacy-kit/identities", listing)] + files if n == 0 else [
            (files[(5 * n + j) % len(files)][0], files[(5 * n + j) % len(files)][1] + f"\n{n}\n".encode()) for j in range(5)]
        if n:
            stream.append(b"from :%d\n" % n)
        for name, data in changed:
            stream.append(f"M 100644 inline {name}\ndata {len(data)}\n".encode() + data + b"\n")
    subprocess.run(["git", "-C", repo, "fast-import", "--quiet"], input=b"".join(stream), check=True, env=env)
    subprocess.run(["git", "-C", repo, "read-tree", "main"], check=True, env=env)  # the lists are read from the index


def history_time(files, commits, co_author=False):
    """`kit repository` on a generated history: its seconds, its exit code and its summary line."""
    with tempfile.TemporaryDirectory() as folder:
        env, repo = environment(folder), str(Path(folder) / "repo")
        generated(repo, env, files, commits, co_author)
        listing_path = str(Path(env["HOME"]) / ".config" / "privacy-kit" / "private-terms.txt")
        code = HISTORY_RUN.format(paths=[str(ROOT / "src"), str(ROOT / "tests"), str(ROOT), str(ROOT / "tools")], listing=listing_path)
        start = time.monotonic()
        done = subprocess.run([sys.executable, "-c", code], cwd=repo, env=env, capture_output=True)
        return time.monotonic() - start, done.returncode, done.stdout.decode().splitlines()[-1:]


def history_summary(files, commits):
    """The summary `kit repository` gives the generated history when it reads it whole and clean (the reviewer's R-16):
    every commit; the first commit's files and the identities list, then five a commit, each content new; no tag; one name."""
    return f"kit: clean: {commits} commits, {len(files) + 1 + 5 * (commits - 1)} files, 0 tags, 1 name"


def read_whole(last, files, commits):
    """Whether the history's run ended with that summary, whole (decision 79)."""
    return bool(last) and last[0] == history_summary(files, commits)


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
    parser.add_argument("--history-limit", type=float, default=60.0, metavar="SECONDS",
                        help="the generated history's limit (2.3)")
    parser.add_argument("--push-limits", nargs=2, type=float, default=(3.0, 5.0), metavar=("KNOWN", "NEW"),
                        help="a push's limits, to a branch that the remote has and as a new one (decision 173)")
    parser.add_argument("--python", help="also time the pre-commit hook run by this Python, as the hooks run it")
    parser.add_argument("--files", type=Path, default=ROOT, metavar="REPOSITORY", help="read this repository's own files, in the place of the kit's")
    args = parser.parse_args(argv)
    few, many = (2, 5) if args.small else (10, 1000)
    files = [(path.relative_to(args.files).as_posix(), path.read_bytes()) for path in (own_files() if args.files == ROOT else own_files(args.files))]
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
    slowest, searching = 0.0, (*detectors(), terms.PrivateTerms(terms.parse(fake_terms().encode())))
    for path, data in files:
        text = decode(data)
        if text is not None:
            start = time.monotonic()
            for detect in searching:
                detect(text, "content", path)
            slowest = max(slowest, time.monotonic() - start)
    results.append(verdict("the slowest search", slowest, TIMEOUT, "s", ", in this process"))
    seconds, code, last = commit_time([("dense.txt", dense(100 if args.small else 17_000))])
    blocked = last[0].removeprefix("kit: blocked: ").removesuffix(" findings") if last and "review" not in last[0] else ""
    within, line = verdict("a dense file", seconds, args.limits[1], "s", f", exit {code}, {blocked or 'not'} findings")
    results.append((within and code == 1 and blocked.isdigit(), line if code == 1 and blocked.isdigit() else line + "; not blocked, or in review"))
    commits = 20 if args.small else 1000
    for co_author, more in ((False, ""), (True, ", a co-author in each")):
        seconds, code, last = history_time(files, commits, co_author)
        read_all = read_whole(last, files, commits)  # every commit and every content read, clean
        within, line = verdict(f"a history of {commits} commits{more}", seconds, args.history_limit, "s", f", exit {code}")
        results.append((within and read_all, line if read_all else line + "; not every commit read clean"))
    if args.python:
        for label, what, timed in (("the installed hook", "hook", hook_time), (f"a whole git commit of {few} files", "commit", whole_commit_time)):
            seconds, code, ran = timed(args.python, files[:few])
            within, line = verdict(label, seconds, args.limits[0], "s", f", exit {code}")
            why = f"; the {what} did not pass" if code else "; it did not run the kit" if not ran else "" if named_kit(args.python) else "; its kit is not the one named above"
            results.append((within and not why, line + why))
        own = 2 if args.small else 10
        for label, limit, (seconds, code, last) in zip(("a push to a branch the remote has", "a push of a new branch"), args.push_limits,
                                                       push_times(args.python, files, commits, own)):
            read = last[0].removeprefix("kit: clean: ").split(",")[0] if last else "nothing"
            within, line = verdict(f"{label}, {own} commits of {commits}", seconds, limit, "s", f", exit {code}, {read} read")
            why = "; the push did not pass" if code else "; it did not run the kit" if not last else ""
            results.append((within and not why, line + why))
    within = sum(ok for ok, _ in results)
    kit = ", ".join(detector.type for detector in detectors() if detector is not STALL)
    print("\n".join([f"detectors: the kit's rules ({kit}), the private terms with 25 fake terms, and the tests' stall for the trap"]
                    + [line for _, line in results] + [f"timing: {len(results)} measures; within their limits: {within}"]))
    return 0 if within == len(results) else 1


if __name__ == "__main__":
    import measured  # beside this script
    print(measured.line(ROOT), flush=True)  # the kit its times are of, first (P11's expectation, E)
    sys.exit(main())
