"""The secrets' rules (PLAN.md, 2.2, and its secrets' edges; decisions 10 and 53; the expectation of P4).

Each case writes its files in the test's own folder and runs `kit scan` in process, with the kit's
rules, checking the whole standard output and the exit code. Every value is built at run time from a
seeded generator and carried in a masked value until it is written; no test holds one, and no pattern
is written as the text it looks for (five dashes are built, never typed).
"""
import hashlib
import json
import random
import string
import time
from pathlib import Path

import pytest

from evaluation import digits, planted
from evaluation.masked import MaskedValue
from privacy_kit.cli import main

DASHES = "-" * 5
ALNUM, CAPS, HEX = string.ascii_letters + string.digits, string.ascii_uppercase + string.digits, "0123456789abcdef"
HEADERS = {"none": "PRIVATE KEY", "rsa": "RSA PRIVATE KEY", "dsa": "DSA PRIVATE KEY", "ec": "EC PRIVATE KEY",
           "openssh": "OPENSSH PRIVATE KEY", "encrypted": "ENCRYPTED PRIVATE KEY", "pgp": "PGP PRIVATE KEY BLOCK"}
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret",
        "aws_secret_access_key", "secret_key")
PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "sk-ant-", "sk-proj-", "sk-", "AKIA", "ASIA", "xoxb-",
            "xoxp-", "xapp-", "pat-na1-", "pat-eu1-")
CLEAN = (0, ["kit: clean: 1 file"])


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def rng(name):
    return random.Random(f"P4:{name}")


def word(generator, size=12, alphabet=ALNUM):
    return MaskedValue("value", "".join(generator.choice(alphabet) for _ in range(size)))


def scan(capsys, *files):
    """Writes each (name, text) and runs kit scan on them: its exit code and its standard output's lines."""
    for name, text in files:
        Path(name).parent.mkdir(parents=True, exist_ok=True)
        Path(name).write_text(text)
    code = main(["scan", *[name for name, _ in files]])
    return code, capsys.readouterr().out.splitlines()


def found(*lines):
    return 1, [*lines, f"kit: blocked: {len(lines)} finding{'s' if len(lines) > 1 else ''}"]


def key(header, generator):
    return MaskedValue("private_key", planted.key_lines(generator, header))


# private_key


def test_a_key_over_several_lines_is_found_on_its_header(here, capsys):  # PK1
    block = key(HEADERS["rsa"], rng("PK1"))
    assert scan(capsys, ("id.pem", f"a key of a test\n{block.reveal()}\n")) == found("id.pem:2: private_key")


@pytest.mark.parametrize("kind", HEADERS)
def test_each_header_blocks(here, capsys, kind):  # PK2
    assert scan(capsys, ("k.pem", key(HEADERS[kind], rng(f"PK2{kind}")).reveal() + "\n")) == found("k.pem:1: private_key")


def test_a_header_in_the_middle_of_a_line(here, capsys):  # PK3, the owner's first addition to doubt 9
    one_line = MaskedValue("private_key", planted.private_key(rng("PK3"), HEADERS["none"]) + "\\n")
    text, line = planted.service_account(rng("PK3 file"), one_line.reveal())
    assert (line, scan(capsys, ("sa.json", text))) == (5, found("sa.json:5: private_key"))


def test_a_header_with_no_footer_blocks(here, capsys):  # PK4
    cut = key(HEADERS["rsa"], rng("PK4")).reveal().split("\n")[:-1]
    assert scan(capsys, ("k.pem", "\n".join(cut) + "\n")) == found("k.pem:1: private_key")


def test_a_footer_alone_passes(here, capsys):  # PK5
    footer = key(HEADERS["rsa"], rng("PK5")).reveal().split("\n")[-1]
    assert scan(capsys, ("k.pem", f"the end of a key\n{footer}\n")) == CLEAN


def test_the_header_words_without_dashes_pass(here, capsys):  # PK6
    assert scan(capsys, ("notes.md", f"a file that begins with BEGIN {HEADERS['rsa']} holds a key\n")) == CLEAN


def test_a_lowercase_header_passes(here, capsys):  # PK7
    lowered = key(HEADERS["rsa"], rng("PK7")).reveal().split("\n")[0].lower()
    assert scan(capsys, ("k.txt", f"{lowered}\n")) == CLEAN


def test_two_keys_are_two_findings(here, capsys):  # PK8
    first, second = (key(HEADERS["ec"], rng(f"PK8{n}")).reveal().split("\n") for n in (1, 2))
    text = "\n".join(first[:1] + first[1:2] + first[-1:] + ["between"] + second[:1] + second[1:2] + second[-1:]) + "\n"
    assert scan(capsys, ("k.pem", text)) == found("k.pem:1: private_key", "k.pem:5: private_key")


# token


@pytest.mark.parametrize("prefix", PREFIXES)
def test_each_vendor_prefix_blocks(here, capsys, prefix):  # TK1
    value = planted.token(rng(f"TK1{prefix}"), prefix)
    assert scan(capsys, ("t.py", f'name = "one"\nvalue = "{value.reveal()}"\n')) == found("t.py:2: token")


EDGES = {  # family: the prefix, the body's alphabet, and the lengths that block and that pass
    "ghp": ("ghp_", ALNUM, (20,), (19,)), "github_pat": ("github_pat_", ALNUM + "_", (20,), (19,)), "sk": ("sk-", ALNUM, (20,), (19,)),
    "aws": ("AKIA", CAPS, (16,), (15, 17)), "slack": ("xoxb-", ALNUM, (10,), (9,)), "hubspot": ("pat-na1-", HEX, (30,), (29,))}


@pytest.mark.parametrize("family, size", [(family, size) for family, (_, _, block, passes) in EDGES.items() for size in block + passes])
def test_the_body_length_edge(here, capsys, family, size):  # TK2
    prefix, alphabet, block, _ = EDGES[family]
    value = MaskedValue("token", prefix + word(rng(f"TK2{family}{size}"), size, alphabet).reveal())
    expected = found("t.md:1: token") if size in block else CLEAN
    assert scan(capsys, ("t.md", f"a token {value.reveal()} here\n")) == expected


@pytest.mark.parametrize("form", ("capitals", "lowercase"))
def test_a_prefix_in_another_case_passes(here, capsys, form):  # TK3
    value = planted.token(rng(f"TK3{form}"), "ghp_" if form == "capitals" else "AKIA").reveal()
    shown = value[:4].upper() + value[4:] if form == "capitals" else value[:4].lower() + value[4:]
    assert scan(capsys, ("t.md", f"a token {shown} here\n")) == CLEAN


@pytest.mark.parametrize("before", ("letter", "digit", "underscore", "hyphen"))
def test_a_character_right_before_the_prefix_passes(here, capsys, before):  # TK4
    value = planted.token(rng(f"TK4{before}"), "sk-").reveal()
    glued = {"letter": "ta", "digit": "7", "underscore": "x_", "hyphen": "x-"}[before] + value
    assert scan(capsys, ("t.md", f"a word {glued} here\n")) == CLEAN


@pytest.mark.parametrize("form", ("aws", "lowercase", "run"))
def test_a_documentation_marker_passes(here, capsys, form):  # TK5
    generator = rng(f"TK5{form}")
    value = {"aws": lambda: "AKIA" + word(generator, 9, CAPS).reveal() + "EXAMPLE",
             "lowercase": lambda: "sk-" + word(generator, 12).reveal() + "example" + word(generator, 12).reveal(),
             "run": lambda: "ghp_" + word(generator, 10).reveal() + "x" * 8 + word(generator, 10).reveal()}[form]()
    assert scan(capsys, ("t.md", f"a token {MaskedValue('token', value).reveal()} here\n")) == CLEAN


def test_a_run_of_seven_still_blocks(here, capsys):  # TK6
    generator = rng("TK6")
    value = MaskedValue("token", "ghp_" + word(generator, 10, CAPS).reveal() + "x" * 7 + word(generator, 10, CAPS).reveal())
    assert scan(capsys, ("t.md", f"a token {value.reveal()} here\n")) == found("t.md:1: token")


def test_a_token_in_a_file_name(here, capsys):  # TK7
    value = planted.token(rng("TK7"), "ghp_")
    assert scan(capsys, (f"{value.reveal()}.txt", "one\n")) == found("[token].txt: in the path: token")


# password_assignment


def assignment(name, generator=None, size=12, quote="", sep=" = "):
    value = word(generator or rng(f"PW{name}{size}"), size)
    return f"{name}{sep}{quote}{value.reveal()}{quote}"


@pytest.mark.parametrize("name", KEYS)
def test_each_key_unquoted_in_a_configuration_file(here, capsys, name):  # PW1
    assert scan(capsys, ("app.ini", f"[main]\n{assignment(name)}\n")) == found("app.ini:2: password_assignment")


@pytest.mark.parametrize("name", ("DB_PASSWORD", "stripeApiKey", "STRIPE_SECRET_KEY", "access_token"))
def test_a_key_at_the_end_of_a_longer_name(here, capsys, name):  # PW2
    assert scan(capsys, ("a.py", f"{assignment(name, quote=chr(34))}\n")) == found("a.py:1: password_assignment")


@pytest.mark.parametrize("name", ("password_hash", "token_url"))
def test_a_key_only_at_a_name_start_passes(here, capsys, name):  # PW3
    assert scan(capsys, ("a.py", f"{assignment(name, quote=chr(34))}\n")) == CLEAN


def test_the_key_ignores_case(here, capsys):  # PW4
    assert scan(capsys, ("app.yaml", f"{assignment('PASSWORD', sep=': ')}\n")) == found("app.yaml:1: password_assignment")


def test_a_json_key_between_quotes(here, capsys):  # PW5
    assert scan(capsys, ("a.json", f'{{\n  {assignment(chr(34) + "password" + chr(34), sep=": ", quote=chr(34))}\n}}\n')) == found(
        "a.json:2: password_assignment")


def test_a_bare_name_in_code_passes(here, capsys):  # PW6
    name = word(rng("PW6"), 16, string.ascii_lowercase).reveal()
    assert scan(capsys, ("a.py", f"password = {name}\n")) == CLEAN


def test_a_quoted_value_in_code_blocks(here, capsys):  # PW7
    assert scan(capsys, ("a.py", f"def f():\n    {assignment('password', quote=chr(39))}\n")) == found("a.py:2: password_assignment")


@pytest.mark.parametrize("kind", ("md", "txt"))
def test_an_unquoted_value_in_text_passes(here, capsys, kind):  # PW8
    assert scan(capsys, (f"a.{kind}", f"{assignment('password', sep=': ')}\n")) == CLEAN


@pytest.mark.parametrize("kind", ("sh", "bash", "zsh"))
def test_a_shell_script_counts_unquoted(here, capsys, kind):  # PW9
    assert scan(capsys, (f"run.{kind}", f"export {assignment('DB_PASSWORD', sep='=')}\n")) == found(f"run.{kind}:1: password_assignment")


def test_envrc_counts_unquoted(here, capsys):  # PW10
    assert scan(capsys, (".envrc", f"export {assignment('API_TOKEN', sep='=')}\n")) == found(".envrc:1: password_assignment")


@pytest.mark.parametrize("size", (8, 7))
def test_the_length_edge(here, capsys, size):  # PW11
    expected = found("app.ini:1: password_assignment") if size == 8 else CLEAN
    assert scan(capsys, ("app.ini", f"{assignment('password', size=size)}\n")) == expected


READS = {"bare": "$DATABASE_PASS", "braced": "${DATABASE_PASS}", "quoted braced": '"${DATABASE_PASS}"',
         "quoted bare": '"$DATABASE_PASS"', "substitution": '"$(cat /run/secrets/db)"'}


@pytest.mark.parametrize("form", READS)
def test_an_environment_read_passes(here, capsys, form):  # PW12
    assert scan(capsys, ("run.sh", f"PASSWORD={READS[form]}\n")) == CLEAN


MARKERS = {"changeme": "changeme", "change-me": "CHANGE-ME", "your-password-here": "your-password-here", "your api key": "your_" + "api_key",
           "x's": "xXxXxXxX", "asterisks": "*" * 8, "repeated": "a" * 8, "angle": "<password>"}


@pytest.mark.parametrize("form", MARKERS)
def test_a_marker_passes_as_the_whole_value(here, capsys, form):  # PW13
    assert scan(capsys, ("app.yaml", f"password: {MARKERS[form]}\n")) == CLEAN


@pytest.mark.parametrize("form", ("marker and digits", "x's and a word"))
def test_a_marker_inside_a_longer_value_blocks(here, capsys, form):  # PW14
    value = "changeme" + word(rng("PW14"), 4, string.digits).reveal() if form == "marker and digits" else "x" * 8 + "-prod"
    assert scan(capsys, ("app.yaml", f"password: {MaskedValue('value', value).reveal()}\n")) == found("app.yaml:1: password_assignment")


# url_credentials


def url(password, user="app", scheme="postgres"):
    """A URL with credentials, its scheme written apart, so that this file holds none."""
    return f"{scheme}:" + f"//{user}:{password}@db.test:5432/main" if password is not None else f"{scheme}:" + f"//{user}@db.test:5432/main"


def test_a_url_with_credentials_blocks(here, capsys):  # UC1
    value = word(rng("UC1"), 10)
    assert scan(capsys, ("a.py", f'DATABASE = "{url(value.reveal())}"\n')) == found("a.py:1: url_credentials")


def test_a_url_in_text_blocks(here, capsys):  # UC2
    value = word(rng("UC2"), 10)
    assert scan(capsys, ("a.md", f"# Notes\n\nconnect to {url(value.reveal())} first\n")) == found("a.md:3: url_credentials")


URL_MARKERS = {"read": "${DATABASE_PASS}", "angle": "<password>", "asterisks": "*" * 8, "changeme": "changeme"}


@pytest.mark.parametrize("form", URL_MARKERS)
def test_a_url_password_marker_passes(here, capsys, form):  # UC3
    assert scan(capsys, ("a.md", f"connect to {url(URL_MARKERS[form])} first\n")) == CLEAN


def test_an_empty_user_still_blocks(here, capsys):  # UC4
    value = word(rng("UC4"), 10)
    assert scan(capsys, ("a.md", f"connect to {url(value.reveal(), user='')} first\n")) == found("a.md:1: url_credentials")


@pytest.mark.parametrize("form", ("empty password", "no password"))
def test_no_password_passes(here, capsys, form):  # UC5
    address = url("") if form == "empty password" else url(None)
    assert scan(capsys, ("a.md", f"connect to {address} first\n")) == CLEAN


def test_a_marker_inside_a_url_password_blocks(here, capsys):  # UC6
    value = MaskedValue("value", "changeme" + word(rng("UC6"), 4, string.digits).reveal())
    assert scan(capsys, ("a.md", f"connect to {url(value.reveal())} first\n")) == found("a.md:1: url_credentials")


# env_file


def test_a_dotenv_at_the_root(here, capsys):  # EF1
    assert scan(capsys, (".env", "NAME=one\n")) == found("[env_file]: in the path: env_file")


def test_a_dotenv_in_a_folder(here, capsys):  # EF2
    assert scan(capsys, ("config/.env.local", "NAME=one\n")) == found("config/[env_file]: in the path: env_file")


@pytest.mark.parametrize("name", (".env.example", ".env.sample", ".env.template"))
def test_the_example_files_pass(here, capsys, name):  # EF3
    assert scan(capsys, (name, "NAME=one\n")) == CLEAN


@pytest.mark.parametrize("name", (".ENV", ".Env.local"))
def test_the_name_ignores_case(here, capsys, name):  # EF4, the owner's addition to doubt 12
    assert scan(capsys, (f"app/{name}", "NAME=one\n")) == found("app/[env_file]: in the path: env_file")


def test_an_example_in_capitals_passes(here, capsys):  # EF5
    assert scan(capsys, (".ENV.EXAMPLE", "NAME=one\n")) == CLEAN


def test_a_folder_named_dotenv_passes(here, capsys):  # EF6
    assert scan(capsys, (".env/bin/activate", "NAME=one\n")) == CLEAN


def test_envrc_is_not_a_dotenv_file(here, capsys):  # EF7
    assert scan(capsys, (".envrc", "layout python\n")) == CLEAN


def test_a_content_that_names_dotenv_passes(here, capsys):  # EF8
    assert scan(capsys, (".gitignore", ".env\n.env.local\n")) == CLEAN


# the search's cost


def test_a_long_run_of_name_characters_ends_in_time(here, capsys):  # PF1: searched within the engine's limit, not sent to review
    assert scan(capsys, ("long.txt", "a" * 1_000_000 + "\n")) == CLEAN


def test_a_long_your_value_ends_in_time(here, capsys):  # PF2, the checker's first doubt: the "your" marker splits one way only
    value = MaskedValue("value", "your" + "_" * 300 + "x")
    assert scan(capsys, ("a.py", f'{KEYS[1]} = "{value.reveal()}"\n')) == found("a.py:1: password_assignment")


HOSTILE = {"underscore": "_", "hyphen": "-", "dot": ".", "x": "x", "asterisk": "*", "space": " "}
HOSTILE_CONTEXTS = ("{h}", "your{h}", '{key} = "{h}"', '{key} = "your{h}"', "{key}: {h}", "{key}: your{h}",
                    "{scheme}:" + "//user:{h}@host.test/x", "{scheme}:" + "//user:your{h}@host.test/x",
                    *(prefix + "{h}" for prefix in ("ghp_", "github_pat_", "sk-", "AKIA", "xoxb-", "xapp-", "pat-na1-")),
                    '"{h}{key}": "{h}"', "{h}@{h}.test", "/{h}/{h}")


@pytest.mark.parametrize("shape", HOSTILE)
def test_every_rule_ends_on_hostile_lines(here, capsys, shape):  # PF3, the owner's: every rule, a new one included, within the limit
    run = MaskedValue("value", HOSTILE[shape] * 3000 + "a")
    lines = [context.format(h=run.reveal(), key=KEYS[1], scheme="postgres") for context in HOSTILE_CONTEXTS]
    code, out = scan(capsys, (f"hostile-{shape}.yaml", "\n".join(lines) + "\n"))
    assert (code, [line for line in out if ": review: " in line], out[-1].startswith("kit: blocked: "), "review" in out[-1]) == (1, [], True, False)


DIGIT_SHAPED = {"nines": "9", "capitals": "A", "decimal": "1.", "hyphens": "1-", "phone": "(11) ", "at": "a@"}
DIGIT_CONTEXTS = ("{h}", "cpf {h}", "{h} telefone", "{h},{h}", "C:" + "\\" + "Users" + "\\" + "{h}")


@pytest.mark.parametrize("word_required", [False, True])
@pytest.mark.parametrize("shape", DIGIT_SHAPED)
def test_every_rule_ends_on_digit_shaped_lines(here, capsys, shape, word_required):  # PF4, the class for P5's alphabet (the expectation of P5)
    from privacy_kit import rules
    run = MaskedValue("value", DIGIT_SHAPED[shape] * (100_000 // len(DIGIT_SHAPED[shape])))
    lines = ["cpf,telefone"] + [context.format(h=run.reveal()) for context in DIGIT_CONTEXTS]
    Path(f"digits-{shape}.csv").write_text("\n".join(lines) + "\n")
    code = main(["scan", f"digits-{shape}.csv"], detectors=rules.build(word_required))
    out = capsys.readouterr().out.splitlines()
    assert (code in (0, 1), [line for line in out if ": review: " in line], "review" in out[-1]) == (True, [], False)



@pytest.mark.parametrize("word_required", [False, True])
@pytest.mark.parametrize("shape", [*HOSTILE, *DIGIT_SHAPED])
def test_every_rule_ends_at_the_engines_size(here, capsys, shape, word_required):  # PF5, the expectation of P5, its note of 16:18
    from privacy_kit import engine, rules
    unit = HOSTILE.get(shape) or DIGIT_SHAPED[shape]
    contexts = [context.replace("{key}", KEYS[1]).replace("{scheme}", "postgres")
                for context in (*HOSTILE_CONTEXTS, *DIGIT_CONTEXTS, DASHES + "BEGIN " + HEADERS["rsa"] + DASHES + "{h}")]
    room = engine.SIZE_LIMIT - 4096 - sum(len(context) for context in contexts)  # the file fills the size the engine reads
    run = MaskedValue("value", unit * (room // sum(context.count("{h}") for context in contexts) // len(unit)))
    Path(f"limit-{shape}.csv").write_text("\n".join(["cpf,telefone"] + [context.replace("{h}", run.reveal()) for context in contexts]) + "\n")
    code = main(["scan", f"limit-{shape}.csv"], detectors=rules.build(word_required))
    out = capsys.readouterr().out.splitlines()
    assert (code in (0, 1), [line for line in out if ": review: " in line], "review" in out[-1]) == (True, [], False)



# PF6: every rule is linear in its hits (P5's blind reviewer, R-01 and R-02; the owner's four precisions; the expectation of P5, its note of 20:26)

def digit_run(g, size, first=string.digits):
    return g.choice(first) + "".join(g.choice(string.digits) for _ in range(size - 1))


def drawn(make, keeps):
    for _ in range(100_000):
        if keeps(value := make()):
            return value
    raise AssertionError("no value drawn that keeps")


def cpf_run(g):
    return drawn(lambda: (base := digit_run(g, 9)) + digits.cpf_digits(base), lambda v: digits.is_cpf(v) and not digits.phone_shaped(v))


def cnpj_run(g, letters=False, stamp=False):
    def make():
        base = (f"{g.randint(1970, 2099)}{g.randint(1, 12):02d}{g.randint(1, 28):02d}{g.randint(0, 23):02d}{g.randint(0, 59):02d}" if stamp
                else "".join(g.choice(CAPS if letters else string.digits) for _ in range(12)))
        return base + digits.cnpj_digits(base)
    return drawn(make, lambda v: digits.is_cnpj(v) and digits.is_datetime(v) == stamp and any(c.isalpha() for c in v) == letters)


def phone_run(g):
    return drawn(lambda: g.choice(digits.DDDS) + "9" + digit_run(g, 8), lambda v: not digits.equal(v[2:]) and not digits.is_cpf(v))


DENSE = {  # each content rule's hit, after its context word where it has one (the .env file is a path's rule)
    "private_key": ("", lambda g: DASHES + "BEGIN " + HEADERS["rsa"] + DASHES),
    "token": ("", lambda g: "ghp_" + word(g, 24).reveal()),
    "password_assignment": ("", lambda g: f'{KEYS[1]}="{word(g, 12).reveal()}"'),
    "url_credentials": ("", lambda g: "postgres:" + f"//u:{word(g, 10).reveal()}" + "@h.test"),
    "cpf": ("", lambda g: (v := cpf_run(g)) and f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}"),
    "bare_cpf": ("cpf ", cpf_run),
    "bare_phone": ("tel ", phone_run),
    "cnpj": ("", lambda g: (v := cnpj_run(g)) and f"{v[:2]}.{v[2:5]}.{v[5:8]}/{v[8:12]}-{v[12:]}"),
    "bare_cnpj": ("cnpj ", cnpj_run),
    "stamp_cnpj": ("cnpj ", lambda g: cnpj_run(g, stamp=True)),
    "bare_alnum_cnpj": ("cnpj ", lambda g: cnpj_run(g, letters=True)),
    "phone": ("", lambda g: f"({g.choice(digits.DDDS)}) 9{digit_run(g, 4)}-{digit_run(g, 4)}"),
    "email": ("", lambda g: f"{word(g, 6).reveal()}.{word(g, 6).reveal()}" + "@" + f"{word(g, 8).reveal()}.com.br"),
    "home_path": ("", lambda g: "/home/" + "U" + word(g, 7).reveal()),
    "meta_user_id": ("", lambda g: "BR." + digit_run(g, 20)),
}
BRANCHED = ("bare_cpf", "bare_phone", "bare_cnpj", "stamp_cnpj", "bare_alnum_cnpj")  # the rules whose branch changes their work
HEADED = (("stamp_cnpj", False), ("stamp_cnpj", True), ("bare_cpf", True))  # a context by a CSV's header, in each branch that builds one
CELL = 12  # the header cell's letters a value, so that the cell grows with the values


def linear_shape(kind, headed, count):
    """PF6's text of `count` hits of a kind: one line of them, each after its word; or a .csv whose first line is one long
    cell holding the word, then one value a line. Its name and its text, never printed."""
    word_, make = DENSE[kind]
    g = rng("PF6" + kind)
    pool = [make(g) for _ in range(64)]
    values = [pool[n % len(pool)] for n in range(count)]
    if headed:
        return "a.csv", word_.strip() + "_" + "a" * (CELL * count) + "\n" + "\n".join(values) + "\n"
    return "a.txt", " ".join(word_ + value for value in values) + "\n"


def linear_count(kind, headed):
    """n, so that the text of 4n hits is just under the engine's size."""
    from privacy_kit import engine
    name, text = linear_shape(kind, headed, 64)
    return (engine.SIZE_LIMIT - 4096) * 64 // len(text.encode()) // 4


def linear_costs(kind, headed, word_required, count):
    """The search, the branch's rules run in process as the engine's child runs them, and the grouping by line, as the
    parent runs it: the least of three runs of each, in seconds, and the hits."""
    from privacy_kit import rules
    from privacy_kit.findings import content_findings
    name, text = linear_shape(kind, headed, count)
    detectors, search, group = rules.build(word_required), float("inf"), float("inf")
    for _ in range(3):
        start = time.perf_counter()
        hits = [hit for detect in detectors for hit in detect(text, "content", name)]
        middle = time.perf_counter()
        content_findings(name, text, hits)
        search, group = min(search, middle - start), min(group, time.perf_counter() - middle)
    return search, group, len(hits)


GROWTH, GATE = 8, 5.0  # written before the red: linear gives about 4, quadratic about 16; the single file's limit of PLAN.md, 2.3
LINEAR = [(kind, False, branch) for kind in DENSE for branch in ((False, True) if kind in BRANCHED else (False,))] + [
    (kind, True, branch) for kind, branch in HEADED]


@pytest.mark.parametrize("kind, headed, word_required", LINEAR,
                         ids=[f"{kind}-{'header' if headed else 'line'}-{'word' if branch else 'shipped'}" for kind, headed, branch in LINEAR])
def test_every_rule_is_linear_in_its_hits(here, capsys, kind, headed, word_required):  # PF6
    from privacy_kit import engine, rules
    n = linear_count(kind, headed)
    name, text = linear_shape(kind, headed, 4 * n)
    Path(name).write_text(text)
    start = time.perf_counter()
    code = main(["scan", name], detectors=rules.build(word_required))
    gate = time.perf_counter() - start
    out = capsys.readouterr().out.splitlines()
    # the whole gate first: a search that grows past the child's 2 s ends in review there, never stalling this run
    assert (len(text.encode()) < engine.SIZE_LIMIT, gate <= GATE, code, [line for line in out if ": review: " in line]) == (True, True, 1, [])
    small, large = linear_costs(kind, headed, word_required, n), linear_costs(kind, headed, word_required, 4 * n)
    assert (large[2] >= 4 * n, (large[0] + large[1]) / (small[0] + small[1]) <= GROWTH) == (True, True)


ACTIONS = "${{ secrets.X }}"


@pytest.mark.parametrize("line", [KEYS[4] + ': "' + ACTIONS + '"', KEYS[1] + ": " + ACTIONS.replace(" ", ""), KEYS[4] + ": " + ACTIONS],
                         ids=["quoted", "unquoted with no space", "unquoted with its spaces"])
def test_an_actions_expression_passes(here, capsys, line):  # PW15, the expectation of P5, its note of 16:18
    assert scan(capsys, ("ci.yml", line + "\n")) == CLEAN


def test_an_actions_expression_inside_a_longer_value_blocks(here, capsys):  # PW16
    assert scan(capsys, ("ci.yml", KEYS[4] + ': "' + ACTIONS + word(rng("PW16"), 8).reveal() + '"\n')) == found("ci.yml:1: password_assignment")


def test_a_colon_equals_assignment_blocks(here, capsys):  # PW17, the blind reviewer's R-04 (decision 60): Go's, Pascal's, Python's :=
    assert scan(capsys, ("main.go", f'\t{KEYS[1]} := "{word(rng("PW17"), 11).reveal()}"\n')) == found("main.go:1: password_assignment")


def test_an_arrow_after_a_quoted_key_blocks(here, capsys):  # PW18 (decision 60): PHP's array, the JSON key's form
    assert scan(capsys, ("config.php", f"    '{KEYS[1]}' => '{word(rng('PW18'), 11).reveal()}',\n")) == found("config.php:1: password_assignment")


def test_an_arrow_after_a_symbol_blocks(here, capsys):  # PW19 (decision 60): Ruby's hash with a symbol's key
    assert scan(capsys, ("db.rb", f'  :{KEYS[1]} => "{word(rng("PW19"), 11).reveal()}",\n')) == found("db.rb:1: password_assignment")


@pytest.mark.parametrize("name", ("check.js", "db.pl"), ids=("an arrow function", "a bare key"))
def test_an_arrow_after_a_bare_name_passes(here, capsys, name):  # PW20 (decision 60): out of the promise, as P4 left it
    assert scan(capsys, (name, f'  {KEYS[1]} => "{word(rng("PW20" + name), 11).reveal()}",\n')) == CLEAN


def except_first(text):
    """The exceptions list naming one excerpt of k.pem, by its sha256 (PLAN.md, 2.7)."""
    Path(".privacy-kit").mkdir(exist_ok=True)
    Path(".privacy-kit/exceptions.json").write_text(json.dumps(
        [{"path": "k.pem", "type": "private_key", "sha256": hashlib.sha256(text.encode()).hexdigest(), "reason": "a test key"}]))


def test_a_keys_exception_covers_its_block_only(here, capsys):  # PK9, the expectation of P5, its note of 16:18
    g = rng("PK9")
    first, second = key(HEADERS["rsa"], g), key(HEADERS["rsa"], g)
    except_first(first.reveal())
    lines = first.reveal().count("\n") + 1
    assert scan(capsys, ("k.pem", first.reveal() + "\n" + second.reveal() + "\n")) == found(f"k.pem:{lines + 1}: private_key")


def test_a_key_with_no_footer_spans_its_body(here, capsys):  # PK10
    cut = MaskedValue("private_key", key(HEADERS["rsa"], rng("PK10")).reveal().rsplit("\n", 1)[0])
    except_first(cut.reveal())
    assert scan(capsys, ("k.pem", cut.reveal() + "\n")) == CLEAN


# P6: a template's expression as a read (decision 58), and an assignment by index (decision 64)

TEMPLATE = "{{ .Values.x }}"


@pytest.mark.parametrize("name, line", [("values.yaml", KEYS[1] + ': "' + TEMPLATE + '"'),
                                        ("vars.yml", KEYS[4] + ": " + TEMPLATE.replace(" ", ""))],
                         ids=["quoted", "unquoted with no space"])
def test_a_templates_expression_passes(here, capsys, name, line):  # TP1, TP2
    assert scan(capsys, (name, line + "\n")) == CLEAN


def test_a_templates_expression_inside_a_longer_value_blocks(here, capsys):  # TP3
    line = KEYS[1] + ': "' + TEMPLATE + word(rng("TP3"), 8).reveal() + '"'
    assert scan(capsys, ("values.yaml", line + "\n")) == found("values.yaml:1: password_assignment")


def test_a_url_password_that_is_an_expression_passes(here, capsys):  # TP4
    assert scan(capsys, ("db.yaml", "url: postgres:" + "//user:" + TEMPLATE.replace(" ", "") + "@db.test/x\n")) == CLEAN


def indexed(key, value, quote='"', inside="", operator=" = "):
    return f"config[{quote}{key}{quote}{inside}]{operator}{quote}{value}{quote}"


@pytest.mark.parametrize("name, line", [
    ("app.py", lambda v: indexed(KEYS[1], v)),
    ("conf.php", lambda v: "$cfg['db_" + KEYS[1] + "'] = '" + v + "';"),
    ("app.py", lambda v: "os.environ[" + '"' + KEYS[6].upper() + '"' + '] = "' + v + '"'),
    ("app.py", lambda v: indexed(KEYS[4], v, operator=" \t =  ")),
    ("app.js", lambda v: "const c = { [" + '"db_' + KEYS[1] + '"' + ']: "' + v + '" };'),
    ("main.go", lambda v: indexed(KEYS[4], v, operator=" := ")),
    ("conf.php", lambda v: indexed(KEYS[5], v, operator=" => "))],
    ids=["a dictionary", "PHP's array", "os.environ", "spaces after ]", "JavaScript's computed key", ":=", "=>"])
def test_an_assignment_by_index_blocks(here, capsys, name, line):  # IX1, IX2, IX3, IX4, IX9, IX8
    assert scan(capsys, (name, line(word(rng("IX" + name), 12).reveal()) + "\n")) == found(f"{name}:1: password_assignment")


@pytest.mark.parametrize("line", [
    lambda v: "if " + indexed(KEYS[1], v, operator=" == ") + ":",
    lambda v: "config[" + '"' + KEYS[1] + '"' + "] = os.environ[" + '"X"' + "]",
    lambda v: indexed(KEYS[1], "<" + KEYS[1] + ">"),
    lambda v: "config[" + KEYS[1] + '] = "' + v + '"',
    lambda v: indexed(KEYS[1], v, inside=" ")],
    ids=["a comparison", "a read", "a placeholder", "an unquoted key, a variable", "a space before ] (decision 64)"])
def test_these_forms_by_index_pass(here, capsys, line):  # IX5, IX6, IX7, IX10
    assert scan(capsys, ("app.py", line(word(rng("IX-pass"), 12).reveal()) + "\n")) == CLEAN


# PF7 and PF8: PF6's class over the parent's filters, the identities' exception and the exceptions list, with large lists
# from n to 4n (the review tool's ninth; decision 69, the owner's precision; the expectation of P6, its note "The fixes", F8)

def whole_gate(*args):
    """The least of two runs of the kit, in process, in seconds, and the last run's exit code."""
    best, code = float("inf"), None
    for _ in range(2):
        start = time.perf_counter()
        code = main(list(args))
        best = min(best, time.perf_counter() - start)
    return best, code


def identities_text(count):
    g = rng("PF7")
    return "".join(f"Person {n} <{planted.email(g)}>\n" for n in range(count))


def test_the_identities_exception_is_linear_in_the_lists_length(here, capsys):  # PF7
    from privacy_kit import engine
    n = int(engine.SIZE_LIMIT * 0.9) * 64 // len(identities_text(64).encode()) // 4  # 4n's text under the engine's size
    Path(".privacy-kit").mkdir()
    times = []
    for count in (n, 4 * n):
        Path(".privacy-kit/identities").write_text(identities_text(count))
        assert Path(".privacy-kit/identities").stat().st_size < engine.SIZE_LIMIT
        times.append(whole_gate("--no-private-terms", "scan", ".privacy-kit/identities"))
    out = capsys.readouterr().out.splitlines()
    assert (times[1][0] <= GATE, times[1][1], [line for line in out if ": review: " in line], times[1][0] / times[0][0] <= GROWTH) == (
        True, 0, [], True)


def test_the_exceptions_list_is_linear_in_its_length(here, capsys):  # PF8
    g, n = rng("PF8"), 2000
    addresses = [planted.email(g) for _ in range(4 * n)]
    Path(".privacy-kit").mkdir()
    times = []
    for count in (n, 4 * n):
        Path("a.txt").write_text("".join(f"{address}\n" for address in addresses[:count]))
        Path(".privacy-kit/exceptions.json").write_text(json.dumps([
            {"path": "a.txt", "type": "email", "sha256": hashlib.sha256(f"PF8-{k}".encode()).hexdigest(), "reason": "PF8"}
            for k in range(count)]))
        times.append(whole_gate("--no-private-terms", "scan", "a.txt"))
    out = capsys.readouterr().out.splitlines()
    assert (times[1][0] <= GATE, times[1][1], [line for line in out if ": review: " in line], times[1][0] / times[0][0] <= GROWTH) == (
        True, 1, [], True)
