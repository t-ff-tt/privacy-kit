"""The masked value's proof (PLAN.md, 2.12; decision 9).

Runs a test file that fails on purpose twice, apart, with the project's own pytest
configuration and with -v -rA: a control run, where the planted value is a plain str,
whose output must carry the value, or the proof could not see a leak; and the real run,
with the masked value, whose output must not carry it. Prints only PASS, or FAIL and
why: never the value, nor the runs' output.
Usage: python tools/masked_proof.py [test_file]
"""
import os
import secrets
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = "KITCANARY-"


def run(test_file, value, plain):
    env = {**os.environ, "KIT_PROOF_VALUE": value, "KIT_PROOF_PLAIN": "1" if plain else "0"}
    done = subprocess.run([sys.executable, "-m", "pytest", "-c", str(ROOT / "pyproject.toml"), "--rootdir", str(ROOT),
                           "-p", "no:cacheprovider", "-v", "-rA", str(test_file)],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def verdict(test_file):
    value = PREFIX + secrets.token_hex(6)
    control_code, control = run(test_file, value, plain=True)
    masked_code, masked = run(test_file, value, plain=False)
    if (control_code, masked_code) != (1, 1):
        return f"FAIL: a run did not end in failed tests (exits {control_code} and {masked_code})"
    if value not in control:
        return "FAIL: the control run shows no leak, so the proof could not see one"
    if value[len(PREFIX):] in masked:
        return "FAIL: the masked run's output carries the planted value"
    return "PASS"


if __name__ == "__main__":
    result = verdict(sys.argv[1] if len(sys.argv) > 1 else ROOT / "tests" / "proof" / "proof_fails_on_purpose.py")
    print(result)
    sys.exit(result != "PASS")
