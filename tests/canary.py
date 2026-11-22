"""The detector that lives only in the tests (PLAN.md, 3, P0; decision 24).

It proves the chain end to end, from a file to the exit code, and never goes into the
kit. Its values are of a test type that holds no real data: a prefix and 12
hexadecimal digits, built at run time from a seed, each carried in a masked value.
"""
import random
import re

from evaluation.masked import MaskedValue
from privacy_kit.findings import Hit


def detector(kind, prefix):
    pattern = re.compile(re.escape(prefix) + "[0-9a-f]{12}")
    return lambda text: [Hit(m.start(), m.end(), kind) for m in pattern.finditer(text)]


CANARY = detector("canary", "KITCANARY-")
MARKER = detector("marker", "KITMARKER-")


def seeded(seed=2026):
    return random.Random(seed)


def plant(rng, kind="canary", prefix="KITCANARY-"):
    return MaskedValue(kind, prefix + "".join(rng.choice("0123456789abcdef") for _ in range(12)))
