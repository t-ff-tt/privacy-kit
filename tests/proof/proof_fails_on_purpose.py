"""Fails on purpose: run apart by tools/masked_proof.py, never by the suite (PLAN.md, 2.12).

Each test fails by a door that could print a planted value: a test's id, a frame's
arguments, a message, an assertion's introspection, and a crash of the kit, in its own
process, with the file's content as an argument. In the control run, KIT_PROOF_PLAIN=1,
the value is a plain str. Since P6, `main()` ends any crash with one fixed line and no
traceback (decision 69), so the crash's door is a kit function called outside it, as a test
or a tool calls one.
"""
import os

import pytest

from evaluation.masked import MaskedValue
from privacy_kit.findings import Hit, content_findings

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


def test_crash_with_the_content():
    """A hit that the kit cannot group, its type a list: the kit's grouping crashes in its own process, in the function
    that holds the content as a plain str argument, called outside main(), whose root handler would end the crash with
    its fixed line (decision 69)."""
    content_findings("a.txt", f"key {REVEALED}\n", [Hit(0, 3, ["canary"])])
