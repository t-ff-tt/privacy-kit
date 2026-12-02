"""The blind reserve's self-check (PLAN.md, 4.1): prints PASS or FAIL only.

It builds every case and checks it against the interface; checks that two
separate processes build the same bytes; compares each case's expected
result with the generator's own checks, in the strict and the loose
reading (lib/scan.py), so that every expected finding is there in both and
nothing else is; and checks that no file of this folder holds what those
checks block.
"""

import hashlib
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import reserve  # noqa: E402
from lib import digits as D  # noqa: E402
from lib import scan  # noqa: E402
from lib.case import IDENTITIES  # noqa: E402

TYPES = {"private_key", "token", "password_assignment", "url_credentials",
         "env_file", "cpf", "cnpj_numeric", "cnpj_alphanumeric", "phone",
         "email", "home_path", "identity", "private_term"}
WITH_PATH = {"content", "path"}
WITH_LINE = {"content", "message", "trailer", "tag_message"}
PLACES = WITH_PATH | WITH_LINE | {"author", "committer", "tagger"}
BARE_RULES = {"bare_11_digits", "cnpj_numeric", "cnpj_alphanumeric"}
IDENT_RE = re.compile(r"^[^<>\n]+ <[^<>\s]+>$")
SAFE = set(b"bdgkpvzaeiou \n") | set(range(0, 9)) | set(range(14, 32))


def canonical(c):
    parts = [c["id"], c["rule"], repr(c["near_miss"])]
    for f in c["files"]:
        parts += [f["path"], hashlib.sha256(f["data"]).hexdigest()]
    parts += [repr(c["message"]), repr(c["author"]), repr(c["committer"]),
              json.dumps(c["tag"], sort_keys=True), repr(c["terms"]),
              json.dumps(c["expected"], sort_keys=True)]
    return ("\x1f".join(parts) + "\x1e").encode("utf-8")


def digest_all():
    h = hashlib.sha256()
    for cid in reserve.cases():
        h.update(canonical(reserve.build(cid)))
    return h.hexdigest()


def _outcome_problems(o, paths):
    p = []
    if not isinstance(o, dict) or "outcome" not in o:
        return ["outcome"]
    kind = o["outcome"]
    if kind == "pass":
        if set(o) != {"outcome"}:
            p.append("pass keys")
    elif kind == "review":
        if set(o) != {"outcome", "paths"} or not o["paths"]:
            p.append("review keys")
        elif o["paths"] != sorted(o["paths"]) or not set(o["paths"]) <= paths:
            p.append("review paths")
    elif kind == "block":
        if set(o) != {"outcome", "findings"} or not o["findings"]:
            p.append("block keys")
            return p
        for f in o["findings"]:
            if not isinstance(f, dict) or set(f) != {"types", "place", "path", "line"}:
                p.append("finding keys")
                continue
            t = f["types"]
            if not t or t != sorted(t) or not set(t) <= TYPES:
                p.append("finding types")
            if len(t) == 2 and t != ["cpf", "phone"] or len(t) > 2:
                p.append("finding two types")
            pl = f["place"]
            if pl not in PLACES:
                p.append("finding place")
                continue
            if (pl in WITH_PATH) != isinstance(f["path"], str):
                p.append("finding path")
            if pl in WITH_PATH and f["path"] not in paths:
                p.append("finding path unknown")
            if (pl in WITH_LINE) != (isinstance(f["line"], int) and not isinstance(f["line"], bool)):
                p.append("finding line")
            if pl == "trailer" and t != ["identity"]:
                p.append("trailer type")
    else:
        p.append("outcome kind")
    return p


def interface_problems(cid, c):
    p = []
    if list(c) != list(reserve.KEYS):
        return ["keys"]
    if c["id"] != cid or c["rule"] not in reserve.RULES:
        p.append("id or rule")
    if not isinstance(c["near_miss"], bool):
        p.append("near_miss")
    files = c["files"]
    if not isinstance(files, list) or not files:
        return p + ["files"]
    paths = set()
    for f in files:
        if not isinstance(f, dict) or set(f) != {"path", "data"}:
            p.append("file keys")
            continue
        path = f["path"]
        if (not isinstance(path, str) or path.startswith("/") or "\\" in path
                or "" in path.split("/") or ".." in path.split("/")):
            p.append("file path")
        if not isinstance(f["data"], bytes):
            p.append("file data")
        if path in paths:
            p.append("file path twice")
        paths.add(path)
    if paths & {".privacy-kit/config.toml", ".privacy-kit/exceptions.json"}:
        p.append("config or exceptions")
    for k in ("message",):
        if c[k] is not None and not isinstance(c[k], str):
            p.append(k)
    for k in ("author", "committer"):
        if c[k] is not None and not (isinstance(c[k], str) and IDENT_RE.match(c[k])):
            p.append(k)
    tag = c["tag"]
    if tag is not None:
        if not isinstance(tag, dict) or set(tag) != {"name", "tagger", "message"}:
            p.append("tag keys")
        elif not IDENT_RE.match(tag["tagger"]) or not isinstance(tag["message"], str):
            p.append("tag values")
        elif not re.fullmatch(r"[a-z]+-[a-z]+", tag["name"]):
            p.append("tag name")
    has_ids = IDENTITIES in paths
    sets_ids = c["author"] is not None or c["committer"] is not None or tag is not None
    if sets_ids and not has_ids:
        p.append("identities missing")
    if has_ids and (c["author"] is None or c["committer"] is None):
        p.append("identities without author")
    terms = c["terms"]
    if terms is not None:
        if not isinstance(terms, str):
            p.append("terms")
        else:
            subs, whole = scan.parse_terms(terms)
            if not subs and not whole:
                p.append("terms empty")
            if c["message"] is None or c["author"] is None or c["committer"] is None:
                p.append("terms without own message")
    exp = c["expected"]
    if not isinstance(exp, dict) or set(exp) != {"without_word", "with_word"}:
        return p + ["expected"]
    for b in exp:
        p += _outcome_problems(exp[b], paths)
    if c["rule"] not in BARE_RULES and exp["without_word"] != exp["with_word"]:
        p.append("branches differ")
    return p


def declared(o):
    out = {}
    for f in o.get("findings", []):
        loc = (f["place"], f["path"], f["line"])
        if loc in out:
            return None
        out[loc] = frozenset(f["types"])
    return out


def scan_problems(c):
    p = []
    for b in ("without_word", "with_word"):
        o = c["expected"][b]
        want = declared(o)
        if want is None:
            p.append("two findings on one location")
            continue
        review_want = set(o.get("paths", []))
        for strict in (True, False):
            hits, review, probs = scan.scan(c, b, strict)
            p += probs
            if review != review_want:
                p.append("review differs")
            if o["outcome"] == "block":
                if hits != want:
                    p.append("findings differ")
            elif hits:
                p.append("unexpected hit")
        for f in c["files"]:
            if f["path"] in review_want:
                if not set(f["data"]) <= SAFE:
                    p.append("review file bytes")
    return p


def digits_problems():
    p = []
    rng = random.Random(1)
    for _ in range(500):
        base = "".join(rng.choice("0123456789") for _ in range(9))
        if D.cpf_check(base) != D.cpf_check_other(base):
            p.append("cpf digits")
        b12 = "".join(rng.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(12))
        if D.cnpj_check(b12) != cnpj_check_other(b12):
            p.append("cnpj digits")
    for d in "0123456789":
        if not D.cpf_valid(d * 11) or D.bare11_labels(d * 11):
            p.append("equal digits")
    if not D.cnpj_valid("0" * 14):
        p.append("zeros")
    return p


def cnpj_check_other(base12):
    """The same digits with the weights cycling 2 to 9 from the right."""
    vals = [ord(c) - 48 for c in base12]
    out = []
    for _ in range(2):
        s = 0
        for i, v in enumerate(reversed(vals)):
            s += v * (2 + i % 8)
        r = s % 11
        d = 0 if r < 2 else 11 - r
        vals.append(d)
        out.append(d)
    return "%d%d" % tuple(out)


def folder_problems():
    p = []
    ctx = scan.Ctx("folder.py")
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            path = os.path.join(root, name)
            with open(path, "rb") as fh:
                data = fh.read()
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                p.append("folder file not text")
                continue
            for line in text.split("\n"):
                if scan.line_hits(line, ctx, "without_word", False, None):
                    p.append("folder file holds a value")
                    break
    return p


def process_problems(local):
    outs = []
    for _ in range(2):
        r = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "--digest"],
                           capture_output=True, text=True, timeout=900)
        outs.append(r.stdout.strip() if r.returncode == 0 else "")
    if not outs[0] or outs[0] != outs[1] or outs[0] != local:
        return ["processes differ"]
    return []


def problems():
    p = []
    ids = reserve.cases()
    if len(ids) != len(set(ids)) or not ids:
        p.append("ids")
    if reserve.cases() != ids:
        p.append("order")
    h = hashlib.sha256()
    for cid in ids:
        c = reserve.build(cid)
        h.update(canonical(c))
        q = interface_problems(cid, c)
        if not q:
            q = scan_problems(c)
        p += [(cid, x) for x in q]
    p += digits_problems()
    p += folder_problems()
    p += process_problems(h.hexdigest())
    return p


def main():
    if sys.argv[1:] == ["--digest"]:
        print(digest_all())
        return
    try:
        ok = not problems()
    except Exception:
        ok = False
    print("PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
