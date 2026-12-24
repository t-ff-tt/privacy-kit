"""The clean generator (P1; PLAN.md, 2.12): every trap passes by a line of PLAN.md, 2.2, and
none sits at an edge that a doubt of 4.4 leaves open. No test prints a value.
"""
import random
import re
from collections import Counter

from evaluation import clean, digits, filler
from evaluation.masked import MaskedValue

WORDS = ("cpf", "cnpj", "tel", "telefone", "fone", "celular", "cel", "whatsapp", "whats", "zap", "phone", "mobile", "cell")
RESERVED = ("test", "example", "invalid", "localhost", "example.com", "example.net", "example.org")
FILES = []


def every_file():
    if not FILES:
        FILES.extend(clean.files())
    return FILES


def traps(name):
    return [trap["value"].reveal() for f in every_file() for trap in f["traps"] if trap["trap"] == name]


def test_clean_counts():
    files = every_file()
    counts = Counter((trap["trap"], trap["place"]) for f in files for trap in f["traps"])
    assert len(files) == 40 and sum(counts.values()) == 321
    before = Counter((trap["trap"], trap["place"]) for f in files[:26] for trap in f["traps"])
    assert before == {
        ("id11", "content"): 30, ("id14", "content"): 24, ("timestamp14", "content"): 17,
        ("timestamp14_valid", "content"): 11, ("timestamp14", "path"): 1, ("timestamp14_valid", "path"): 1,
        ("alnum14", "content"): 18, ("uuid", "content"): 30, ("date", "content"): 12, ("hash", "content"): 50,
        ("git_sha", "content"): 12, ("base64", "content"): 16, ("marker", "content"): 20,
        ("container_home", "content"): 8, ("home_placeholder", "content"): 7, ("reserved_email", "content"): 7,
        ("equal_digits", "content"): 6, ("wrong_check_digit", "content"): 6, ("invalid_phone", "content"): 6,
        ("bare10", "content"): 3, ("env_example", "path"): 3}


def test_each_new_trap_stands_in_its_file():  # RZ2 (the expectation of P12): P12's, after the 26 of before
    files = every_file()[26:]
    seen = Counter(trap["trap"] for f in files for trap in f["traps"])
    assert seen == {"typed_default": 2, "one_line_if": 1, "text_with_field": 1, "text_s_end": 2, "own_name": 2, "destructured": 1, "url_fields": 3, "filter": 1, "prose": 1, "command": 3, "message": 1, "interpolation": 1,
                    "template": 1, "digest": 1, "retina": 2, "sk_name": 1, "env_name": 2, "public_key": 1, "decorator": 2, "like_meta": 3, "glued_55": 1}
    for f in files:
        lines = f["data"].reveal().decode().split("\n")
        assert all(trap["value"].reveal() in (f["path"].reveal() if trap["place"] == "path" else lines[trap["line"] - 1]) for trap in f["traps"])
        assert not [mark for mark in ("<K>", "<W>", "<V>") if mark in f["path"].reveal() + "".join(lines)]


def test_clean_is_masked_and_deterministic():
    fields = [f[key] for f in every_file() for key in ("path", "data")] + [t["value"] for f in every_file() for t in f["traps"]]
    assert len(fields) == 40 * 2 + 321 and all(type(field) is MaskedValue for field in fields)
    assert clean.files() == every_file() and clean.files(seed=7) != every_file()


def test_clean_ids_fail_every_check():
    ids = traps("id11")
    assert ids and all(len(v) == 11 and v.isdigit() and digits.is_cpf(v) is False and digits.phone_shaped(v) is False for v in ids)
    assert all(len(v) == 14 and v.isdigit() and digits.is_cnpj(v) is False and digits.is_datetime(v) is False for v in traps("id14"))
    lower = [v for v in traps("alnum14") if v != v.upper()]
    assert len(lower) == 6 and all(digits.is_cnpj(v.upper()) is True for v in lower)
    assert all(len(v) == 14 and digits.is_cnpj(v) is False and re.search(r"[0-9]{10}", v) is None for v in traps("alnum14"))
    wrong = [re.sub(r"[./-]", "", v) for v in traps("wrong_check_digit")]
    assert len(wrong) == 6 and all((digits.is_cpf(v) if len(v) == 11 else digits.is_cnpj(v)) is False for v in wrong)
    assert all(digits.equal(re.sub(r"[^0-9]", "", v)) is True for v in traps("equal_digits"))
    phones = [re.fullmatch(r"\((\d{2})\) (\d{4,5})-(\d{4})", v) for v in traps("invalid_phone")]
    assert len(phones) == 6 and all(digits.phone_valid(m.group(1), m.group(2) + m.group(3)) is False for m in phones)
    landlines = traps("bare10")
    assert len(landlines) == 3 and all(len(v) == 10 and digits.ddd_valid(v[:2]) is True and v[2] in "2345" for v in landlines)


def test_clean_timestamps():
    valid, plain = traps("timestamp14_valid"), traps("timestamp14")
    assert len(valid) == 12 and len(plain) == 18
    assert all(digits.is_datetime(v) is True for v in valid + plain)
    assert [digits.is_cnpj(v) for v in valid + plain] == [True] * 12 + [False] * 18


def test_clean_noise_keeps_away():
    for f in every_file():
        rest = f["path"].reveal() + "\n" + f["data"].reveal().decode()
        for trap in f["traps"]:
            rest = rest.replace(trap["value"].reveal(), " ")
        assert digits.edge_free(rest) is True
        whole = (f["path"].reveal() + "\n" + f["data"].reveal().decode()).lower()
        assert not [word for word in WORDS if word in whole]
    noise = [v for name in ("hash", "git_sha", "uuid", "base64") for v in traps(name)]
    assert len(noise) == 108 and all(filler.quiet(v) is True for v in noise)
    rng = random.Random(7)
    drawn = [clean.noise(rng, kind) for kind in ("hash", "git_sha", "uuid", "base64") for _ in range(2000)]
    assert len(drawn) == 8000 and all(filler.quiet(value.reveal()) is True for value in drawn)


def test_clean_markers_folders_and_addresses_are_exact():
    literal = {"changeme", "change-me", "x" * 8, "*" * 8, "your-password-here", "a" * 8}
    forms = r'os\.environ\["[A-Z_]+"\]|os\.getenv\("[A-Z_]+"\)|\$\{[A-Z_]+\}|\$[A-Z_]+|<password>|[a-z]+_[a-z]+|[a-z]{6}'
    markers = traps("marker")
    assert len(markers) == 20 and all(v in literal or re.fullmatch(forms, v) for v in markers)
    homes = {"/" + "home/" + name for name in ("ubuntu", "node", "vscode", "runner")} | {"/" + "Users/" + "Shared"}
    assert set(traps("container_home")) == homes
    forms = {"/" + "Users/" + "<user>", "/" + "home/" + "$USER", "/" + "home/" + "<user>", "/" + "Users/" + "$USER"}
    assert set(traps("home_placeholder")) == forms
    domains = [v.rsplit("@", 1)[1] for v in traps("reserved_email")]
    assert len(domains) == 7 and all(any(d == name or d.endswith("." + name) for name in RESERVED) for d in domains)
    assert sorted(traps("env_example")) == [".env.example", ".env.sample", ".env.template"]
