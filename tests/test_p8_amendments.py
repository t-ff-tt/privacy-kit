"""Decision 107: an amendment of an expectation carries no time, its commit holding it; `tools/amendments.py` finds "amended at"
with a time in the expectations from P8 on, the older ones on a short list, as decision 88 forbids a form by the form. The
names the code before lacks are reached at the call, by `caught`.
"""
import importlib
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent


def tool():
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    return importlib.import_module("amendments")


def timed(text):
    return caught((ModuleNotFoundError, AttributeError), lambda: tool().timed(text))


def test_an_amendment_with_a_time_is_found():  # AD1
    assert (timed("one\n*amended at 20:31, before the red: two*\n"), timed("*Amended at 9:05, at the green*\n")) == ([2], [1])


def test_an_amendment_with_its_phase_and_commit_is_not():  # AD2
    assert (timed("*amended before the red, in 41aa5c2: two*\n"), timed("*Answered on 2026-11-29, at 20:12, by `date`*\n")) == ([], [])


def test_the_expectations_from_p8_on_hold_no_timed_amendment():  # AD3
    assert caught((ModuleNotFoundError, AttributeError), lambda: tool().offenders(ROOT)) == []
