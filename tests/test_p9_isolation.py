"""R's isolation, byte for byte, in evaluation/ (PLAN.md, 4.1; decision 16, its note of 2026-11-22; decision 115; P9's
expectation, D6): the sandbox's profile, its wrapper and its watcher, by the sha256 PLAN.md, 4.1 records, and the four probes
with their expected outputs, by the planning folder's SHA256SUMS, each held by the launcher's table; the probes run before the
reserve's run, outside the suite. The name the code before lacks is reached at the call, by `caught`.
"""
import importlib
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent


def test_r_s_isolation_is_in_evaluation_byte_for_byte():  # IS1
    launch = lambda: importlib.import_module("evaluation.launch")
    assert caught((ModuleNotFoundError, AttributeError), lambda: (len(launch().R), launch().isolation(ROOT))) == (8, {})
