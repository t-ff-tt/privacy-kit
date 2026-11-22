"""The `kit` command (PLAN.md, 2.4).

P0 has one mode, `kit scan <path>...`, which reads the named files as they are on disk;
the modes of 2.6 come in their steps. The kit's rules come in P4 to P6, and a run with
no rule is a configuration error, never a clean result.
"""
import argparse
import sys

from privacy_kit import __version__
from privacy_kit.findings import BLOCKED, CONFIG, REVIEW, Finding, content_findings, outcome, redact_path

RULES = ()  # the kit's detectors, from P4 on


def read(path):
    """The file's text, or None and the reason it goes to review."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError:
        return None, "unreadable"
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError:
        return None, "not valid UTF-8"  # until P2, which answers the rest of doubt 13


def scan(path, detectors):
    """One file's output lines, its number of findings, and 1 if it went to review."""
    hits = [hit for detect in detectors for hit in detect(path)]
    shown = redact_path(path, hits)
    found = [Finding("path", shown, None, tuple(sorted({hit.type for hit in hits})))] if hits else []
    text, why = read(path)
    if text is None:
        return [str(f) for f in found] + [f"{shown}: review: {why}"], len(found), 1
    found += content_findings(shown, text, [hit for detect in detectors for hit in detect(text)])
    return [str(f) for f in found], len(found), 0


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def main(argv=None, detectors=None):
    """The `kit` command. The tests pass detectors of their own, which never go into the kit."""
    parser = argparse.ArgumentParser(prog="kit", description="Blocks secrets and personal data before they reach a repository.")
    parser.add_argument("--version", action="version", version=f"kit {__version__}")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("scan", help="check the named files, as they are on disk").add_argument("paths", nargs="+", metavar="path")
    args = parser.parse_args(argv)
    detectors = RULES if detectors is None else detectors
    if not detectors:
        print("kit: no rule to check with: a run with no rule is never clean", file=sys.stderr)
        return CONFIG
    lines, findings, reviews = [], 0, 0
    for path in args.paths:
        out, found, review = scan(path, detectors)
        lines, findings, reviews = lines + out, findings + found, reviews + review
    code = outcome(findings, reviews)
    if code == BLOCKED:
        last = f"blocked: {plural(findings, 'finding')}" + (f"; {plural(reviews, 'file')} in review" if reviews else "")
    elif code == REVIEW:
        last = f"review: {plural(reviews, 'file')}"
    else:
        last = f"clean: {plural(len(args.paths), 'file')}"
    print("\n".join(lines + [f"kit: {last}"]))
    return code
