"""Fails on purpose: run apart by tools/masked_proof.py, never by the suite (PLAN.md, 2.12).

Each test fails by a door that could print a planted value: a test's id, a frame's
arguments, a message, an assertion's introspection, and a crash of the kit, in its own
process, with the file's content as an argument. In the control run, KIT_PROOF_PLAIN=1,
the value is a plain str.
"""
import os

import pytest

from evaluation.masked import MaskedValue
from privacy_kit.cli import main
from privacy_kit.findings import Hit

REVEALED = os.environ["KIT_PROOF_VALUE"]  # what a test builds its files from
VALUE = REVEALED if os.environ.get("KIT_PROOF_PLAIN") == "1" else MaskedValue("canary", REVEALED)


@pytest.mark.parametrize("value", [VALUE])
def test_id(value):
    assert value is None


def check(value):
    raise AssertionError("a helper frame failed")


def test_frame_arguments():
    check(VALUE)


def test_message():
    assert False, f"failed on {VALUE}"


def test_introspection():
    assert REVEALED == "something else"


def crashing_detector(text, *_):
    """A hit that the kit cannot group, its type a list: the kit crashes in its own process, in the
    function that holds the content as a plain str argument. A detector that raised would not do:
    it runs in the engine's child, which sends its file to review and shows no traceback (P2)."""
    if "\n" in text:  # the content, not the path
        return [Hit(0, 3, ["canary"])]
    return []


def test_crash_with_the_content(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "a.txt").write_text(f"key {REVEALED}\n")
    main(["scan", "a.txt"], detectors=[crashing_detector])
