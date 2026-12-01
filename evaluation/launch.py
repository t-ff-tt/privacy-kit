"""The launcher of P9's single run (PLAN.md, 4.1; decision 16, its note of 2026-11-22; P9's expectation, D5): R's profile,
byte for byte, around the whole of evaluation/blind.py, by `sandbox-exec -f evaluation/reserve-sandbox.sb -D RESERVE=<the
reserve's real path>`, so that the run has no network and no write into the reserve's folder; a new temporary folder as its
`TMPDIR`, removed after it, unlisted, whatever its end; an environment by an allow-list, so that no variable of the session,
its token among them, reaches code nobody has read; the child's standard output and error into two files of the result's
folder, never on the screen. Prints its exit code and the child's last line, a class with no value; passes the child's exit
code through. `--sandbox` is the sandbox's command, `sandbox-exec` unless a test gives its own.
Before the new folder (decision 121): the three paths resolved, so that the child, in another folder, reads the same ones; the
result's folder an existing, empty folder outside the denied one; R's table checked. The launcher's own signals (a hang-up, a
termination) end the child's group and remove the folder; the removal is checked. A usage error exits 4; a child ended by a
signal is said so, exit 128 and its number; the child's last line is printed only in one of the script's own forms.
Usage: python -I -B evaluation/launch.py --reserve FOLDER --gitleaks BINARY --out FOLDER --kit-sha SHA256 --harness-sha SHA256
       [--python PYTHON] [--sandbox COMMAND] [--tmp-parent FOLDER]"""
import argparse
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = HERE / "reserve-sandbox.sb"
BLIND = HERE / "blind.py"
ALLOWED = ("PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL")  # and TMPDIR, the new folder (the preparation's item P14)
R = {"reserve-sandbox.sb": "8dbe6233d6505926e0b137ca1ea3c98bca66c5d80d231ec98ca037373274c413",
     "sandbox_check.sh": "f5c3515c14f3d435f3dd64093cfb3246d0f75d36c2e103398820011f38ab46b1",
     "sandbox_watch.py": "c85df8da1f8b1550e2239b9671b1b8da2fec9d7ea6ac05f6d10cb6653dbb3fd5",
     "probes/passes.py": "16316191fbc1c6994f55438955278b59d1f0b34dc271eafc63d4bf344528a832",
     "probes/main_write_net.py": "5bb08d3f59d7de3a6fa8a1c10c1d2d0b74d956ca770c8f8036b59760a731c367",
     "probes/raises.py": "189e922609e5743b449075575f6fce4f8995be304f61de0e9061dbb070ff16c9",
     "probes/children_and_tmpdir.py": "a60c97ec8700b9e4895022c03c13539a5a6b50d93b2635877d4f3ecaf5868da6",
     "probes/EXPECTED.txt": "7db0e7160085c7e291e138addce59b38f2a17b18c94760909239b77ea9fd822e"}
# R's isolation in evaluation/, byte for byte: the profile, its wrapper and its watcher by PLAN.md, 4.1's sha256, the probes
# and their expected outputs by the planning folder's SHA256SUMS (decision 16, its note of 2026-11-22; decision 115)


def isolation(root):
    """Each file of R's isolation under root's evaluation/ whose sha256 is not R's: {name: its sha256, or None if missing}."""
    folder = Path(root) / "evaluation"
    got = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() if (folder / name).is_file() else None for name in R}
    return {name: sha for name, sha in got.items() if sha != R[name]}


USAGE = 4
LINES = re.compile(r"blind: (?:done|not frozen: [a-z' ]+|usage: [a-z' ]+|stop: [A-Za-z0-9_ :']+; counted: (?:yes|no))")


class Parser(argparse.ArgumentParser):
    """argparse with the expectation's code for a usage error, 4, never 2, a stop's (R2)."""

    def error(self, message):
        self.print_usage(sys.stderr)
        sys.exit(USAGE)


def refused(out, tmp_parent, denied):
    """Why the result's folder or the temporary parent cannot serve (R1), or None."""
    if not os.path.isdir(out):
        return "the result's folder is missing"
    if os.listdir(out):
        return "the result's folder is not empty"
    for path in (out, tmp_parent):
        if path == denied or path.startswith(denied + os.sep):
            return "a folder under the denied one"
    return None


def interrupted(number, frame):
    raise SystemExit(128 + number)


def main(argv=None):
    parser = Parser(prog="launch")
    for flag in ("--reserve", "--gitleaks", "--out", "--kit-sha", "--harness-sha"):
        parser.add_argument(flag, required=True)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--sandbox", default="sandbox-exec")
    parser.add_argument("--tmp-parent", default=tempfile.gettempdir())
    args = parser.parse_args(argv)
    reserve = os.path.realpath(args.reserve)
    out, gitleaks, python, tmp_parent = (os.path.realpath(p) for p in (args.out, args.gitleaks, args.python, args.tmp_parent))
    changed = isolation(HERE.parent)
    if changed:
        print(f"launch: not R's isolation: {', '.join(sorted(changed))}")
        return 3
    why = refused(out, tmp_parent, reserve)
    if why:
        print(f"launch: {why}")
        return USAGE
    before = {s: signal.signal(s, interrupted) for s in (signal.SIGTERM, signal.SIGHUP)}
    tmp = tempfile.mkdtemp(prefix="blind-run.", dir=tmp_parent)
    env = {key: os.environ[key] for key in ALLOWED if key in os.environ}
    env["TMPDIR"] = tmp + "/"
    command = [args.sandbox, "-f", str(PROFILE), "-D", f"RESERVE={reserve}", python, "-I", "-B", str(BLIND),
               "--reserve", reserve, "--gitleaks", gitleaks, "--out", out, "--kit-sha", args.kit_sha,
               "--harness-sha", args.harness_sha]
    child, code = None, None
    try:
        with open(Path(out, "blind.stdout"), "wb") as stdout, open(Path(out, "blind.stderr"), "wb") as stderr:
            try:
                child = subprocess.Popen(command, cwd=tmp, env=env, stdout=stdout, stderr=stderr, start_new_session=True)
            except OSError:
                print("launch: the sandbox's command cannot start")
                return USAGE
            code = child.wait()
    finally:
        if child is not None and child.poll() is None:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                child.kill()
            child.wait()
        for s, handler in before.items():
            signal.signal(s, handler)
        shutil.rmtree(tmp, ignore_errors=True)
        if os.path.lexists(tmp):  # a folder the child left unwritable: its permissions given back, then once more
            for folder, _, _ in os.walk(tmp):
                os.chmod(folder, 0o700)
            shutil.rmtree(tmp, ignore_errors=True)
    if os.path.lexists(tmp):
        print("launch: tmp left")
        return 5
    lines = Path(out, "blind.stdout").read_bytes().decode("utf-8", "replace").splitlines()
    shown = "no line" if not lines else lines[-1] if LINES.fullmatch(lines[-1]) else "another line"
    if code < 0:
        print(f"launch: signal {-code}; {shown}")
        return 128 - code
    print(f"launch: exit {code}; {shown}")
    return code


if __name__ == "__main__":
    sys.exit(main())
