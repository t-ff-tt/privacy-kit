"""The launcher of P9's single run (PLAN.md, 4.1; decision 16, its note of 2026-11-22; P9's expectation, D5): R's profile,
byte for byte, around the whole of evaluation/blind.py, by `sandbox-exec -f evaluation/reserve-sandbox.sb -D RESERVE=<the
reserve's real path>`, so that the run has no network and no write into the reserve's folder; a new temporary folder as its
`TMPDIR`, removed after it, unlisted, whatever its end; an environment by an allow-list, so that no variable of the session,
its token among them, reaches code nobody has read; the child's standard output and error into two files of the result's
folder, never on the screen. Prints its exit code and the child's last line, a class with no value; passes the child's exit
code through. `--sandbox` is the sandbox's command, `sandbox-exec` unless a test gives its own.
Usage: python -I -B evaluation/launch.py --reserve FOLDER --gitleaks BINARY --out FOLDER --kit-sha SHA256 --harness-sha SHA256
       [--python PYTHON] [--deny FOLDER] [--sandbox COMMAND] [--tmp-parent FOLDER]"""
import argparse
import hashlib
import os
import shutil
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


def main(argv=None):
    parser = argparse.ArgumentParser(prog="launch")
    for flag in ("--reserve", "--gitleaks", "--out", "--kit-sha", "--harness-sha"):
        parser.add_argument(flag, required=True)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--deny", help="the folder the profile denies writes into; the reserve's, unless a rehearsal's")
    parser.add_argument("--sandbox", default="sandbox-exec")
    parser.add_argument("--tmp-parent", default=tempfile.gettempdir())
    args = parser.parse_args(argv)
    reserve = os.path.realpath(args.reserve)
    deny = os.path.realpath(args.deny or args.reserve)
    out = Path(args.out)
    tmp = tempfile.mkdtemp(prefix="blind-run.", dir=args.tmp_parent)
    env = {key: os.environ[key] for key in ALLOWED if key in os.environ}
    env["TMPDIR"] = tmp + "/"
    command = [args.sandbox, "-f", str(PROFILE), "-D", f"RESERVE={deny}", args.python, "-I", "-B", str(BLIND),
               "--reserve", reserve, "--gitleaks", args.gitleaks, "--out", str(out), "--kit-sha", args.kit_sha,
               "--harness-sha", args.harness_sha]
    try:
        with open(out / "blind.stdout", "wb") as stdout, open(out / "blind.stderr", "wb") as stderr:
            code = subprocess.run(command, cwd=tmp, env=env, stdout=stdout, stderr=stderr).returncode
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    lines = (out / "blind.stdout").read_bytes().decode("utf-8", "replace").splitlines()
    print(f"launch: exit {code}; {lines[-1] if lines else 'no line'}")
    return code


if __name__ == "__main__":
    sys.exit(main())
