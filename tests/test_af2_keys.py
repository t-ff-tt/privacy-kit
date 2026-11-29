"""AF2, I: the keys' separators (decision 83; PLAN.md, 2.2, its note of 2026-11-28): the password assignment's keys that join
their words, `api_key`, `secret_key` and `aws_secret_access_key`, match with `_`, `-`, `.` or nothing between their words,
case ignored, at the end of a longer name and never only at its start; the value's two sides as before.

Each spelling is joined from its words at run time and each value is built from a seeded generator, so that this file holds no
key followed by a sign and a literal.
"""
import random
import string
from pathlib import Path

import pytest

from evaluation.masked import MaskedValue
from privacy_kit.cli import main

ALNUM = string.ascii_letters + string.digits
NEW = {  # each new spelling, by its words and its separator
    "api-key": (("api", "key"), "-"), "x-api-key": (("x", "api", "key"), "-"), "X-API-Key": (("X", "API", "Key"), "-"),
    "api.key": (("api", "key"), "."), "secret-key": (("secret", "key"), "-"), "secretKey": (("secret", "Key"), ""),
    "secret.key": (("secret", "key"), "."), "aws-secret-access-key": (("aws", "secret", "access", "key"), "-"),
    "awsSecretAccessKey": (("aws", "Secret", "Access", "Key"), ""), "aws.secret.access.key": (("aws", "secret", "access", "key"), "."),
}
OLD = {"api_key": (("api", "key"), "_"), "apikey": (("api", "key"), ""), "apiKey": (("api", "Key"), ""),
       "client-secret": (("client", "secret"), "-")}
CLEAN = (0, ["kit: clean: 1 file"])


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def spelled(table, name):
    words, separator = table[name]
    return separator.join(words)


def value(seed, size=12):
    rng = random.Random(f"AF2:{seed}")
    return MaskedValue("value", "".join(rng.choice(ALNUM) for _ in range(size)))


def scan(capsys, name, text):
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(text)
    code = main(["--no-private-terms", "scan", name])
    return code, capsys.readouterr().out.splitlines()


def found(name, line=1):
    return 1, [f"{name}:{line}: password_assignment", "kit: blocked: 1 finding"]


@pytest.mark.parametrize("name", NEW)
def test_each_new_spelling_quoted_in_code(here, capsys, name):  # AK1
    text = f"{spelled(NEW, name)} = {chr(34)}{value('AK1' + name).reveal()}{chr(34)}\n"
    assert scan(capsys, "a.py", text) == found("a.py")


@pytest.mark.parametrize("name", NEW)
def test_each_new_spelling_unquoted_in_a_configuration_file(here, capsys, name):  # AK2
    assert scan(capsys, "app.yaml", f"{spelled(NEW, name)}: {value('AK2' + name).reveal()}\n") == found("app.yaml")


def test_a_command_line_flag_with_its_sign(here, capsys):  # AK3
    flag = "--" + spelled(NEW, "api-key")
    assert scan(capsys, "run.sh", f"tool {flag}={value('AK3').reveal()}\n") == found("run.sh")


def test_a_command_line_flag_and_a_space_passes(here, capsys):  # AK3b: PLAN.md, 6
    flag = "--" + spelled(NEW, "api-key")
    assert scan(capsys, "run.sh", f"tool {flag} {value('AK3b').reveal()}\n") == CLEAN


@pytest.mark.parametrize("name", [("api", "-", "key", "-", "id"), ("secret", "-", "keys"), ("api", "_", "key", "_", "id")],
                         ids=["api-key-id", "secret-keys", "api_key_id"])
def test_a_key_only_at_a_name_start_passes(here, capsys, name):  # AK4
    text = f"{''.join(name)} = {chr(34)}{value('AK4' + ''.join(name)).reveal()}{chr(34)}\n"
    assert scan(capsys, "a.py", text) == CLEAN


@pytest.mark.parametrize("form", ["read", "marker"])
@pytest.mark.parametrize("name", ["api-key", "secret.key", "awsSecretAccessKey"])
def test_a_read_or_a_marker_passes_as_the_value(here, capsys, name, form):  # AK5
    held = "${" + "TOKEN_FROM_ENV}" if form == "read" else "change" + "me"
    assert scan(capsys, "app.yaml", f"{spelled(NEW, name)}: {held}\n") == CLEAN


def test_a_translated_sentence_is_the_known_false_alarm(here, capsys):  # AK6: pinned, its line to decision 81's list
    sentence = "Enter the " + "access " + "code"
    assert scan(capsys, "locales/en.yaml", f"{spelled(NEW, 'api-key')}: {chr(34)}{sentence}{chr(34)}\n") == found("locales/en.yaml")


def test_an_authorization_header_s_token_passes(here, capsys):  # AK7: PLAN.md, 6, a headers' dict, its token quoted
    q, key = chr(34), "Author" + "ization"
    assert scan(capsys, "call.py", f"headers = {{{q}{key}{q}: {q}Bearer {value('AK7', 32).reveal()}{q}}}\n") == CLEAN


HOSTILE = {"underscore": "_", "hyphen": "-", "dot": ".", "x": "x", "asterisk": "*", "space": " "}


@pytest.mark.parametrize("shape", HOSTILE)
def test_the_new_spellings_end_on_hostile_lines(here, capsys, shape):  # AK8: PF3's lines again, and a thousand separators
    run = MaskedValue("value", HOSTILE[shape] * 3000 + "a").reveal()
    keys = [spelled(NEW, name) for name in ("x-api-key", "aws.secret.access.key", "secretKey")]
    lines = [form.format(h=run, key=key, q=chr(34)) for key in keys
             for form in ("{key} = {q}{h}{q}", "{key}: {h}", "{h}{key}: {h}", "{key}{h}")]
    lines.append("api" + "-" * 1000 + "key = " + chr(34) + value("AK8").reveal() + chr(34))
    code, out = scan(capsys, f"hostile-{shape}.yaml", "\n".join(lines) + "\n")
    assert ([line for line in out if ": review: " in line], "review" in out[-1], "hostile-" + shape + ".yaml:13: password_assignment"
            in out) == ([], False, False)


@pytest.mark.parametrize("name", OLD)
def test_the_keys_caught_before_still_are(here, capsys, name):  # AK9
    text = f"{spelled(OLD, name)} = {chr(34)}{value('AK9' + name).reveal()}{chr(34)}\n"
    assert scan(capsys, "a.py", text) == found("a.py")
