"""The detector that lives only in the tests (PLAN.md, 3, P0; decision 24).

It proves the chain end to end, from a file to the exit code, and never goes into the
kit. Its values are of a test type that holds no real data: a prefix and 12
hexadecimal digits, built at run time from a seed, each carried in a masked value.
"""
import os
import random
import re
import signal
import sys
import time

from evaluation.masked import MaskedValue
from privacy_kit.findings import Hit


class Detector:
    """Each match of its pattern is a hit of its kind. A class, not a closure, so that the engine's
    child, a fresh Python started by spawn, receives it by pickle (the expectation of P2)."""

    def __init__(self, kind, pattern):
        self.kind, self.pattern = kind, re.compile(pattern)

    def __call__(self, text, *_):  # the place and the file's path, from P4, unused
        return [Hit(m.start(), m.end(), self.kind) for m in self.pattern.finditer(text)]


def detector(kind, prefix):
    return Detector(kind, re.escape(prefix) + "[0-9a-f]{12}")


CANARY = detector("canary", "KITCANARY-")
MARKER = detector("marker", "KITMARKER-")


def seeded(seed=2026):
    return random.Random(seed)


def plant(rng, kind="canary", prefix="KITCANARY-"):
    return MaskedValue(kind, prefix + "".join(rng.choice("0123456789abcdef") for _ in range(12)))


# P2's detectors (the expectation of P2): a value with a slash in it, a prefix with a letter outside
# ASCII, and nested quantifiers that stall only on the trap's shape, the classic catastrophic
# backtracking; and two that misbehave, only on their own marker.
SLASHED = Detector("slashed", "KITSLASH-[0-9a-f]{4}/[0-9a-f]{4}")
ACCENT = detector("accent", "KITÇ-")
STALL = Detector("stall", "KITSTALL-(x+x+)+y")


def trap():
    """The trap file's text: STALL's prefix and a run of x's with no y after it."""
    return "KITSTALL-" + "x" * 64 + "z\n"


def raises(text, *_):
    if "KITRAISE" in text:
        raise ValueError(text)  # a message that holds the text, which the kit must never show
    return []


def dies(text, *_):
    if "KITDIE" in text:
        os._exit(3)
    return []


def slashed(rng):
    hexes = "".join(rng.choice("0123456789abcdef") for _ in range(8))
    return MaskedValue("slashed", f"KITSLASH-{hexes[:4]}/{hexes[4:]}")


def exits(text, *_):
    if "KITEXIT" in text:
        raise SystemExit(text)  # a BaseException, whose code Python prints as it ends the process
    return []


def prints(text, *_):
    if "KITPRINT" in text:
        print(text, flush=True)  # flushed, so that a child whose output is not muted shows it before it ends (AF2, G13)
        print(text, file=sys.stderr, flush=True)
    return []


class SlowStart(Detector):
    """A detector that takes 0.6 s to reach the child, longer than a lowered time limit."""

    def __setstate__(self, state):
        time.sleep(0.6)
        self.__dict__.update(state)



class Marks:
    """A detector that leaves a file of its own when it searches, so that a test tells whether a search happened (AF's CF7). A
    class, so that the engine's child receives it by pickle; it finds nothing."""
    type = "marks"

    def __init__(self, path):
        self.path = path

    def __call__(self, text, *_):
        with open(self.path, "a"):
            pass
        return []


def ended():
    raise SystemExit(1)


class Unborn:
    """A detector that no child can receive: its unpickling, in the child alone, ends it before it is ready (P11's MP12)."""
    type = "unborn"

    def __call__(self, text, *_):
        return [Hit(0, 1, self.type)]

    def __reduce__(self):
        return ended, ()


class Held:
    """A detector whose one hit says that the child that runs it holds a Ctrl-C back (P13b's D4)."""
    type = "held"

    def __call__(self, text, *_):
        return [Hit(0, 1, self.type)] if signal.SIGINT in signal.pthread_sigmask(signal.SIG_BLOCK, []) else []
