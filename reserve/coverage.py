"""The blind reserve's coverage (PLAN.md, 4.1): prints PASS or FAIL only.

PASS when, in each branch of the context word, every rule has 10 cases
that must block (a finding with the rule's type), 5 that must pass and 5
near misses; the review cases are at least 5; and every place appears in a
finding of a case that must block. A long minified line is a line longer
than LONG characters.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import reserve  # noqa: E402

LONG = 1000
BRANCHES = ("without_word", "with_word")
RULE_TYPES = (
    ("private_key", ("private_key",)),
    ("token", ("token",)),
    ("password_assignment", ("password_assignment",)),
    ("url_credentials", ("url_credentials",)),
    ("env_file", ("env_file",)),
    ("cpf", ("cpf",)),
    ("cnpj_numeric", ("cnpj_numeric",)),
    ("cnpj_alphanumeric", ("cnpj_alphanumeric",)),
    ("bare_11_digits", ("cpf", "phone")),
    ("phone", ("phone",)),
    ("email", ("email",)),
    ("home_path", ("home_path",)),
    ("identity", ("identity",)),
    ("private_term", ("private_term",)),
)
KINDS = (
    ("code", (".py", ".js", ".ts", ".sh")),
    ("configuration", (".yaml", ".yml", ".toml", ".ini", ".conf", ".properties")),
    ("csv", (".csv", ".tsv")),
    ("json", (".json",)),
    ("markdown", (".md",)),
)
PLACES = ("code", "configuration", "csv", "json", "markdown", "long_line",
          "path", "message", "trailer", "author", "committer", "tagger",
          "tag_message")
NEED = (10, 5, 5)
REVIEW_NEED = 5


def kind_of(path):
    for name, exts in KINDS:
        for e in exts:
            if path.endswith(e) and not path.endswith(".min.js"):
                return name
    return None


def place_tags(case, finding):
    tags = set()
    place = finding["place"]
    if place != "content":
        tags.add(place)
        return tags
    path = finding["path"]
    k = kind_of(path)
    if k:
        tags.add(k)
    for f in case["files"]:
        if f["path"] == path:
            lines = f["data"].split(b"\n")
            n = finding["line"]
            if 1 <= n <= len(lines) and len(lines[n - 1]) > LONG:
                tags.add("long_line")
    return tags


def deficits():
    types = dict(RULE_TYPES)
    counts = {b: {r: [0, 0, 0] for r in types} for b in BRANCHES}
    review = {b: 0 for b in BRANCHES}
    places = {b: set() for b in BRANCHES}
    for cid in reserve.cases():
        case = reserve.build(cid)
        rule = case["rule"]
        for b in BRANCHES:
            o = case["expected"][b]
            if o["outcome"] == "review":
                review[b] += 1
            if rule not in types:
                continue
            if case["near_miss"]:
                counts[b][rule][2] += 1
                continue
            if o["outcome"] == "block":
                if any(set(f["types"]) & set(types[rule]) for f in o["findings"]):
                    counts[b][rule][0] += 1
                for f in o["findings"]:
                    places[b] |= place_tags(case, f)
            elif o["outcome"] == "pass":
                counts[b][rule][1] += 1
    out = []
    for b in BRANCHES:
        for r in types:
            for got, need in zip(counts[b][r], NEED):
                if got < need:
                    out.append((b, r))
        if review[b] < REVIEW_NEED:
            out.append((b, "review"))
        for p in PLACES:
            if p not in places[b]:
                out.append((b, p))
    return out


def main():
    try:
        ok = not deficits()
    except Exception:
        ok = False
    print("PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
