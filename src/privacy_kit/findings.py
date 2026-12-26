"""The finding and the exit codes (PLAN.md, 2.4; decision 9, and its note of 2026-11-22).

A finding names a place, the path as shown, a line and the set of its types, never a
value: all the hits on one line of one place make one finding (the reserve agent's
doubt 14), and a path is shown with each hit in it replaced by [<types>].
"""
import bisect
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

CLEAN, BLOCKED, USAGE, REVIEW, CONFIG = 0, 1, 2, 3, 4


@dataclass(frozen=True)
class Hit:
    """What a detector returns: where in the text, and of which type."""
    start: int
    end: int
    type: str


@dataclass(frozen=True)
class Finding:
    place: str               # "path" or "content"
    path: str                # as shown, never the raw path
    line: int | None         # None for the path
    types: tuple[str, ...]

    def __str__(self):
        where = f"{self.path}: in the path" if self.line is None else f"{self.path}:{self.line}"
        return f"{where}: {', '.join(self.types)}"


def line_starts(text):
    """Where each line starts, computed once per text (P2's reviewer, R-04): lines count from 1, split at \\n only,
    as Git counts them."""
    return [0, *(m.end() for m in re.finditer("\n", text))]


class Lines:
    """A text's lines, their starts computed once: the one place that says which line holds a position, for the findings,
    the context word and the corpus tool (P2's reviewer, R-04; P5's reviewer, R-01)."""

    def __init__(self, text):
        self.text, self.starts = text, line_starts(text)

    def number(self, at):
        """The number of the line that holds `at`, from 1, by bisection over the starts."""
        return bisect.bisect_right(self.starts, at)

    def span(self, at):
        """Where the line that holds `at` starts and ends, its \\n left out."""
        n = self.number(at)
        return self.starts[n - 1], self.starts[n] - 1 if n < len(self.starts) else len(self.text)


def content_findings(shown, text, hits):
    lines = Lines(text)
    grouped: dict[tuple[int], set[str]] = {}
    for hit in hits:
        grouped.setdefault((lines.number(hit.start),), set()).add(hit.type)  # the key of one finding: its line
    return [Finding("content", shown, key[0], tuple(sorted(types))) for key, types in sorted(grouped.items())]


def whole(path, hit):
    """Where a hit's value starts and ends in the path as shown, its own span kept for the exceptions: an address's letters outside ASCII, which
    its rule leaves out, and the marks that combine with its last letter, with the rest of a home folder's name after them."""
    start, end, marks = hit.start, hit.end, unicodedata.combining
    while hit.type == "email" and start and (path[start - 1].isalnum() or marks(path[start - 1]) or path[start - 1] in "._%+-"):
        start -= 1
    while end < len(path) and (marks(path[end]) or hit.type == "home_path" and (path[end].isalnum() or path[end] in "_.@+-")):
        end += 1
    return start, end, hit.type


def redact_path(path, hits):
    """The path with each hit replaced by [<types>], overlapping hits merged into one."""
    spans: list[Any] = []
    for start, end, kind in sorted(whole(path, hit) for hit in hits):
        if spans and start < spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], end)
            spans[-1][2].add(kind)
        else:
            spans.append([start, end, {kind}])
    shown, at = "", 0
    for start, end, types in spans:
        shown += path[at:start] + "[" + ", ".join(sorted(types)) + "]"
        at = end
    return shown + path[at:]


def show(path):
    """The path as printed (the expectation of P2): each control, format, line or paragraph
    separator, and each byte that was not valid UTF-8, escaped, and a backslash doubled, so that
    no path prints a line of its own, nor reads as another path's escape."""
    shown = []
    for ch in path:
        code = ord(ch)
        if ch == "\\":
            shown.append("\\\\")
        elif 0xDC80 <= code <= 0xDCFF:  # a byte that was not valid UTF-8, kept by surrogateescape
            shown.append(f"\\x{code - 0xDC00:02x}")
        elif unicodedata.category(ch) in ("Cc", "Cf", "Zl", "Zp", "Cs"):
            shown.append(f"\\x{code:02x}" if code < 0x100 else f"\\u{code:04x}" if code < 0x10000 else f"\\U{code:08x}")
        else:
            shown.append(ch)
    return "".join(shown)


def outcome(findings, reviews):
    """A finding wins over review (the reserve agent's doubt 13)."""
    if findings:
        return BLOCKED
    if reviews:
        return REVIEW
    return CLEAN
