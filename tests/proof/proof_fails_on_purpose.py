"""Fails on purpose: run apart by tools/masked_proof.py, never by the suite (PLAN.md, 2.12).

Each test fails by a door that could print a planted value: a test's id, a frame's
arguments, a message, an assertion's introspection, and a crash with the file's
content as an argument. In the control run, KIT_PROOF_PLAIN=1, the value is a plain str.
"""
import os

import pytest

from evaluation.masked import MaskedValue
from privacy_kit.cli import main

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


def crashing_detector(text):
    if "\n" in text:  # the content, not the path
        raise RuntimeError("a detector crashed")
    return []


def test_crash_with_the_content(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "a.txt").write_text(f"key {REVEALED}\n")
    main(["scan", "a.txt"], detectors=[crashing_detector])
