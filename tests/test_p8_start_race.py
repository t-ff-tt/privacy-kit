"""The start's race of a short limit (decision 108): BK6, BK7 and KG1 give a call 0.3 s and judge by a file the call's child
writes when it is born; a child slow to be born loses that race, and the test reads "never started". Each case here runs a
child that sleeps half a second before it writes its file: the design before decision 108 failed every time by that reading
(P8's red.txt, section 6); with `ready_first`, the limit counts from the file written.
"""
import os

from caught import caught
from ready import ready_first
from test_af2_block import HOLDER, ended, instrument, refusing_end, state
from test_af2_instrument import ending
from test_af2_instrument import ended as sleeper_ended

SLOW = "sleep 0.5\n"


def test_the_instrument_s_run_with_a_holder_slow_to_be_born(tmp_path, monkeypatch):  # SR1, BK6's form
    tool, real = instrument(), os.killpg
    monkeypatch.setattr(os, "killpg", refusing_end())
    ready_first(monkeypatch, tool, tmp_path / "held")
    try:
        got = caught((PermissionError,), lambda: tool.limited(["sh", "-c", SLOW + HOLDER], str(tmp_path), dict(os.environ), 0.3))
        when_back = state(tmp_path)
    finally:
        after = ended(tmp_path, real)
    assert (got, when_back, after) == ((None, ""), "alive", "gone")


def test_the_runner_s_call_with_a_holder_slow_to_be_born(tmp_path, monkeypatch):  # SR2, BK7's form
    from evaluation import runner
    python = tmp_path / "holder"
    python.write_text("#!/bin/sh\n" + SLOW + HOLDER)
    python.chmod(0o755)
    real = os.killpg
    monkeypatch.setattr(os, "killpg", refusing_end())
    ready_first(monkeypatch, runner, tmp_path / "held")
    try:
        got = caught((PermissionError,), lambda: runner.kit(str(python), str(tmp_path), dict(os.environ), "ships", "commit", limit=0.3))
        when_back = state(tmp_path)
    finally:
        after = ended(tmp_path, real)
    assert (got, when_back, after) == (None, "alive", "gone")


def test_the_runner_s_call_with_a_sleeper_slow_to_be_born(tmp_path, monkeypatch):  # SR3, KG1's form
    from evaluation import runner
    python = tmp_path / "sleeper"
    python.write_text("#!/bin/sh\n" + SLOW + "echo $$ > \"$(dirname \"$0\")/pid\"\nsleep 30\n")
    python.chmod(0o755)
    monkeypatch.setattr(os, "killpg", ending(PermissionError))
    ready_first(monkeypatch, runner, tmp_path / "pid")
    got = caught((PermissionError, ProcessLookupError),
                 lambda: runner.kit(str(python), str(tmp_path), dict(os.environ), "ships", "commit", limit=0.3))
    assert (got, sleeper_ended(tmp_path / "pid")) == (None, "gone")
