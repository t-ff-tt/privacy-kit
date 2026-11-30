"""P5's R-06 and its class (P8's expectation, B; decision 102, (1)): a URL's password read to the last `@` of its authority,
which ends at the first `/`, `?` or `#`; an `@` in the query or the fragment never joins it; the rule linear in its hits
(PF6's class). Every URL is built at run time from its parts, so no URL with a password is written whole here.
"""
import random
import string
import time

from evaluation.masked import MaskedValue
from evaluation.runner import run
from privacy_kit import engine, rules

GROWTH, GATE = 8, 5.0  # PF6's, as tests/test_terms.py keeps them


def word(seed, size):
    g = random.Random(f"P8:{seed}")
    return "".join(g.choice(string.ascii_lowercase) for _ in range(size))


def url(password, host="localhost", tail="/db", user="admin", scheme="postgres"):
    return scheme + "://" + user + ":" + password + "@" + host + tail


def rule():
    """The URL rule as the kit builds its rules, a module's function, so that the None-check reaches it (decision 28)."""
    return next(detector for detector in rules.build(False) if detector.type == "url_credentials")


def spans(text):
    return [text[hit.start:hit.end] for hit in rule()(text, "content", "a.txt")]


def test_an_at_as_the_password_s_second_character_is_caught():  # UL1, R-06's own case: a host with no dot
    password = word("UL1a", 1) + "@" + word("UL1b", 8)
    text = MaskedValue("value", "url = " + url(password) + "\n").reveal().encode()
    assert run([[("app.txt", text)]]) == [
        {"outcome": "block", "findings": [{"types": ["url_credentials"], "place": "content", "file": 0, "line": 1}]}]


def test_the_password_s_span_holds_its_at():  # UL2
    password = word("UL2a", 3) + "@" + word("UL2b", 6)
    assert spans(url(password)) == [password]


def test_an_at_in_the_query_never_joins_the_password():  # UL3
    password = word("UL3", 8)
    assert spans(url(password, tail="?mail=" + word("UL3x", 4) + "@" + word("UL3y", 4) + ".test")) == [password]


def test_an_at_in_the_fragment_never_joins_the_password():  # UL4
    password = word("UL4", 8)
    assert spans(url(password, tail="#" + word("UL4x", 4) + "@" + word("UL4y", 4))) == [password]


def test_two_ats_in_the_password_and_a_port():  # UL5
    password = word("UL5a", 2) + "@" + word("UL5b", 2) + "@" + word("UL5c", 4)
    assert spans(url(password, tail=":5432/db")) == [password]


def costs(detector, text):
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        hits = detector(text, "content", "a.txt")
        best = min(best, time.perf_counter() - start)
    return best, len(hits)


def test_the_rule_is_linear_in_its_hits():  # UL6, PF6's class: a line of n and of 4n of its own hits, each with an @ inside
    unit = url(word("UL6a", 3) + "@" + word("UL6b", 5), tail="") + " "  # no path: a space alone ends each password
    n = (engine.SIZE_LIMIT - 4096) // len(unit) // 4
    detector = rule()
    small, large = costs(detector, unit * n), costs(detector, unit * 4 * n)
    assert (large[0] <= GATE, large[1], large[0] / small[0] <= GROWTH) == (True, 4 * n, True)


def test_an_at_after_a_space_never_joins_the_password():  # UL7: a URL with no @host, then a space and a text with an @
    text = ("see " + "https" + "://" + word("UL7u", 4) + ":" + word("UL7p", 8) + " and write to " + word("UL7a", 7) + "@"
            + word("UL7b", 7) + ".test\n")
    assert spans(text) == []
