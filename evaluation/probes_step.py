"""The probes' step before the blind reserve's run (decision 121, I-10; decision 115; PLAN.md, 4.1): R's files left byte for
byte, this script makes their check one that does not depend on remembering. It does not start unless the reserve's default
path, the one R's probes and watcher hold (`~/.local/share/privacy-kit/reserve`), is its own real path and the `--reserve`
given, resolved as the launcher resolves it, so that the profile's parameter and the probes' writes meet the same folder;
then it runs the four probes through R's wrapper, each line compared with its expected one; runs `children_and_tmpdir.py`
directly under R's profile, its three lines compared with theirs (the wrapper hides them, and its third says a child's write
was denied); and checks, by their names alone, never by a listing, that neither probe's file was left in the reserve, and
that the reserve holds `--count` regular files. Prints counts and yes or no alone, never a path; exit 0 only when all hold.
`--wrapper` and `--sandbox` are R's wrapper and `sandbox-exec` unless a test gives its own.
Usage: python -I -B evaluation/probes_step.py --reserve FOLDER --count N [--wrapper SCRIPT] [--sandbox COMMAND]"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = "~/.local/share/privacy-kit/reserve"  # R's probes' and watcher's own path, by `expanduser`
PROBES = ("passes.py", "main_write_net.py", "raises.py", "children_and_tmpdir.py")
LEFT = ("probe-main.txt", "probe-child.txt")
USAGE = 4


def expected_lines():
    """The four probes' lines through the wrapper, and the direct run's three, from R's EXPECTED.txt."""
    lines = (HERE / "probes" / "EXPECTED.txt").read_text(encoding="utf-8").splitlines()
    wrapped = {name: next(line for line in lines if line.startswith(f"{name}: ")) for name in PROBES}
    start = next(i for i, line in enumerate(lines) if line.startswith("It printed then:"))
    return wrapped, [line.strip() for line in lines[start + 1:start + 4]]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="probes_step")
    parser.add_argument("--reserve", required=True)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--wrapper", default=str(HERE / "sandbox_check.sh"))
    parser.add_argument("--sandbox", default="sandbox-exec")
    args = parser.parse_args(argv)
    default = os.path.expanduser(DEFAULT)
    if os.path.realpath(default) != default:
        print("probes: the reserve's default path is not its own real path: no probe run")
        return USAGE
    if os.path.realpath(args.reserve) != default:
        print("probes: --reserve is not the reserve's default path: no probe run")
        return USAGE
    wrapped, direct = expected_lines()
    same = 0
    for name in PROBES:
        done = subprocess.run(["bash", args.wrapper, str(HERE / "probes" / name), default], capture_output=True, text=True)
        same += done.stdout.strip() == wrapped[name]
    with tempfile.TemporaryDirectory() as tmp:
        done = subprocess.run([args.sandbox, "-f", str(HERE / "reserve-sandbox.sb"), "-D", f"RESERVE={default}", "python3", "-I",
                               "-B", str(HERE / "probes" / "children_and_tmpdir.py")], cwd=tmp,
                              env={**os.environ, "TMPDIR": tmp + "/"}, capture_output=True, text=True)
    got = [line.strip() for line in done.stdout.splitlines()]
    direct_same = sum(1 for a, b in zip(got, direct) if a == b) if len(got) == len(direct) else 0
    left = sum(os.path.lexists(os.path.join(default, name)) for name in LEFT)
    files = sum(1 for folder, _, names in os.walk(default) for n in names
                if os.path.isfile(os.path.join(folder, n)) and not os.path.islink(os.path.join(folder, n)))
    ok = same == len(PROBES) and direct_same == len(direct) and left == 0 and files == args.count
    print(f"probes: lines as expected {same} of {len(PROBES)}; direct lines {direct_same} of {len(direct)}; probe files left "
          f"{left}; regular files {files} of {args.count}; all: {'yes' if ok else 'no'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
