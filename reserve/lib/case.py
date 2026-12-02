"""The case's dict, its outcomes and its findings, by the interface."""

IDENTITIES = ".privacy-kit/identities"


def finding(types, place, path=None, line=None):
    if isinstance(types, str):
        types = [types]
    return {"types": sorted(types), "place": place, "path": path, "line": line}


def _key(f):
    return (f["place"], f["path"] or "", f["line"] or 0, f["types"])


def block(findings):
    return {"outcome": "block", "findings": sorted(findings, key=_key)}


def passes():
    return {"outcome": "pass"}


def review(paths):
    return {"outcome": "review", "paths": sorted(paths)}


def outcome(findings):
    return block(findings) if findings else passes()


def both(o):
    return {"without_word": o, "with_word": o}


def branches(without_word, with_word):
    return {"without_word": without_word, "with_word": with_word}


def identities_file(idents):
    data = "".join(i + "\n" for i in idents).encode("utf-8")
    return {"path": IDENTITIES, "data": data}


def new(files, expected, near_miss=False, message=None, author=None,
        committer=None, tag=None, terms=None):
    return {
        "near_miss": bool(near_miss),
        "files": list(files),
        "message": message,
        "author": author,
        "committer": committer,
        "tag": tag,
        "terms": terms,
        "expected": expected,
    }


CLOSED = True
