"""The exceptions list (PLAN.md, 2.7; decisions 13 and 43): the only way out of a false alarm
or of a review, other than `--no-verify`.

Each exception names one excerpt of one file, by its sha256, or, with the type `review`, one
whole file, by its bytes' sha256, which lifts only that file's review. Anything malformed is a
configuration error, before any search: in doubt, the gate blocks.
"""
import hashlib
import json
import re

FILE = ".privacy-kit/exceptions.json"
KEYS = {"path", "type", "sha256", "reason"}
SHA256 = re.compile("[0-9a-f]{64}")


class Malformed(Exception):
    pass


def load(data):
    """The list from its bytes (None: no list), each exception checked."""
    if data is None:
        return []
    try:
        items = json.loads(data)
    except (ValueError, RecursionError):
        raise Malformed("not JSON") from None
    if not isinstance(items, list):
        raise Malformed("not a list")
    for number, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise Malformed(f"exception {number} is not an object")
        if set(item) != KEYS:
            raise Malformed(f"exception {number}: its keys must be exactly path, type, sha256 and reason")
        if not all(isinstance(value, str) and value for value in item.values()):
            raise Malformed(f"exception {number}: each value must be a non-empty string")
        if not SHA256.fullmatch(item["sha256"]):
            raise Malformed(f"exception {number}: its sha256 is not 64 lowercase hexadecimal digits")
    return items


def digest(data):
    return hashlib.sha256(data).hexdigest()


def excepted(exceptions, path, kind, excerpt):
    """Whether an exception names this excerpt, of this type, in this file (its UTF-8 bytes)."""
    wanted = digest(excerpt.encode("utf-8", "surrogateescape"))
    return any(e["path"] == path and e["type"] == kind and e["sha256"] == wanted for e in exceptions)


def lifts_review(exceptions, path, read):
    """Whether a whole-file exception names this file's bytes; `read` gives them, only if one names its path."""
    wanted = {e["sha256"] for e in exceptions if e["path"] == path and e["type"] == "review"}
    return bool(wanted) and digest(read()) in wanted
