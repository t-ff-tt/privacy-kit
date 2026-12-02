"""The blind reserve's entry point (PLAN.md, 4.1; its brief, the interface).

    SEED: int
    cases() -> list[str]   the ids, unique, in a fixed order
    build(case_id) -> dict the case, with the keys of the interface

Only the rule modules that end with CLOSED = True are used.
"""

import hashlib
import importlib
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

for _name in ("lib", "rules"):
    _mod = sys.modules.get(_name)
    if _mod is not None:
        _where = os.path.dirname(os.path.abspath(getattr(_mod, "__file__", "") or ""))
        if _where != os.path.join(HERE, _name):
            raise ImportError("another module named %r is already loaded" % _name)

SEED = 7919

RULES = (
    "private_key", "token", "password_assignment", "url_credentials",
    "env_file", "cpf", "cnpj_numeric", "cnpj_alphanumeric",
    "bare_11_digits", "phone", "email", "home_path", "identity",
    "private_term", "review",
)

KEYS = ("id", "rule", "near_miss", "files", "message", "author",
        "committer", "tag", "terms", "expected")


def closed_modules():
    out = []
    for rule in RULES:
        try:
            mod = importlib.import_module("rules." + rule)
        except Exception:
            continue
        if getattr(mod, "CLOSED", False) is True:
            out.append((rule, mod))
    return out


def _index():
    order, table = [], {}
    for rule, mod in closed_modules():
        for name, fn in mod.CASES:
            cid = "%s-%s" % (rule, name)
            if cid in table:
                raise ValueError("duplicate id")
            table[cid] = (rule, fn)
            order.append(cid)
    return order, table


_ORDER, _TABLE = _index()


def cases():
    return list(_ORDER)


def rng_for(case_id):
    digest = hashlib.sha256(("%d/%s" % (SEED, case_id)).encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def build(case_id):
    rule, fn = _TABLE[case_id]
    body = fn(rng_for(case_id))
    case = {"id": case_id, "rule": rule}
    for k in KEYS[2:]:
        case[k] = body[k]
    return case
