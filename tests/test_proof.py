"""The masked value's proof, run by the suite, so that the CI runs it (PLAN.md, 2.12)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def proof(*args):
    return subprocess.run([sys.executable, str(ROOT / "tools" / "masked_proof.py"), *args],
                          cwd=ROOT, capture_output=True, text=True)


def test_masked_proof_passes():
    done = proof()
    assert (done.returncode, done.stdout) == (0, "PASS\n")


def test_masked_proof_fails_when_the_control_cannot_leak(tmp_path):
    silent = tmp_path / "proof_silent.py"
    silent.write_text("def test_fails():\n    assert False\n")
    done = proof(str(silent))
    assert (done.returncode, done.stdout) == (1, "FAIL: the control run shows no leak, so the proof could not see one\n")
