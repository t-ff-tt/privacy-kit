"""The planted generator (P1; PLAN.md, 2.12 and 4.1): its counts, its masked fields, its
findings and the edges of PLAN.md, 4.4 that it keeps away from. No test prints a value.
"""
import random
import re
from collections import Counter

import pytest

from evaluation import digits, planted
from evaluation.masked import MaskedValue

WORDS = ("cpf", "cnpj", "tel", "telefone", "fone", "celular", "cel", "whatsapp", "whats", "zap", "phone", "mobile", "cell")
RESERVED = ("test", "example", "invalid", "localhost", "example.com", "example.net", "example.org")
FORMS = (r"\(\d{2}\) \d{5}-\d{4}", r"\(\d{2}\) \d{4}-\d{4}", r"\+55 \d{2} \d{5}-\d{4}", r"\d{2} \d{5}-\d{4}")
PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "sk-ant-", "sk-proj-", "sk-", "AKIA", "ASIA",
            "xoxb-", "xoxp-", "xapp-", "pat-na1-", "pat-eu1-")
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key")
CASES = []


def every_case():
    if not CASES:
        CASES.extend(planted.build(case_id) for case_id in planted.cases())
    return CASES


def texts(case, terms=True):
    """Every text of a case, revealed: the paths, the data, the message, the identities and, unless told not to, the terms."""
    found = [f["path"].reveal() for f in case["files"]]
    found += [f["data"].reveal().decode() for f in case["files"] if case["rule"] != "review"]
    keys = ("message", "author", "committer") + (("terms",) if terms else ())
    found += [case[key].reveal() for key in keys if case[key] is not None]
    return found + ([case["tag"][key].reveal() for key in ("name", "tagger", "message")] if case["tag"] else [])


def where(case, finding):
    """The text that a finding names: a line of a file, of the message or of the tag's message; a path; an identity."""
    place, line = finding["place"], finding["line"]
    if place == "path":
        return case["files"][finding["file"]]["path"].reveal()
    if place in ("author", "committer"):
        return case[place].reveal()
    if place == "tagger":
        return case["tag"]["tagger"].reveal()
    text = {"content": lambda: case["files"][finding["file"]]["data"].reveal().decode(),
            "message": lambda: case["message"].reveal(), "trailer": lambda: case["message"].reveal(),
            "tag_message": lambda: case["tag"]["message"].reveal()}[place]()
    return text.split("\n")[line - 1]


def shape_of(case):
    """The line that a case of P12's re-freeze is written by, or None for one of before."""
    variant = planted.INDEX[case["id"]][3]
    return variant if type(variant).__name__ == "Shape" else None


def signed(address):
    """An address with its sign written plain."""
    for sign in ("%" + "40", "\\u" + "0040"):
        address = address.replace(sign, "@")
    return address


def reserved(address):
    domain = address.rsplit("@", 1)[1].rstrip(">")
    return any(domain == name or domain.endswith("." + name) for name in RESERVED)


def blocked(case, branch="without_word"):
    outcome = case["expected"][branch]
    return outcome["findings"] if outcome["outcome"] == "block" else []


def test_planted_counts():
    cases = every_case()
    assert Counter(case["rule"] for case in cases) == {
        "private_key": 16, "token": 22, "password_assignment": 38, "url_credentials": 18, "env_file": 10, "cpf": 14,
        "bare_11_digits": 16, "cnpj_numeric": 15, "cnpj_alphanumeric": 13, "phone": 16, "email": 28, "home_path": 19,
        "identity": 12, "private_term": 11, "review": 5, "meta_user_id": 4}
    assert len(cases) == 257 and sum(case["near_miss"] is True for case in cases) == 7


def test_planted_fields_are_masked():
    names = {"without_word", "with_word", "outcome", "pass", "block", "review", "findings", "files", "types", "place",
             "file", "line", "content", "path", "message", "trailer", "tag_message", "author", "committer", "tagger"}
    types = {"private_key", "token", "password_assignment", "url_credentials", "env_file", "cpf", "cnpj_numeric",
             "cnpj_alphanumeric", "phone", "email", "home_path", "identity", "private_term", "meta_user_id"}

    def plain(node):
        if isinstance(node, dict):
            return all(key in names and plain(value) for key, value in node.items())
        if isinstance(node, list):
            return all(plain(item) for item in node)
        return node is None or type(node) is int or node in names | types

    for case in every_case():
        fields = [f[key] for f in case["files"] for key in ("path", "data")] + list(case["values"])
        fields += [case[key] for key in ("message", "author", "committer", "terms") if case[key] is not None]
        fields += list(case["tag"].values()) if case["tag"] else []
        assert fields and all(type(field) is MaskedValue for field in fields)
        assert plain(case["expected"]) and set(case["expected"]) == {"without_word", "with_word"}


def test_planted_is_deterministic():
    first, again = planted.cases(), planted.cases()
    assert first == again and len(first) == 257
    assert [planted.build(case_id) for case_id in first[::9]] == [planted.build(case_id) for case_id in again[::9]]
    assert planted.build(first[0]) != planted.build(first[0], seed=7)


def test_each_finding_holds_its_value():
    for case in every_case():
        findings = blocked(case)
        assert (case["rule"] == "review") == (not findings)
        values = [value.reveal() for value in case["values"]]
        assert len(values) == len(findings)
        for value, finding in zip(values, findings):
            assert value.split("\n")[0] in where(case, finding)  # a key over several lines: its header's line
            assert sum(text.count(value) for text in texts(case, terms=False)) == 1


def test_planted_check_digits_are_valid():
    for case in every_case():
        value, rule = (case["values"][0].reveal(), case["rule"]) if case["values"] else (None, None)
        bare = re.sub(r"[./() +-]", "", value or "")
        if rule == "cpf":
            assert digits.is_cpf(bare) is True
        elif rule == "bare_11_digits":
            types = blocked(case)[0]["types"]
            assert [digits.is_cpf(value), digits.phone_shaped(value)] == ["cpf" in types, "phone" in types]
        elif rule in ("cnpj_numeric", "cnpj_alphanumeric"):
            assert digits.is_cnpj(bare) is True and bare.isdigit() == (rule == "cnpj_numeric")
        elif rule == "phone":
            bare = bare[2:] if value.startswith("+55") else bare
            ddd, number = bare[:2], bare[2:]
            assert digits.phone_valid(ddd, number) is True
        elif rule == "email":
            assert reserved(signed(value)) is False


def test_context_word_only_where_the_word_branch_blocks():
    seen = Counter()
    for case in every_case():
        if case["rule"] not in ("bare_11_digits", "cnpj_numeric", "cnpj_alphanumeric") or not re.fullmatch(r"[0-9A-Z]+", case["values"][0].reveal()):
            continue
        value, with_word = case["values"][0].reveal(), blocked(case, "with_word")
        if not with_word:
            assert not [word for text in texts(case) for word in WORDS if word in text.lower()]
            seen["none"] += 1
            continue
        line = where(case, with_word[0])
        before = re.search(r"(\w+) " + re.escape(value), line)
        data = case["files"][with_word[0]["file"]]["data"].reveal().decode() if with_word[0]["place"] == "content" else ""
        header = data.split("\n")[0].split(",")[line.split(",").index(value)] if data and "," in line else None
        word = before.group(1) if before else header
        label = "cpf" if word == "cpf" else "cnpj" if word == "cnpj" else "phone" if word in WORDS else None
        assert label is not None and all(label in kind for kind in with_word[0]["types"])
        seen[label] += 1
    assert seen == {"none": 14, "cpf": 4, "phone": 4, "cnpj": 6}


def test_planted_keeps_away_from_the_doubts():
    for case in every_case():
        if case["rule"] == "review" or shape_of(case):  # the forms of P12 stand right beside an escape or a host: RZ2 reads them
            continue
        values = [value.reveal() for value in case["values"]]
        rest = "\n".join(texts(case))
        for value in values:
            rest = rest.replace(value, " ")
        assert digits.edge_free(rest) is True
        for value in values:
            for text in texts(case):
                for found in re.finditer(re.escape(value), text):
                    before, after = text[found.start() - 1:found.start()], text[found.end():found.end() + 2]
                    if re.fullmatch(r"[0-9A-Z]{11,14}", value):
                        assert before in ("", "\n", " ", '"', ",", "/") and (after[:1] in ("", " ", '"', ",", "\n") or re.match(r"\.[a-z]", after))
                    if case["rule"] == "token":
                        assert before in (" ", '"', "=") and not re.match(r"[A-Za-z0-9]", after)
        value, rule = (values or [""])[0], case["rule"]
        if rule == "cnpj_numeric":
            assert digits.is_datetime(re.sub(r"\D", "", value)) is False
        if rule == "cnpj_alphanumeric":
            assert re.search(r"\d{10}", value) is None
        if rule == "phone":
            assert any(re.fullmatch(form, value) for form in FORMS)
        if rule == "private_key":
            lined = case["files"][0]["path"].reveal().endswith(".pem")  # over several lines only in a key file (doubt 9)
            assert ("\n" in value) is lined and value.startswith("-" * 5 + "BEGIN ") and "-" * 5 + "END " in value
            assert value.removesuffix("\\n").endswith("-" * 5)
            if lined and "PGP" in value.split("\n")[0]:  # PGP's armor: a blank line after the header, a checksum before the footer
                assert value.split("\n")[1] == "" and value.split("\n")[-2].startswith("=")
        if rule == "token" and value[:4] in ("AKIA", "ASIA"):
            assert re.fullmatch(r"A[KS]IA[0-9A-Z]{16}", value)
        if rule == "password_assignment":
            line = where(case, blocked(case)[0])
            assert re.fullmatch(r"(\w+)( = |: |=)\"?" + re.escape(value) + "\"?", line).group(1) in KEYS and len(value) >= 10
        if rule == "private_term":
            assert set(case["terms"].reveal()) <= set("bjaeiou\n") and "" not in case["terms"].reveal().split("\n")[:-1]
        if case["message"] is not None and rule == "identity":
            assert re.match(r"(Signed-off-by|Co-authored-by): ", case["message"].reveal().split("\n")[-2])
        identities = [case[key].reveal() for key in ("author", "committer") if case[key] is not None]
        identities += [case["tag"]["tagger"].reveal()] if case["tag"] else []
        identities += [f["data"].reveal().decode() for f in case["files"] if f["path"].reveal() == ".privacy-kit/identities"]
        identities += re.findall(r"@[^/\s]+(?=[:/])", value) if rule == "url_credentials" else []
        for address in re.findall(r"@[^\s>/:]+", "\n".join(identities) + ("\n" + value if rule == "identity" else "")):
            assert reserved(address) is True


def test_each_new_form_is_written_as_its_line_says():  # RZ2 (the expectation of P12): read back from the file, apart from the code that fills it
    shaped = [case for case in every_case() if shape_of(case)]
    marks = {"K": "(?:" + "|".join(KEYS) + ")", "W": "[a-z]+", "S": "(?:postgres|mysql|redis|amqp)"}
    for case in shaped:
        value, finding, line = case["values"][0].reveal(), blocked(case)[0], shape_of(case).line
        parts = re.split(r"<([KSWV])>", line)
        form = "".join(re.escape(part) if n % 2 == 0 else re.escape(value) if part == "V" else marks[part] for n, part in enumerate(parts))
        assert re.fullmatch(form, where(case, finding)) and digits.edge_free(re.sub(r"[%\\].|" + re.escape(value), " ", where(case, finding)))
    drawn = [case["values"][0].reveal() for case in shaped if case["rule"] in ("password_assignment", "url_credentials")]
    assert len(shaped) == 66 and len(drawn) == 32 and all(re.fullmatch(r"(?=.{0,7}[a-z])(?=.{0,7}[A-Z])(?=.{0,7}\d)[A-Za-z0-9]{20}", v) for v in drawn)
    users = [case["values"][0].reveal() for case in shaped if case["rule"] == "email" and shape_of(case).kind in planted.WIDE]
    assert [bool(re.search(c, v)) for c, v in zip((r"\d.*@", r"[A-Z]", r"\+", r"-.*@", "_", "%", r"@.*-", r"@.*\d"), users)] == [True] * 8
    assert all(re.fullmatch(r"(BR|US|PT|MX)\.(ENT\.)?\d{20}", case["values"][0].reveal()) for case in shaped if case["rule"] == "meta_user_id")
    app = next(case["values"][0].reveal() for case in shaped if shape_of(case).kind == "app")
    assert re.fullmatch(r"ghs_\d{7}_eyJ[\w-]+\.eyJ[\w-]+\.[\w-]{342}", app)


def test_token_bodies_keep_away_over_many_draws():
    rng = random.Random(7)
    drawn = [planted.token(rng, prefix) for prefix in PREFIXES for _ in range(2000)]
    assert len(drawn) == 32000 and all(type(value) is MaskedValue for value in drawn)
    assert all(digits.edge_free(value.reveal()) is True for value in drawn)


def test_review_cases():
    reviews = [case for case in every_case() if case["rule"] == "review"]
    data = [case["files"][0]["data"].reveal() for case in reviews]
    assert [case["expected"]["without_word"] for case in reviews] == [{"outcome": "review", "files": [0]}] * 5
    assert sorted(b"\0" in item[:8000] for item in data) == [False, False, True, True, True]
    assert sorted(len(item) >= 16 * 1024 * 1024 for item in data) == [False, False, False, True, True]


def test_identity_is_never_on_its_list():
    for case in every_case():
        if case["rule"] != "identity":
            continue
        listed = [f["data"].reveal().decode() for f in case["files"] if f["path"].reveal() == ".privacy-kit/identities"]
        lines = listed[0].split("\n")
        value = case["values"][0].reveal()
        others = [case[key].reveal() for key in ("author", "committer")] + ([case["tag"]["tagger"].reveal()] if case["tag"] else [])
        assert value not in lines and all(other in lines for other in others if other != value)


def test_unknown_case_is_refused():
    with pytest.raises(KeyError):
        planted.build("no-such-case")
