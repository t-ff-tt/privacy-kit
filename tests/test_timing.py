"""The timing tool (PLAN.md, 2.3; the expectation of P2, T1 and T2, and of P3, T3 and T4), on its small setting."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import timing  # noqa: E402
from venvs import make_venv  # noqa: E402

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


def test_timing_times_a_hook_by_its_python(tmp_path, capsys):  # T3, the expectation of P3
    python = make_venv(tmp_path / "venv")
    code = timing.main(["--small", "--python", str(python)])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)) == (0, LABELS[:-1] + ["the installed hook", "timing"])
    assert (", exit 0;" in out[-2], out[-2].endswith("within"), out[-1]) == (True, True, "timing: 6 measures; within their limits: 6")


def test_timing_fails_a_hook_that_fails(tmp_path, capsys):  # T4: a kit's line on its output, so only its exit fails it
    blocks = tmp_path / "blocks"
    blocks.write_text("#!/bin/sh\necho 'privacy kit: pre-commit: blocked' >&2\nexit 1\n")
    blocks.chmod(0o755)
    code = timing.main(["--small", "--python", str(blocks)])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)[-2], out[-2].endswith("; the hook did not pass")) == (1, "the installed hook", True)
    assert out[-1] == "timing: 6 measures; within their limits: 5"


def test_timing_fails_a_program_that_is_not_the_kit(capsys):  # T5, R-05
    code = timing.main(["--small", "--python", shutil.which("true")])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)[-2], out[-2].endswith("; it did not run the kit")) == (1, "the installed hook", True)
    assert out[-1] == "timing: 6 measures; within their limits: 5"


def test_timing_runs_the_kits_rules(capsys):  # T6, the expectation of P4
    code = timing.main(["--small"])
    out = capsys.readouterr().out.splitlines()
    assert (code, out[0], out[-1]) == (0, "detectors: the kit's rules (private_key, token, password_assignment, url_credentials, env_file), "
                                          "and the tests' stall for the trap", "timing: 5 measures; within their limits: 5")
