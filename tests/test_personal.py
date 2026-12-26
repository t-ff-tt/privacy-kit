"""The personal data's rules (PLAN.md, 2.2, and its personal data's edges; decisions 10, 14 and 56; the expectation of P5).

Each case writes its files in the test's own folder and runs `kit scan` in process, with the kit's rules or with one
branch's, checking the whole standard output and the exit code. Every value is built at run time from a seeded
generator, its check digits by the generators' own code (evaluation/digits.py), never the kit's, and carried in a
masked value until it is written; no test holds one, and no source line spells a value the rules look for.
"""
import importlib
import random
import string
import subprocess
from pathlib import Path

import pytest

from evaluation import digits
from evaluation.masked import MaskedValue
from privacy_kit.cli import main
from repos import ENVIRONMENT, listed

CLEAN = (0, ["kit: clean: 1 file"])
AT, BACK = "@", "\\"
LETTERS = string.ascii_lowercase


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def personal():
    return importlib.import_module("privacy_kit.personal")


def branch(word):
    """The kit's rules in one branch of the context word."""
    personal()
    return importlib.import_module("privacy_kit.rules").build(word)


def rng(name):
    return random.Random(f"P5:{name}")


def number(g, size, first=string.digits):
    return g.choice(first) + "".join(g.choice(string.digits) for _ in range(size - 1))


def word(g, size=6):
    return "".join(g.choice(LETTERS) for _ in range(size))


def draw(make, keeps, tries=100_000):
    """A value that keeps, drawn at most so many times: a test whose generator never gives one fails, never stalls."""
    for _ in range(tries):
        if keeps(value := make()):
            return value
    raise AssertionError("no value drawn that keeps")


def masked(text):
    return MaskedValue("value", text)


def eleven(g, cpf, phone):
    """11 digits whose labels are exactly these: a valid CPF check digit, and a DDD followed by 9."""
    def make():
        head = g.choice(digits.DDDS) + "9" if phone else number(g, 3)
        base = head + number(g, 9 - len(head))
        return base + (digits.cpf_digits(base) if cpf else number(g, 2))
    return draw(make, lambda v: digits.is_cpf(v) == cpf and digits.phone_shaped(v) == phone)


def dotted(v):
    return f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}"


def fourteen(g, letters=False, date=False):
    """A valid CNPJ: 14 digits (a date and time, if asked, else never one), or twelve capitals and digits with a letter."""
    def make():
        if date:
            base = f"{g.randint(1970, 2099)}{g.randint(1, 12):02d}{g.randint(1, 28):02d}{g.randint(0, 23):02d}{g.randint(0, 59):02d}"
        else:
            base = "".join(g.choice(string.ascii_uppercase + string.digits if letters else string.digits) for _ in range(12))
        return base + digits.cnpj_digits(base)
    return draw(make, lambda v: digits.is_cnpj(v) and digits.is_datetime(v) == date and any(c.isalpha() for c in v) == letters)


def slashed(v):
    return f"{v[:2]}.{v[2:5]}.{v[5:8]}/{v[8:12]}-{v[12:]}"


def mobile(g, first="9"):
    return g.choice(digits.DDDS), draw(lambda: number(g, 9, first), lambda v: not digits.equal(v))


def landline(g, first="23456"):
    return g.choice(digits.DDDS), draw(lambda: number(g, 8, first), lambda v: not digits.equal(v))


def address(g, domain=None):
    return word(g) + "." + word(g) + AT + (domain or word(g) + ".com.br")


def scan(capsys, files, detectors=None):
    """Writes each (name, text) and runs kit scan on them: its exit code and its standard output's lines."""
    for name, text in files:
        Path(name).parent.mkdir(parents=True, exist_ok=True)
        Path(name).write_text(text.reveal() if isinstance(text, MaskedValue) else text, encoding="utf-8")
    code = main(["scan", *[name for name, _ in files]], detectors=detectors)
    return code, capsys.readouterr().out.splitlines()


def one(capsys, text, name="a.txt", detectors=None):
    return scan(capsys, [(name, masked(text))], detectors)


def found(*lines):
    return 1, [*lines, f"kit: blocked: {len(lines)} finding{'s' if len(lines) > 1 else ''}"]


# the kit's check digits (P1's known answers, each base and its digits written apart)

CPF_BASES, CPF_RIGHT = ("123456789", "987654321", "111444777"), ("09", "00", "35")
CNPJ_BASES, CNPJ_RIGHT = ("112223330001", "000000010003", "000000020001", "12ABC34501DE"), ("81", "06", "80", "35")


def bump(digit):
    return str((int(digit) + 1) % 10)


def test_cpf_known_answers():  # KA1
    p = personal()
    good = [p.cpf_valid(b + r) for b, r in zip(CPF_BASES, CPF_RIGHT)]
    first = [p.cpf_valid(b + bump(r[0]) + r[1]) for b, r in zip(CPF_BASES, CPF_RIGHT)]
    second = [p.cpf_valid(b + r[0] + bump(r[1])) for b, r in zip(CPF_BASES, CPF_RIGHT)]
    assert good == [True] * 3
    assert first + second + [p.cpf_valid("1" * 11)] == [False] * 7


def test_cnpj_known_answers():  # KA2
    p = personal()
    good = [p.cnpj_valid(b + r) for b, r in zip(CNPJ_BASES, CNPJ_RIGHT)]
    first = [p.cnpj_valid(b + bump(r[0]) + r[1]) for b, r in zip(CNPJ_BASES, CNPJ_RIGHT)]
    second = [p.cnpj_valid(b + r[0] + bump(r[1])) for b, r in zip(CNPJ_BASES, CNPJ_RIGHT)]
    assert good == [True] * 4
    assert first + second + [p.cnpj_valid("0" * 14), p.cnpj_valid(CNPJ_BASES[3].lower() + CNPJ_RIGHT[3])] == [False] * 10


def test_the_date_and_time_shape():  # KA3
    shapes = [("2026", "1123", "040506"), ("2026", "1323", "040506"), ("2024", "0230", "120000"),
              ("2024", "1123", "240000"), ("1969", "1231", "235959"), ("1970", "0101", "000000"),
              ("2099", "1231", "235959"), ("2100", "0101", "000000"), ("2024", "1123", "1200" + "60")]
    assert [personal().is_datetime("".join(parts)) for parts in shapes] == [True, False, False, False, False, True, True, False, False]


def test_the_67_ddds():  # KA4
    plan = [*range(11, 20), 21, 22, 24, 27, 28, *range(31, 36), 37, 38, *range(41, 50), 51, *range(53, 56),
            *range(61, 70), 71, *range(73, 76), 77, 79, *range(81, 90), *range(91, 100)]
    phone = personal().rules(False)[4]  # through the phone rule, so that the list is checked by the code that reads it
    assert [n for n in range(100) if phone(f"({n:02d}) 9" + "8765-4321", "content", "a.txt")] == plan


# cpf, formatted

def test_a_formatted_cpf_blocks(here, capsys):  # CF1
    v = dotted(eleven(rng("CF1"), True, False))
    assert scan(capsys, [("a.py", masked(f'x = "{v}"\n'))]) == found("a.py:1: cpf")


def test_a_cpf_in_a_sentence(here, capsys):  # CF2
    v = dotted(eleven(rng("CF2"), True, False))
    assert scan(capsys, [("n.md", masked(f"# Title\nthe one {v} here\n"))]) == found("n.md:2: cpf")


@pytest.mark.parametrize("which", ["first", "second"])
def test_a_wrong_check_digit_passes(here, capsys, which):  # CF3
    v = eleven(rng("CF3"), True, False)
    v = v[:9] + (bump(v[9]) + v[10] if which == "first" else v[9] + bump(v[10]))
    assert one(capsys, f"the one {dotted(v)} here\n") == CLEAN


def test_equal_digits_pass(here, capsys):  # CF4
    assert one(capsys, f"the one {dotted('7' * 11)} here\n") == CLEAN


@pytest.mark.parametrize("before, after", [("", "1"), ("1.", "")])  # a letter or a _ beside it hides none since P13c (test_p13c_rules.py)
def test_a_cpf_glued_passes(here, capsys, before, after):  # CF5
    v = dotted(eleven(rng("CF5"), True, False))
    assert one(capsys, f"the one {before}{v}{after} here\n") == CLEAN


@pytest.mark.parametrize("mark", ["(", '"', ",", "/", "-"])
def test_a_cpf_between_separators_blocks(here, capsys, mark):  # CF6
    v = dotted(eleven(rng("CF6"), True, False))
    assert one(capsys, f"the one {mark}{v}{mark} here\n") == found("a.txt:1: cpf")


def test_a_partial_format_passes(here, capsys):  # CF7
    v = eleven(rng("CF7"), True, False)
    assert one(capsys, f"the one {v[:9]}-{v[9:]} here\n") == CLEAN


# bare_11_digits

def test_bare_digits_with_a_cpf_check_digit(here, capsys):  # BE1
    assert one(capsys, f"the one {eleven(rng('BE1'), True, False)} here\n", "n.md") == found("n.md:1: cpf")


def test_bare_digits_shaped_like_a_mobile(here, capsys):  # BE2
    assert one(capsys, f"the one {eleven(rng('BE2'), False, True)} here\n", "n.md") == found("n.md:1: phone")


def test_bare_digits_with_both_labels(here, capsys):  # BE3
    assert one(capsys, f"the one {eleven(rng('BE3'), True, True)} here\n", "n.md") == found("n.md:1: cpf, phone")


@pytest.mark.parametrize("form", ["not a ddd", "eight"])
def test_bare_digits_with_neither(here, capsys, form):  # BE4
    g = rng(f"BE4{form}")
    ddds = [f"{n:02d}" for n in range(10, 100) if f"{n:02d}" not in digits.DDDS]
    make = (lambda: g.choice(ddds) + "9" + number(g, 8)) if form == "not a ddd" else (lambda: g.choice(digits.DDDS) + "8" + number(g, 8))
    v = draw(make, lambda v: not digits.is_cpf(v))
    assert one(capsys, f"the one {v} here\n") == CLEAN


def test_eleven_equal_digits_pass(here, capsys):  # BE5
    assert one(capsys, f"the one {'9' * 11} here\n") == CLEAN


def test_a_mobile_of_one_repeated_number_passes(here, capsys):  # BE6
    g = rng("BE6")
    v = draw(lambda: g.choice(digits.DDDS) + "9" * 9, lambda v: not digits.is_cpf(v))
    assert one(capsys, f"the one {v} here\n") == CLEAN


@pytest.mark.parametrize("before, after", [("a", ""), ("é", ""), ("_", ""), ("1", ""), ("", "a"), ("1.", ""), ("", ".1")])
def test_bare_digits_glued_pass(here, capsys, before, after):  # BE7
    assert one(capsys, f"the one {before}{eleven(rng('BE7'), True, False)}{after} here\n") == CLEAN


@pytest.mark.parametrize("before, after", [("-", "-"), (",", ","), ("/", "/"), (" ", " "), ('"', '"'), ("", ".txt")])
def test_bare_digits_between_separators_block(here, capsys, before, after):  # BE8
    assert one(capsys, f"the one {before}{eleven(rng('BE8'), True, False)}{after} here\n") == found("a.txt:1: cpf")


def test_bare_digits_in_a_path(here, capsys):  # BE9
    assert scan(capsys, [(f"d/{eleven(rng('BE9'), True, False)}.txt", "a line\n")]) == found("d/[cpf].txt: in the path: cpf")


# the branch with the word

@pytest.mark.parametrize("form", ["before", "after"])
def test_the_word_before_and_after(here, capsys, form):  # WB1
    g = rng(f"WB1{form}")
    cpf, phone = eleven(g, True, False), eleven(g, False, True)
    texts = (f"cpf: {cpf}\ntel {phone}\n", f"{cpf} (cpf)\n{phone} (tel)\n")[form == "after"]
    assert one(capsys, texts, "n.md", branch(True)) == found("n.md:1: cpf", "n.md:2: phone")


def test_no_word_passes_in_the_word_branch(here, capsys):  # WB2
    text = f"the one {eleven(rng('WB2'), True, True)} here\n"
    assert one(capsys, text, "n.md", branch(True)) == CLEAN
    assert one(capsys, text, "n.md", branch(False)) == found("n.md:1: cpf, phone")


@pytest.mark.parametrize("form, size, blocks", [("before", 40, True), ("before", 41, False), ("after", 40, True), ("after", 41, False)])
def test_the_forty_characters(here, capsys, form, size, blocks):  # WB3
    v, gap = eleven(rng("WB3"), True, False), " " + "x" * (size - 2) + " "
    text = f"cpf{gap}{v}\n" if form == "before" else f"{v}{gap}cpf\n"
    assert one(capsys, text, "n.md", branch(True)) == (found("n.md:1: cpf") if blocks else CLEAN)


@pytest.mark.parametrize("lead, label", [("cpf_cliente", "cpf"), ("CPF:", "cpf"), ("telefone-1", "phone"), ("cpf2", "cpf"),
                                         ("cpfCliente", "cpf"), ("numeroCpf", "cpf"), ("cpfs", None), ("xcpf", None), ("CPFS", None)])
def test_a_whole_word(here, capsys, lead, label):  # WB4
    text = f"{lead} {eleven(rng('WB4'), True, True)}\n"
    assert one(capsys, text, "n.md", branch(True)) == (found(f"n.md:1: {label}") if label else CLEAN)


@pytest.mark.parametrize("lead, kind", [("CPFCliente", "cpf"), ("CNPJEmpresa", "cnpj_numeric"), ("edtCPFCliente", "cpf")])
def test_an_acronym_before_a_word(here, capsys, lead, kind):  # WB5
    g = rng("WB5")
    v = fourteen(g) if kind == "cnpj_numeric" else eleven(g, True, False)
    assert one(capsys, f"{lead} = {v}\n", "n.md", branch(True)) == found(f"n.md:1: {kind}")


def test_the_edge_only_at_the_ends(here, capsys):  # WB6
    assert [found_word for _, _, found_word in personal().words("meuWhatsApp:")] == ["whats", "whatsapp"]
    ddd, number_ = mobile(rng("WB6"))
    assert one(capsys, f"meuWhatsApp: {ddd}{number_}\n", "n.md", branch(True)) == found("n.md:1: phone")


@pytest.mark.parametrize("lead", ["Cél.", "telefo\u0301ne"])
def test_accents_fold(here, capsys, lead):  # WB7
    ddd, number_ = mobile(rng("WB7"))
    assert one(capsys, f"{lead} {ddd}{number_}\n", "n.md", branch(True)) == found("n.md:1: phone")


def test_a_word_on_another_line(here, capsys):  # WB8
    assert one(capsys, f"cpf\n{eleven(rng('WB8'), True, False)}\n", "n.md", branch(True)) == CLEAN


@pytest.mark.parametrize("lead, label", [("cpf", "cpf"), ("tel", "phone")])
def test_each_label_takes_its_own_word(here, capsys, lead, label):  # WB9
    assert one(capsys, f"{lead} {eleven(rng('WB9'), True, True)}\n", "n.md", branch(True)) == found(f"n.md:1: {label}")


@pytest.mark.parametrize("letters", [False, True])
@pytest.mark.parametrize("lead", ["cnpj ", ""])
def test_cnpj_takes_its_word(here, capsys, letters, lead):  # WB10
    kind = "cnpj_alphanumeric" if letters else "cnpj_numeric"
    text = f"the one {lead}{fourteen(rng('WB10'), letters)} here\n"
    assert one(capsys, text, "n.md", branch(True)) == (found(f"n.md:1: {kind}") if lead else CLEAN)


# a CSV's or a TSV's header (the branch with the word)

def table(g, header, value, separator=",", column=1, lead=None):
    """A header, a row of words, and a row with the value in its column; lead, the first cell of each row."""
    def row():
        return [lead or word(g), word(g), word(g)]
    cells = row()
    cells[column] = value
    return "\n".join([header, separator.join(row()), separator.join(cells)]) + "\n"


def test_the_column_header(here, capsys):  # HD1
    g = rng("HD1")
    assert one(capsys, table(g, "nome,cpf,cidade", eleven(g, True, True)), "t.csv", branch(True)) == found("t.csv:3: cpf")


def test_a_semicolon_header(here, capsys):  # HD2
    g = rng("HD2")
    value = eleven(g, True, True)  # by `;`, the value is under `cpf`; by `,`, under `x`
    text = f"nome;cpf;cidade,x\n{word(g)};{word(g)};{word(g)}\n{word(g)},{word(g)};{value};{word(g)}\n"
    assert one(capsys, text, "t.csv", branch(True)) == found("t.csv:3: cpf")


def test_quotes_hold_a_separator(here, capsys):  # HD3
    g = rng("HD3")
    text = table(g, "nome,cpf,cidade", eleven(g, True, True), lead='"a, b"')  # quotes only in the rows: a split there shifts the column
    assert one(capsys, text, "t.csv", branch(True)) == found("t.csv:3: cpf")


@pytest.mark.parametrize("cell, kind", [("CPF do cliente", "cpf"), ("cpf_cnpj", "cnpj_numeric")])
def test_a_cell_with_more_than_the_word(here, capsys, cell, kind):  # HD4
    g = rng("HD4")
    value = fourteen(g) if kind == "cnpj_numeric" else eleven(g, True, True)
    assert one(capsys, table(g, f"nome,{cell},cidade", value), "t.csv", branch(True)) == found(f"t.csv:3: {kind}")


def test_a_word_over_another_column(here, capsys):  # HD5
    g = rng("HD5")
    assert one(capsys, table(g, "cpf,nome,cidade", eleven(g, True, True), column=2), "t.csv", branch(True)) == CLEAN


def test_a_tsv_in_capitals(here, capsys):  # HD6
    g = rng("HD6")
    ddd, number_ = mobile(g)
    text = f"nome\ttelefone\n{word(g)}\t{ddd}{number_}\n"
    assert one(capsys, text, "T.TSV", branch(True)) == found("T.TSV:2: phone")


def test_a_tie_goes_to_the_comma(here, capsys):  # HD7
    g = rng("HD7")
    text = f"a;cpf,b\n{word(g)};{word(g)},{eleven(g, True, False)}\n"  # by `,`, the value is under `b`; by `;`, under `cpf,b`
    assert one(capsys, text, "t.csv", branch(True)) == CLEAN


def test_a_header_only_in_a_csv_or_tsv(here, capsys):  # HD8
    g = rng("HD8")
    assert one(capsys, table(g, "nome,cpf,cidade", eleven(g, True, True)), "t.txt", branch(True)) == CLEAN


def test_the_header_line_itself(here, capsys):  # HD9
    g = rng("HD9")
    text = f"x,cpf{' ' * 45}{eleven(g, True, False)},y\n{word(g)},{word(g)},{word(g)}\n"  # its own cell holds the word, 46 away
    assert one(capsys, text, "t.csv", branch(True)) == CLEAN


def test_commit_reads_the_whole_csv(here, capsys, monkeypatch):  # HD10
    g = rng("HD10")
    for key, value in ENVIRONMENT.items():  # the identity the commit mode checks from P6 (decision 67)
        monkeypatch.setenv(key, value)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t" + AT + "example.com", "-c", "init.defaultBranch=main"]
    subprocess.run([*git, "init", "-q"], check=True)
    listed(here)
    Path("t.csv").write_text(f"nome,cpf\n{word(g)},{word(g)}\n")
    subprocess.run([*git, "add", "t.csv"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "a"], check=True)
    Path("t.csv").write_text(Path("t.csv").read_text() + MaskedValue("value", f"{word(g)},{eleven(g, True, True)}\n").reveal())
    subprocess.run([*git, "add", "t.csv"], check=True)
    assert (main(["commit"], detectors=branch(True)), capsys.readouterr().out.splitlines()) == found("t.csv:3: cpf")


# cnpj_numeric

def test_a_formatted_cnpj_blocks(here, capsys):  # CN1
    assert one(capsys, f"the one {slashed(fourteen(rng('CN1')))} here\n") == found("a.txt:1: cnpj_numeric")


def test_fourteen_bare_digits_block(here, capsys):  # CN2
    assert one(capsys, f"the one {fourteen(rng('CN2'))} here\n") == found("a.txt:1: cnpj_numeric")


@pytest.mark.parametrize("form", ["first", "second", "zeros formatted", "zeros bare"])
def test_a_cnpj_that_passes(here, capsys, form):  # CN3
    v = fourteen(rng("CN3"))
    v = {"first": v[:12] + bump(v[12]) + v[13], "second": v[:13] + bump(v[13]),
         "zeros formatted": slashed("0" * 14), "zeros bare": "0" * 14}[form]
    assert one(capsys, f"the one {v} here\n") == CLEAN


def test_a_date_and_time_passes(here, capsys):  # CN4
    assert one(capsys, f"the one {fourteen(rng('CN4'), date=True)} here\n") == CLEAN


@pytest.mark.parametrize("word_required", [False, True])
def test_cnpj_near_lifts_the_date(here, capsys, word_required):  # CN5
    text = f"the cnpj {fourteen(rng('CN5'), date=True)} here\n"
    assert one(capsys, text, detectors=branch(word_required)) == found("a.txt:1: cnpj_numeric")


def test_a_formatted_date_blocks(here, capsys):  # CN6
    assert one(capsys, f"the one {slashed(fourteen(rng('CN6'), date=True))} here\n") == found("a.txt:1: cnpj_numeric")


def test_a_second_of_60_is_no_time(here, capsys):  # CN7
    g = rng("CN7")
    make = lambda: f"{g.randint(1970, 2099)}{g.randint(1, 12):02d}{g.randint(1, 28):02d}{g.randint(0, 23):02d}{g.randint(0, 59):02d}"
    base = draw(make, lambda base: digits.cnpj_digits(base) == "6" + "0")
    assert one(capsys, f"the one {base + digits.cnpj_digits(base)} here\n") == found("a.txt:1: cnpj_numeric")


@pytest.mark.parametrize("before, after", [("a", ""), ("", "1"), ("", ".5")])
def test_fourteen_digits_glued_pass(here, capsys, before, after):  # CN8
    assert one(capsys, f"the one {before}{fourteen(rng('CN8'))}{after} here\n") == CLEAN


# cnpj_alphanumeric

def test_a_formatted_alphanumeric_cnpj(here, capsys):  # CA1
    assert one(capsys, f"the one {slashed(fourteen(rng('CA1'), True))} here\n") == found("a.txt:1: cnpj_alphanumeric")


def test_fourteen_bare_characters(here, capsys):  # CA2
    assert one(capsys, f"the one {fourteen(rng('CA2'), True)} here\n") == found("a.txt:1: cnpj_alphanumeric")


@pytest.mark.parametrize("form", ["wrong", "lowercase", "letter last"])
def test_an_alphanumeric_that_passes(here, capsys, form):  # CA3
    v = fourteen(rng("CA3"), True)
    at = next(n for n, c in enumerate(v) if c.isalpha())
    lowered = v[:at] + v[at].lower() + v[at + 1:12]  # its check digits computed over the lowercase letter, so only the case refuses it
    v = {"wrong": v[:13] + bump(v[13]), "lowercase": lowered + digits.cnpj_digits(lowered), "letter last": v[:13] + "Z"}[form]
    assert one(capsys, f"the one {v} here\n") == CLEAN


@pytest.mark.parametrize("before, after", [("a", ""), ("", "Z"), ("_", "")])
def test_alphanumeric_glued_passes(here, capsys, before, after):  # CA4
    assert one(capsys, f"the one {before}{fourteen(rng('CA4'), True)}{after} here\n") == CLEAN


@pytest.mark.parametrize("mark", ['"', ","])
def test_alphanumeric_between_separators(here, capsys, mark):  # CA5
    assert one(capsys, f"the one{mark}{fourteen(rng('CA5'), True)}{mark}here\n") == found("a.txt:1: cnpj_alphanumeric")


# phone

def forms(ddd, n):
    head, tail = n[:-4], n[-4:]
    return {"(DD) N-N": f"({ddd}) {head}-{tail}", "+55 DD N-N": f"+55 {ddd} {head}-{tail}", "DD N-N": f"{ddd} {head}-{tail}",
            "(DD)N-N": f"({ddd}){head}-{tail}", "(DD) NN": f"({ddd}) {n}", "DD-N-N": f"{ddd}-{head}-{tail}", "DD NN": f"{ddd} {n}",
            "+55 (DD) N-N": f"+55 ({ddd}) {head}-{tail}", "+55-DD-N-N": f"+55-{ddd}-{head}-{tail}", "+55DDNN": f"+55{ddd}{n}",
            "(DD) 9 N-N": f"({ddd}) {n[0]} {n[1:5]}-{tail}", "(DD) N N": f"({ddd}) {head} {tail}", "+55(DD)N-N": f"+55({ddd}){head}-{tail}"}


@pytest.mark.parametrize("form, first, size", [("(DD) N-N", "9", 9), ("(DD) N-N", "2", 8), ("+55 DD N-N", "9", 9), ("DD N-N", "9", 9),
                                               ("(DD) N-N", "7", 9)])
def test_the_plans_shapes(here, capsys, form, first, size):  # PH1
    ddd, n = (mobile if size == 9 else landline)(rng(f"PH1{form}{first}"), first)
    assert one(capsys, f"the one {forms(ddd, n)[form]} here\n") == found("a.txt:1: phone")


@pytest.mark.parametrize("form", ["(DD)N-N", "(DD) NN", "DD-N-N", "DD NN", "+55 (DD) N-N", "+55-DD-N-N", "+55DDNN", "(DD) 9 N-N",
                                  "(DD) N N", "+55(DD)N-N"])
def test_the_common_forms(here, capsys, form):  # PH2; E.164 with a mobile starting 7, which the forms with 55 glued do not take
    g = rng(f"PH2{form}")
    ddd, n = landline(g) if form == "(DD) N N" else mobile(g, "7" if form == "+55DDNN" else "9")
    assert one(capsys, f"the one {forms(ddd, n)[form]} here\n") == found("a.txt:1: phone")


@pytest.mark.parametrize("size", [13, 12])
def test_fifty_five_glued(here, capsys, size):  # PH3
    ddd, n = mobile(rng("PH3")) if size == 13 else landline(rng("PH3"))
    assert one(capsys, f"the one 55{ddd}{n} here\n") == found("a.txt:1: phone")


@pytest.mark.parametrize("form", ["eight after the ddd", "twelve from 7", "not a ddd"])
def test_fifty_five_glued_that_passes(here, capsys, form):  # PH4
    g = rng(f"PH4{form}")
    ddd = g.choice([f"{n}" for n in range(10, 100) if f"{n}" not in digits.DDDS]) if form == "not a ddd" else g.choice(digits.DDDS)
    rest = {"eight after the ddd": "8" + number(g, 8), "twelve from 7": number(g, 8, "7"), "not a ddd": "9" + number(g, 8)}[form]
    assert one(capsys, f"the one 55{ddd}{rest} here\n") == CLEAN


@pytest.mark.parametrize("form", ["not a ddd", "eight from 7", "nine from 5"])
def test_a_phone_that_passes(here, capsys, form):  # PH5
    g = rng(f"PH5{form}")
    ddd = g.choice([f"{n}" for n in range(10, 100) if f"{n}" not in digits.DDDS]) if form == "not a ddd" else g.choice(digits.DDDS)
    n = {"not a ddd": number(g, 9, "9"), "eight from 7": number(g, 8, "7"), "nine from 5": number(g, 9, "5")}[form]
    assert one(capsys, f"the one ({ddd}) {n[:-4]}-{n[-4:]} here\n") == CLEAN


@pytest.mark.parametrize("form", ["nines", "its own"])
def test_a_number_of_one_repeated_digit_passes(here, capsys, form):  # PH6
    g = rng("PH6")
    ddd = draw(lambda: g.choice(digits.DDDS), lambda d: d[0] != d[1]) if form == "nines" else "22"
    n = "9" * 9 if form == "nines" else "2" * 8
    assert one(capsys, f"the one ({ddd}) {n[:-4]}-{n[-4:]} here\n") == CLEAN


@pytest.mark.parametrize("form", ["dots", "0xx", "0"])
def test_the_forms_left_out(here, capsys, form):  # PH7
    ddd, n = mobile(rng(f"PH7{form}"))
    text = {"dots": f"{ddd}.{n[:5]}.{n[5:]}", "0xx": f"0xx{ddd} {n[:5]}-{n[5:]}", "0": f"0{ddd} {n[:5]}-{n[5:]}"}[form]
    assert one(capsys, f"the one {text} here\n") == CLEAN


@pytest.mark.parametrize("before, after", [("a", ""), ("", "1")])
def test_a_phone_glued_passes(here, capsys, before, after):  # PH8
    ddd, n = mobile(rng("PH8"))
    assert one(capsys, f"the one {before}{ddd} {n[:5]}-{n[5:]}{after} here\n") == CLEAN


def test_ten_bare_digits_pass(here, capsys):  # PH9
    ddd, n = landline(rng("PH9"))
    assert one(capsys, f"the one {ddd}{n} here\n") == CLEAN


def test_bare_mobile_digits_stay_bare(here, capsys):  # PH10
    assert one(capsys, f"the one {eleven(rng('PH10'), False, True)} here\n", detectors=branch(True)) == CLEAN


# email

def test_an_address_blocks(here, capsys):  # EM1
    assert scan(capsys, [("a.py", masked(f'to = "{address(rng("EM1"))}"\n'))]) == found("a.py:1: email")


RESERVED = ["example.com", "example.net", "example.org", "{w}.example.com", "{w}.test", "{w}.example", "{w}.invalid",
            "{w}.localhost", "EXAMPLE.COM", "{w}.TEST"]


@pytest.mark.parametrize("domain", RESERVED)
def test_reserved_domains_pass(here, capsys, domain):  # EM2
    g = rng(f"EM2{domain}")
    assert one(capsys, f"to {address(g, domain.format(w=word(g)))} now\n") == CLEAN


@pytest.mark.parametrize("domain", ["myexample.com", "example.com.br"])
def test_a_reserved_domain_at_a_labels_edge(here, capsys, domain):  # EM3
    assert one(capsys, f"to {address(rng('EM3'), domain)} now\n") == found("a.txt:1: email")


@pytest.mark.parametrize("domain", ["localhost", "server"])
def test_a_domain_with_no_dot(here, capsys, domain):  # EM4: localhost, the reserved top-level itself; and a host with no dot
    assert one(capsys, f"to {address(rng('EM4'), domain)} now\n") == CLEAN


@pytest.mark.parametrize("form", ["password", "user"])
def test_a_urls_user_is_no_email(here, capsys, form):  # EM5
    g = rng(f"EM5{form}")
    user = word(g) + (":" + "changeme" if form == "password" else "")
    assert one(capsys, "url = postgres:" + f"//{user}{AT}{word(g)}.com.br/x\n") == CLEAN


@pytest.mark.parametrize("user, tail, blocks", [("git", ":org/repo.git", False), ("git", ": the sentence", True), ("other", ":org/repo", True)])
def test_gits_ssh_remote(here, capsys, user, tail, blocks):  # EM6
    g = rng("EM6")
    text = f"remote {'git' if user == 'git' else word(g)}{AT}{word(g)}.com.br{tail}\n"
    assert one(capsys, text) == (found("a.txt:1: email") if blocks else CLEAN)


def test_mailto_is_an_email(here, capsys):  # EM7
    assert one(capsys, f"[write](mailto:{address(rng('EM7'))})\n", "a.md") == found("a.md:1: email")


def test_an_address_in_a_path(here, capsys):  # EM8
    assert scan(capsys, [(f"d/{address(rng('EM8'))}/x.txt", "a line\n")]) == found("d/[email]/x.txt: in the path: email")


@pytest.mark.parametrize("after_the_host", ["?email=", "#"], ids=["query", "fragment"])
def test_an_address_after_a_urls_authority_blocks(here, capsys, after_the_host):  # EM9, the blind reviewer's R-03
    g = rng("EM9" + after_the_host)  # a URL with no path: its authority ends at ? or #, so the @ after them is no user's
    assert one(capsys, "link https:" + f"//{word(g)}.com.br{after_the_host}{address(g)}\n") == found("a.txt:1: email")


# home_path

def home(g, form):
    name = word(g).capitalize()
    return {"users": "/" + "Users/" + name + "/x", "home": "/" + "home/" + name + "/x", "drive": "C:" + BACK + "Users" + BACK + name,
            "doubled": "C:" + BACK * 2 + "Users" + BACK * 2 + name, "slash": "C:/" + "Users/" + name,
            "lowercase": "c:" + BACK + "users" + BACK + name.lower(), "wsl": "/mnt/c/" + "Users/" + name,
            "gitbash": "/c/" + "Users/" + name, "cygwin": "/cygdrive/c/" + "Users/" + name,
            "file": "file:" + "//" + "/Users/" + name, "file drive": "file:" + "///C:/" + "Users/" + name}[form]


@pytest.mark.parametrize("form", ["users", "home", "drive", "doubled", "slash", "lowercase"])
def test_a_home_path_blocks(here, capsys, form):  # HP1
    assert one(capsys, f"path = {home(rng('HP1'), form)}\n") == found("a.txt:1: home_path")


@pytest.mark.parametrize("form", ["wsl", "gitbash", "cygwin"])
def test_a_drive_as_a_folder(here, capsys, form):  # HP2
    assert one(capsys, f"path = {home(rng('HP2'), form)}\n") == found("a.txt:1: home_path")


@pytest.mark.parametrize("form", ["file", "file drive"])
def test_a_file_url(here, capsys, form):  # HP3
    assert one(capsys, f"[open]({home(rng('HP3'), form)})\n", "a.md") == found("a.md:1: home_path")


@pytest.mark.parametrize("lead", ["app", "https:" + "//site.com.br", "~", "x", "."])
def test_not_where_a_path_starts(here, capsys, lead):  # HP4
    g = rng("HP4")
    tail = ("/" + "Users/" if lead == "x" else "/" + "home/") + word(g)
    assert one(capsys, f"path = {lead}{tail}\n") == CLEAN


@pytest.mark.parametrize("form, blocks", [("users", False), ("home", False), ("windows", True)])
def test_the_case_of_users_and_home(here, capsys, form, blocks):  # HP5
    name = word(rng("HP5"))
    text = {"users": "/" + "users/" + name, "home": "/" + "HOME/" + name, "windows": "C:" + BACK + "USERS" + BACK + name}[form]
    assert one(capsys, f"path = {text}\n") == (found("a.txt:1: home_path") if blocks else CLEAN)


@pytest.mark.parametrize("folder, name, blocks", [("home", "ubuntu", False), ("home", "node", False), ("home", "vscode", False),
                                                  ("home", "runner", False), ("Users", "Shared", False), ("Users", "runner", False),
                                                  ("home", "Ubuntu", True), ("home", "node" + "x", True), ("Users", "shared", True)])
def test_the_fixed_list(here, capsys, folder, name, blocks):  # HP6
    assert one(capsys, f"path = /{folder}/{name}/x\n") == (found("a.txt:1: home_path") if blocks else CLEAN)


@pytest.mark.parametrize("name, blocks", [("Public", False), ("Default", False), ("Default User", False), ("ALL USERS", False),
                                          ("runneradmin", False), ("Public" + "x", True)])
def test_windows_names_that_pass(here, capsys, name, blocks):  # HP7
    text = "C:" + BACK + "Users" + BACK + name + BACK + "x"
    assert one(capsys, f"path = {text}\n") == (found("a.txt:1: home_path") if blocks else CLEAN)


@pytest.mark.parametrize("name", ["<user>", "$USER", "${USER}", "%USERNAME%", "{user}", "windows"])
def test_placeholders_pass(here, capsys, name):  # HP8
    text = "C:" + BACK + "Users" + BACK + "%USERNAME%" if name == "windows" else "/" + "home/" + name + "/x"
    assert one(capsys, f"path = {text}\n") == CLEAN


# the branch the kit ships

def test_the_branch_is_the_measures():  # BR1
    record = Path(__file__).resolve().parent.parent / "docs" / "method" / "P5" / "corpus-measure.txt"
    verdict = [line for line in record.read_text().splitlines() if line.startswith("the branch: ")]
    assert verdict in (["the branch: without the word"], ["the branch: with the word"])
    shipped = [rule.word_required for rule in importlib.import_module("privacy_kit.rules").RULES if hasattr(rule, "word_required")]
    assert shipped == [verdict == ["the branch: with the word"]] * 3  # the kit's rules, as it ships, in the measure's branch
