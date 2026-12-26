"""The exceptions list (PLAN.md, 2.7; decisions 13 and 43): the only way out of a false alarm
or of a review, other than `--no-verify`.

Each exception names one excerpt of one file, by its sha256, or, with the type `review`, one
whole file, by its bytes' sha256, which lifts only that file's review. Anything malformed is a
configuration error, before any search: in doubt, the gate blocks.
"""
import hashlib
import json
import re

from privacy_kit import lists
from privacy_kit.terms import TYPE as TERM

FILE = ".privacy-kit/exceptions.json"
KEYS = {"path", "type", "sha256", "reason"}
TWICE = object()  # an exception one of whose keys is given twice, of which JSON would keep the last in silence
SHA256 = re.compile("[0-9a-f]{64}")


class Malformed(Exception):
    pass


def plain(path):
    """A relative path with no `.` step and no doubled slash, so that a file is one however it is written; a `..` stays, since a link may
    stand before it."""
    return path if path.startswith("/") else "/".join(step for step in path.split("/") if step not in ("", ".")) or path


def load(data):
    """The list from its bytes (None: no list), each exception checked."""
    if data is None:
        return []
    try:
        items = json.loads(lists.text(data), object_pairs_hook=lambda pairs: dict(pairs) if len(dict(pairs)) == len(pairs) else TWICE)
    except (ValueError, RecursionError):
        raise Malformed("not JSON") from None
    if not isinstance(items, list):
        raise Malformed("not a list")
    for number, item in enumerate(items, 1):
        if item is TWICE:
            raise Malformed(f"exception {number}: a key given twice")
        if not isinstance(item, dict):
            raise Malformed(f"exception {number} is not an object")
        if set(item) != KEYS:
            raise Malformed(f"exception {number}: its keys must be exactly path, type, sha256 and reason")
        if not all(isinstance(value, str) and value for value in item.values()):
            raise Malformed(f"exception {number}: each value must be a non-empty string")
        if not SHA256.fullmatch(item["sha256"]):
            raise Malformed(f"exception {number}: its sha256 is not 64 lowercase hexadecimal digits")
        if item["type"] == TERM:  # a short term's hash breaks by dictionary: never committed (PLAN.md, 2.5; decision 69)
            raise Malformed(f"exception {number}: of the type private_term, which no exception lifts (PLAN.md, 2.5)")
    return items


def digest(data):
    return hashlib.sha256(data).hexdigest()


def index(exceptions):
    """The exceptions by what they name, (path, type, sha256), so that a hit's check never grows with the list's length
    (decision 69)."""
    return frozenset((plain(e["path"]), e["type"], e["sha256"]) for e in exceptions)


def excepted(named, path, kind, excerpt):
    """Whether an exception names this excerpt, of this type, in this file (its UTF-8 bytes); `named` is the list's index."""
    return (plain(path), kind, digest(excerpt.encode("utf-8", "surrogateescape"))) in named


def lifts_review(exceptions, path, read):
    """Whether a whole-file exception names this file's bytes; `read` gives them, only if one names its path."""
    wanted = {e["sha256"] for e in exceptions if plain(e["path"]) == plain(path) and e["type"] == "review"}
    return bool(wanted) and digest(read()) in wanted
