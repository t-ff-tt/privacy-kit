"""The timing tool (PLAN.md, 2.3; the expectation of P2, T1 and T2), on its small setting."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import timing  # noqa: E402

LABELS = ["detectors", "a commit of 2 files", "a commit of 5 files", "the trap", "the largest file", "the slowest search",
          "timing"]


def labels(out):
    return [line.split(":")[0] for line in out]


def test_timing_passes_within_its_limits(capsys):  # T1
    code = timing.main(["--small"])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out), [line.endswith("within") for line in out[1:6]]) == (0, LABELS, [True] * 5)
    assert out[-1] == "timing: 5 measures; within their limits: 5"


def test_timing_fails_past_a_limit(capsys):  # T2
    code = timing.main(["--small", "--limits", "0", "0", "0"])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out), [line.endswith("past its limit") for line in out[1:4]]) == (1, LABELS, [True] * 3)
    assert out[-1] == "timing: 5 measures; within their limits: 2"
