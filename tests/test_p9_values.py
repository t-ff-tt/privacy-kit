"""The reserve's values for decision 109's check of gitleaks' report (decision 114; P9's expectation, D2): needles by type from
each expected finding's line, never the whole line; a short secret only inside its own context, whole; a line its type's rule
cannot read, Unreadable. Every value, key header and address is built at run time, as the tests build their values; the names
the code before lacks are reached at the call, by `caught`.
"""
import base64
import importlib
import random
import string

import pytest

from caught import caught
from evaluation import planted
from evaluation.masked import MaskedValue

DASHES = "-" * 5
G = random.Random("P9:values")


def word(size, alphabet=string.ascii_letters + string.digits):
    return "".join(G.choice(alphabet) for _ in range(size))


def module():
    return importlib.import_module("evaluation.gitleaks")


def named():
    """The exceptions these cases name, read when one comes (decision 88): `Unreadable` only where the code has it, so that
    the code before fails at the assertion, never at the name."""
    return (ModuleNotFoundError, AttributeError) + ((module().Unreadable,) if hasattr(module(), "Unreadable") else ())


def needles(case):
    return caught(named, lambda: module().needles(case))


def case(rule, text, line=1):
    """A case of one file, its expected finding of this rule at this line, in the branch without the word."""
    found = [{"types": [rule], "place": "content", "file": 0, "line": line}]
    return {"id": f"{rule}-v", "rule": rule, "near_miss": False,
            "files": [{"path": MaskedValue("path", "a.txt"), "data": MaskedValue("data", text.encode())}],
            "expected": {"without_word": {"outcome": "block", "findings": found}}}


def url(user, password, host):
    return "postgres" + "://" + user + ":" + password + "@" + host + ":5432/db"


def body(size):
    return base64.b64encode(G.randbytes(size)).decode()


def test_a_url_s_password_is_searched_by_its_runs(tmp_path):  # VL1
    password = word(12)
    line = "see https" + "://" + "docs.example.org/x and " + url(word(6), password, "db.example.org")
    assert needles(case("url_credentials", line)) == [("windows", password)]


def test_a_short_password_is_searched_whole_in_its_context():  # VL2
    user, password = word(6), word(4)
    assert needles(case("url_credentials", url(user, password, "db.example.org"))) == [("whole", f"{user}:{password}@")]


def test_a_key_over_several_lines_gives_its_body_lines():  # VL3
    first, second, tail = body(48), body(48), "Ag=="
    headers = ["Proc-Type: 4,ENCRYPTED", "DEK-Info: AES-128-CBC," + word(32, "0123456789ABCDEF"), ""]
    text = "\n".join([f"{DASHES}BEGIN RSA PRIVATE KEY{DASHES}", *headers, first, second, tail,
                      f"{DASHES}END RSA PRIVATE KEY{DASHES}", ""])
    assert needles(case("private_key", text)) == [("windows", first), ("windows", second)]


def test_a_key_on_one_line_in_json_gives_its_body_alone():  # VL4
    first, second = body(48), body(30)
    text = (f'{{\n  "private_key": "{DASHES}BEGIN PRIVATE KEY{DASHES}\\n{first}\\n{second}\\n{DASHES}END PRIVATE KEY{DASHES}\\n",'
            "\n}\n")
    assert needles(case("private_key", text, line=2)) == [("windows", first), ("windows", second)]


@pytest.mark.parametrize("shape", [
    'password = "{v}"', "DB_PASSWORD={v}", '"password": "{v}",', 'secret := "{v}"', '"api_key" => "{v}"', "stripeApiKey = '{v}'",
    'api-key: "{v}"', 'api.key = "{v}"', 'secretKey = "{v}"', "export AWS_SECRET_ACCESS_KEY={v}",
], ids=["quoted", "env-unquoted", "json-key", "walrus", "arrow", "longer-name", "hyphen", "dot", "camel", "shell"])
def test_a_password_assignment_gives_its_value_alone(shape):  # VL5
    value = word(14)
    assert needles(case("password_assignment", shape.replace("{v}", value))) == [("windows", value)]


def test_only_the_value_after_the_plan_s_key_is_taken():  # VL6
    user, value, key = word(12), word(14), "pass" + "word"  # the key built at run time, as the tests build their values
    line = '{"user": "' + user + '", "' + key + '": "' + value + '"}'
    assert needles(case("password_assignment", line)) == [("windows", value)]


@pytest.mark.parametrize("prefix, size", [("gh" + "p_", 36), ("github" + "_pat_", 40), ("sk" + "-ant-", 40), ("AK" + "IA", 16),
                                          ("xo" + "xb-", 30), ("pat" + "-na1-", 36)],
                         ids=["github", "github-pat", "anthropic", "aws", "slack", "hubspot"])
def test_a_token_gives_the_run_from_its_prefix(prefix, size):  # VL7 (HubSpot's body in hexadecimal, amended at the review)
    alphabet = (string.ascii_uppercase + string.digits if prefix.startswith("AK") else "0123456789abcdef-" if prefix.startswith("pat")
                else string.ascii_letters + string.digits)
    token = prefix + word(size, alphabet)
    line = f"{word(48)} {token}"
    assert needles(case("token", line)) == [("windows", token)]


@pytest.mark.parametrize("rule, text", [
    ("url_credentials", "see https" + "://" + "docs.example.org/x"),
    ("private_key", f"{DASHES}BEGIN RSA PRIVATE KEY{DASHES}\nAAAA\n"),
    ("password_assignment", 'name = "' + "n" * 3 + word(9) + '"'),
    ("token", f"a value {word(30)}"),
], ids=["url", "key", "password", "token"])
def test_a_line_its_rule_cannot_read_is_unreadable_never_whole(rule, text):  # VL8
    assert needles(case(rule, text)) == f"Unreadable: {rule}"


def test_the_needles_find_a_carried_value_and_no_redacted_one():  # VL9
    value = word(14)
    path = f"c0/{value}.txt"  # a written path that holds the value, taken out before the search (decision 109)
    found = [("windows", value)]
    held = lambda data, paths=(): caught((ModuleNotFoundError, AttributeError), lambda: module().held(data, found, paths))
    hidden = ("RED" + "ACTED").encode()
    assert (held(b'{"Match": "' + value[:9].encode() + b'"}'), held(b'{"Match": "' + hidden + b'"}'),
            held(b'{"File": "' + path.encode() + b'"}', [path])) == (1, 0, 0)


def test_the_rule_reads_the_planted_set_s_secrets_with_no_extra_and_no_short_needle():  # VL10
    built = [planted.build(i) for i in planted.cases()]
    chosen = [c for c in built if c["rule"] in ("private_key", "token", "password_assignment", "url_credentials")
              and not c["near_miss"] and all(f["place"] == "content" for f in c["expected"]["without_word"]["findings"])
              and type(planted.INDEX[c["id"]][3]).__name__ != "Shape"]  # the forms of before P12, which are the reserve's

    def counts():
        gitleaks = module()
        uncovered = extra = short = 0
        for c in chosen:
            texts = [t for _, t in gitleaks.needles(c)]
            windows = [t for m, t in gitleaks.needles(c) if m == "windows"]
            cores = [p for v in c["values"] for p in gitleaks.core(v.reveal() if isinstance(v.reveal(), str)
                                                                    else v.reveal().decode())]
            uncovered += sum(1 for p in cores if len(p) >= 8 and not any(p in t for t in texts))
            extra += sum(1 for t in windows if not any(t in p for p in cores))
            short += sum(1 for t in windows if len(t) < 8)
        return len(chosen), uncovered, extra, short
    assert caught(named, counts) == (52, 0, 0, 0)


def test_a_name_made_of_a_prefix_and_a_word_is_no_needle():  # VL11 (decision 121, H-03)
    value = "xo" + "xb-" + word(30)
    line = "github" + "_pat_" + word(5, string.ascii_lowercase) + " = " + value
    assert needles(case("token", line)) == [("windows", value)]


def test_an_unquoted_value_runs_to_white_space_as_the_kit_reads_it():  # VL12 (decision 121, H-12)
    value = word(8) + ";" + word(12)
    key = "DB_PASS" + "WORD="  # the key built at run time, as the tests build their values (the kit's own pre-commit)
    assert needles(case("password_assignment", key + value + " # a comment", 1)) == [("windows", value)]
