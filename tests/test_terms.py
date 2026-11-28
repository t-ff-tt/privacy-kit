"""The private terms (PLAN.md, 2.5; decisions 11, 43, 66 and 67), the configuration (doubt 18) and the suite out of the
owner's list (the expectation of P6, C, F and K).

Each case runs the kit in process from a folder of its own, with a fake terms list built at run time from a seeded
generator, of consonants only, so that no term is an English word of the kit's own files; no test reads the owner's list,
since every test's home folder is its own (tests/conftest.py). Each checks the whole standard output and its exit code,
and the standard error's lines where the case is about them.
"""
import os
import pwd
import random
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import pytest

from evaluation import planted
from privacy_kit.cli import main
from repos import IDENTITY, listed

CONSONANTS = "bcdfghjklmnpqrstvwxz"
DEFAULT_SHOWN = "~/.config/privacy-kit/private-terms.txt"
OFF_DEFAULT = f"kit: private terms: off: no list at {DEFAULT_SHOWN}"
OFF_FLAG = "kit: private terms: off: --no-private-terms"
MISSING = f"{DEFAULT_SHOWN}: review: the private terms list is missing, and this repository requires it; write it, one term a line"
EMPTY = "{}: review: the private terms list is empty; write one term a line"
UNREADABLE = "{}: review: the private terms list is unreadable; make it readable"
CLEAN = "kit: clean: 1 file"
REVIEW_ONE = "kit: review: 1 file"


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def term(name, size=7):
    g = random.Random(f"P6:{name}")
    return "".join(g.choice(CONSONANTS) for _ in range(size))


def write(name, text):
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(text)


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out.splitlines(), out.err.splitlines()


def scan(capsys, files, listing=None, flag=None):
    """Writes each (name, text), and the list at list.txt when given; runs kit scan with --terms list.txt, or the flag."""
    for name, text in files:
        write(name, text)
    if listing is not None:
        write("list.txt", listing)
    flags = [flag] if flag else ["--terms", "list.txt"] if listing is not None else []
    return run(capsys, *flags, "scan", *[name for name, _ in files])


def found(*lines):
    return [*lines, f"kit: blocked: {len(lines)} finding{'s' if len(lines) > 1 else ''}"]


def test_a_term_in_a_content_blocks(here, capsys):  # PT1
    t = term("PT1")
    code, out, _ = scan(capsys, [("notes.md", f"one\nsee {t} here\n")], f"{t}\n")
    assert (code, out) == (1, found("notes.md:2: private_term"))


def test_a_term_in_a_path_blocks(here, capsys):  # PT2
    t = term("PT2")
    code, out, _ = scan(capsys, [(f"docs/{t}-notes.md", "one\n")], f"{t}\n")
    assert (code, out) == (1, found("docs/[private_term]-notes.md: in the path: private_term"))


ACCENTED = "ã"


@pytest.mark.parametrize("listed_form, text_form", [("accented capital", "plain lower"), ("plain lower", "accented capital")])
def test_accents_and_case_are_ignored(here, capsys, listed_form, text_form):  # PT4
    base = term("PT4")
    forms = {"accented capital": (base[:3] + ACCENTED + base[3:]).upper(), "plain lower": base[:3] + "a" + base[3:]}
    code, out, _ = scan(capsys, [("a.txt", f"x {forms[text_form]} y\n")], forms[listed_form] + "\n")
    assert (code, out) == (1, found("a.txt:1: private_term"))


def decomposed(text):
    return unicodedata.normalize("NFD", text)


@pytest.mark.parametrize("listed_nfd", [False, True], ids=["term NFC, text NFD", "term NFD, text NFC"])
def test_nfc_and_nfd_match_in_a_content_and_a_path(here, capsys, listed_nfd):  # PT5 (decision 43)
    base = term("PT5")
    word = base[:3] + ACCENTED + base[3:]
    listed_form, text_form = (decomposed(word), word) if listed_nfd else (word, decomposed(word))
    code, out, _ = scan(capsys, [("a.txt", f"x {text_form} y\n"), (f"{text_form}.md", "one\n")], listed_form + "\n")
    assert (code, out) == (1, found("a.txt:1: private_term", "[private_term].md: in the path: private_term"))


def test_a_whole_word_term_inside_a_longer_word_passes(here, capsys):  # PT6
    t = term("PT6")
    code, out, _ = scan(capsys, [("a.txt", f"a{t}b and {t}s\n")], f"word:{t}\n")
    assert (code, out) == (0, [CLEAN])


@pytest.mark.parametrize("after", ["_x", "-x", "2", "More"], ids=["underscore", "hyphen", "digit", "camelCase"])
def test_a_whole_word_term_ends_at_a_non_letter_or_a_case_step(here, capsys, after):  # PT7
    t = term("PT7")
    code, out, _ = scan(capsys, [("a.txt", f"see {t}{after} here\n")], f"word:{t}\n")
    assert (code, out) == (1, found("a.txt:1: private_term"))


def test_a_term_with_no_mark_is_a_substring(here, capsys):  # PT8
    t = term("PT8")
    code, out, _ = scan(capsys, [("a.txt", f"a{t}b\n")], f"{t}\n")
    assert (code, out) == (1, found("a.txt:1: private_term"))


def test_comments_blanks_and_spaces_around_a_term(here, capsys):  # PT9
    commented, spaced = term("PT9a"), term("PT9b")
    listing = f"\n   # {commented}\n\n  {spaced}  \n"
    code, out, _ = scan(capsys, [("a.txt", f"# {commented}\n"), ("b.txt", f"x{spaced}y\n")], listing)  # a.txt holds the comment's text
    assert (code, out) == (1, found("b.txt:1: private_term"))


def test_no_list_turns_the_check_off_with_a_line(here, capsys):  # PT10
    t = term("PT10")
    code, out, err = scan(capsys, [("a.txt", f"{t}\n")])
    assert (code, out, err) == (0, [CLEAN], [OFF_DEFAULT])


def test_a_missing_list_that_the_repository_requires_is_review(here, capsys):  # PT11
    write(".privacy-kit/config.toml", 'private_terms = "required"\n')
    code, out, err = scan(capsys, [("a.txt", "one\n")])
    assert (code, out) == (3, [MISSING, REVIEW_ONE])


def test_a_list_of_comments_and_blanks_only_is_empty(here, capsys):  # PT12
    code, out, _ = scan(capsys, [("a.txt", "one\n")], "# a comment\n\n   \n")
    assert (code, out) == (3, [EMPTY.format("list.txt"), REVIEW_ONE])


def test_an_unreadable_list_is_review(here, capsys):  # PT13
    Path("list.txt").mkdir()
    write("a.txt", "one\n")
    code, out, _ = run(capsys, "--terms", "list.txt", "scan", "a.txt")
    assert (code, out) == (3, [UNREADABLE.format("list.txt"), REVIEW_ONE])


def default_list(home, text):
    path = home / ".config" / "privacy-kit" / "private-terms.txt"
    path.parent.mkdir(parents=True)
    path.write_text(text)
    return path


def test_no_private_terms_reads_no_list(here, capsys, own_home):  # PT14
    t = term("PT14")
    default_list(own_home, f"{t}\n")
    code, out, err = scan(capsys, [("a.txt", f"{t}\n")], flag="--no-private-terms")
    assert (code, out, err) == (0, [CLEAN], [OFF_FLAG])


def test_the_terms_flag_reads_that_file(here, capsys, own_home):  # PT15
    in_default, in_flag = term("PT15a"), term("PT15b")
    default_list(own_home, f"{in_default}\n")
    code, out, _ = scan(capsys, [("a.txt", f"{in_default}\n"), ("b.txt", f"{in_flag}\n")], f"{in_flag}\n")
    assert (code, out) == (1, found("b.txt:1: private_term"))


def test_a_term_is_never_printed(here, capsys):  # PT16
    t = term("PT16", 9)
    code, out, err = scan(capsys, [(f"{t}/a.txt", f"{t}\n")], f"{t}\n")
    printed = "\n".join(out + err).lower()
    assert (code, t in printed, "*" * len(t) in printed, "x" * len(t) in printed) == (1, False, False, False)


def identity_with(t):
    return f"{t.capitalize()} Test <{t}" + "@" + "corp-mail" + ".io>"


def test_a_term_inside_a_listed_identity_passes_in_its_file(here, capsys):  # PT17
    t = term("PT17")
    code, out, _ = scan(capsys, [(".privacy-kit/identities", f"# the identities\n{identity_with(t)}\n{IDENTITY}\n")], f"{t}\n")
    assert (code, out) == (0, [CLEAN])


def test_a_term_outside_a_listed_identity_blocks(here, capsys):  # PT18
    t = term("PT18")
    code, out, _ = scan(capsys, [(".privacy-kit/identities", f"# for {t}\n{IDENTITY}\n"), ("a.txt", f"{identity_with(t)}\n")], f"{t}\n")
    assert (code, out) == (1, found(".privacy-kit/identities:1: private_term", "a.txt:1: email, private_term"))


def message_run(capsys, folder, message, listing):
    write("msg.txt", message)
    write("list.txt", listing)
    return run(capsys, "--terms", "list.txt", "hook", "commit-msg", "--", "msg.txt")


@pytest.fixture
def repo(here, monkeypatch):
    for key, value in {"GIT_AUTHOR_NAME": "Kit Test", "GIT_AUTHOR_EMAIL": "kit@example.com",
                       "GIT_COMMITTER_NAME": "Kit Test", "GIT_COMMITTER_EMAIL": "kit@example.com"}.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(here.parent))
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q"], check=True)
    return here


def test_a_term_in_the_message_blocks(repo, capsys):  # PT3
    t = term("PT3")
    listed(repo)
    code, out, _ = message_run(capsys, repo, f"A subject\n\nsee {t} here\n", f"{t}\n")
    assert (code, out) == (1, found("message:3: private_term"))


def test_nfc_and_nfd_match_in_the_message(repo, capsys):  # PT5, the message's place
    base = term("PT5m")
    word = base[:3] + ACCENTED + base[3:]
    listed(repo)
    code, out, _ = message_run(capsys, repo, f"A subject {decomposed(word)}\n", word + "\n")
    assert (code, out) == (1, found("message:1: private_term"))


def test_a_term_inside_a_listed_trailer_passes(repo, capsys):  # PT19
    t = term("PT19")
    listed(repo, IDENTITY, identity_with(t))
    code, out, _ = message_run(capsys, repo, f"A subject\n\nA body.\n\nCo-authored-by: {identity_with(t)}\n", f"{t}\n")
    assert (code, out) == (0, ["kit: clean: the message"])


def test_a_listed_identity_on_an_ordinary_line_blocks(repo, capsys):  # PT20
    t = term("PT20")
    listed(repo, IDENTITY, identity_with(t))
    code, out, _ = message_run(capsys, repo, f"A subject\n\nwith {identity_with(t)} here\n", f"{t}\n")
    assert (code, out) == (1, found("message:3: email, private_term"))


def test_a_term_is_matched_literally(here, capsys):  # PT21
    t = term("PT21")
    pattern = t[:2] + ".*(" + t[2:]
    code, out, _ = scan(capsys, [("a.txt", f"{t[:2]}ab{t[2:]}\n"), ("b.txt", f"x{pattern}y\n")], pattern + "\n")
    assert (code, out) == (1, found("b.txt:1: private_term"))


HOSTILE = ("_", "-", ".", "x", "*", " ")
GROWTH, GATE = 8, 5.0  # PF6's, written before P5's red; the terms' rule takes them as they are


@pytest.mark.parametrize("shape", HOSTILE)
def test_the_terms_rule_ends_on_hostile_lines(here, capsys, shape):  # PT22, PF3's class with 25 terms
    listing = "".join(f"{term(f'PT22-{n}')}\n" for n in range(25)) + "word:" + term("PT22-word") + "\n"
    write("list.txt", listing)
    write(f"hostile-{len(shape)}.txt", (shape * 3000 + "a") * 1 + "\n" + term("PT22-0") + "\n")
    code, out, _ = run(capsys, "--terms", "list.txt", "scan", f"hostile-{len(shape)}.txt")
    assert (code, [line for line in out if ": review: " in line]) == (1, [])


@pytest.mark.parametrize("shape", HOSTILE)
def test_the_terms_rule_ends_at_the_engines_size(here, capsys, shape):  # PT24, PF5's class
    from privacy_kit import engine
    write("list.txt", "".join(f"{term(f'PT24-{n}')}\n" for n in range(25)))
    line = shape * 4000 + "a\n"
    write("big.txt", line * ((engine.SIZE_LIMIT - 4096) // len(line)))
    code, out, _ = run(capsys, "--terms", "list.txt", "scan", "big.txt")
    assert (code, out) == (0, [CLEAN])


def costs(detector, text):
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        hits = detector(text, "content", "a.txt")
        best = min(best, time.perf_counter() - start)
    return best, len(hits)


def test_the_terms_rule_is_linear_in_its_hits(here, capsys):  # PT25, PF6's class: a line of n and of 4n of its own hits
    from privacy_kit import engine, terms
    listed_terms = [term(f"PT22L-{n}") for n in range(25)]
    write("list.txt", "".join(f"{t}\n" for t in listed_terms[:-1]) + f"word:{listed_terms[-1]}\n")
    detector = terms.PrivateTerms(terms.parse(Path("list.txt").read_bytes()))
    unit = " ".join(listed_terms) + " "
    n = (engine.SIZE_LIMIT - 4096) // len(unit) // 4
    write("a.txt", unit * 4 * n + "\n")
    start = time.perf_counter()
    code = main(["--terms", "list.txt", "scan", "a.txt"])
    gate = time.perf_counter() - start
    out = capsys.readouterr().out.splitlines()
    small, large = costs(detector, unit * n), costs(detector, unit * 4 * n)
    assert (gate <= GATE, code, [line for line in out if ": review: " in line], large[1] >= 4 * n * 25,
            large[0] / small[0] <= GROWTH) == (True, 1, [], True, True)


# the configuration (doubt 18; decision 66)


@pytest.mark.parametrize("config", [None, "", "# a comment\n"], ids=["no file", "empty", "no key"])
def test_no_configuration_leaves_the_list_optional(here, capsys, config):  # CF2
    if config is not None:
        write(".privacy-kit/config.toml", config)
    code, out, err = scan(capsys, [("a.txt", "one\n")])
    assert (code, out, err) == (0, [CLEAN], [OFF_DEFAULT])


def test_no_private_terms_wins_over_required(here, capsys):  # PT23
    write(".privacy-kit/config.toml", 'private_terms = "required"\n')
    code, out, err = scan(capsys, [("a.txt", f"{term('PT23')}\n")], flag="--no-private-terms")
    assert (code, out, err) == (0, [CLEAN], [OFF_FLAG])


def test_an_unknown_key_ends_before_any_search(here, capsys):  # CF7 (doubt 18's answer); AF: a mark tells a search
    from canary import Marks
    write(".privacy-kit/config.toml", 'private_terms = "required"\nwhatever = 1\n')
    value = planted.token(random.Random("P6:CF7"), "ghp_")
    write("a.txt", f"key {value.reveal()}\n")
    code = main(["scan", "a.txt"], detectors=[Marks(str(here / "searched"))])
    out = capsys.readouterr()
    assert (code, out.out, out.err.splitlines(), (here / "searched").exists()) == (
        4, "", ["kit: .privacy-kit/config.toml: a key other than private_terms"], False)


def test_required_with_a_list_present(here, capsys):  # CF1
    write(".privacy-kit/config.toml", 'private_terms = "required"\n')
    code, out, err = scan(capsys, [("a.txt", "one\n")], f"{term('CF1')}\n")
    assert (code, out, err) == (0, [CLEAN], [])


@pytest.mark.parametrize("config, line", [
    ('private_terms = "required"\nother = 1\n', "a key other than private_terms"),
    ('private_terms = "optional"\n', 'private_terms can only be "required"'),
    ("private_terms = true\n", 'private_terms can only be "required"'),
    ("private_terms = \n", "not TOML")], ids=["another key", "another value", "a boolean", "not TOML"])
def test_anything_else_in_the_configuration_is_exit_4(here, capsys, config, line):  # CF3, CF4, CF5
    write(".privacy-kit/config.toml", config)
    code, out, err = scan(capsys, [("a.txt", "one\n")])
    assert (code, out, err) == (4, [], [f"kit: .privacy-kit/config.toml: {line}"])


def test_the_commit_mode_reads_the_index_configuration(repo, capsys):  # CF6
    listed(repo)
    write(".privacy-kit/config.toml", 'private_terms = "required"\n')
    subprocess.run(["git", "add", "--", ".privacy-kit/config.toml"], check=True)
    write(".privacy-kit/config.toml", "")  # the working folder's says nothing; the index's requires the list
    code, out, _ = run(capsys, "commit")
    assert (code, out) == (3, [MISSING, "kit: review: 1 file"])


# the suite out of the owner's list (K)


def test_the_suite_runs_in_the_tests_own_home(own_home):  # HM1: the conftest's folder, never the account's
    from privacy_kit import terms
    account = pwd.getpwuid(os.getuid()).pw_dir  # pwd ignores HOME
    child = subprocess.run([sys.executable, "-c", "import os; print(os.environ['HOME'])"], capture_output=True, text=True)
    assert (os.environ["HOME"] == str(own_home), str(own_home) != account, child.stdout.strip() == str(own_home),
            terms.default_path() == own_home / ".config" / "privacy-kit" / "private-terms.txt") == (True, True, True, True)


def kit_process(*args):
    """The kit as a process, from the current folder, with the repository's src on its path."""
    src = str(Path(__file__).resolve().parent.parent / "src")
    done = subprocess.run([sys.executable, "-m", "privacy_kit", *args], env={**os.environ, "PYTHONPATH": src},
                          capture_output=True, text=True)
    return done.returncode, done.stdout.splitlines(), done.stderr.splitlines()


def test_a_run_with_no_flag_finds_no_list_in_the_suite(here, capsys):  # HM2, in process and in a subprocess
    write("a.txt", "one\n")
    assert (run(capsys, "scan", "a.txt"), kit_process("scan", "a.txt")) == ((0, [CLEAN], [OFF_DEFAULT]),) * 2


def test_the_default_list_follows_the_home_folder(here, capsys, own_home):  # HM3, in process and in a subprocess
    t = term("HM3")
    default_list(own_home, f"{t}\n")
    write("a.txt", f"{t}\n")
    assert (run(capsys, "scan", "a.txt"), kit_process("scan", "a.txt")) == ((1, found("a.txt:1: private_term"), []),) * 2


def test_the_suite_runs_in_the_tests_own_folder(own_folder):  # HM4: never in the repository, whose config.toml requires the list
    from privacy_kit import cli
    root = Path(__file__).resolve().parent.parent
    from conftest import OwnConfigReached
    try:  # the guard of the repository's own configuration (tests/conftest.py) refuses it, a result like any other here
        configuration = cli.required_by(cli.list_on_disk(cli.CONFIGURATION))
    except OwnConfigReached as error:  # the guard's own class alone (decision 88)
        configuration = type(error).__name__
    assert (Path.cwd() == own_folder, Path.cwd() != root, root not in Path.cwd().parents, configuration) == (
        True, True, True, False)  # the scan mode reads none here


# the fixes of the blind reviewer's and the review tool's findings (the expectation of P6, its note "The fixes"; decision 69)


def test_an_exception_never_lifts_a_term(here, capsys):  # EX-T1 (R-01): an exception of the type private_term is refused
    import hashlib
    import json
    t = term("EX-T1")
    write(".privacy-kit/exceptions.json", json.dumps([
        {"path": "a.txt", "type": "private_term", "sha256": hashlib.sha256(t.encode()).hexdigest(), "reason": "EX-T1"},
        {"path": f"{t}.md", "type": "private_term", "sha256": hashlib.sha256(t.encode()).hexdigest(), "reason": "EX-T1"}]))
    code, out, err = scan(capsys, [("a.txt", f"one\n{t} here\n"), (f"{t}.md", "one\n")], f"{t}\n")
    assert (code, out, err, t in "\n".join(out + err)) == (
        4, [], ["kit: .privacy-kit/exceptions.json: exception 1: of the type private_term, which no exception lifts (PLAN.md, 2.5)"], False)


def bordered(name):
    """A fake term whose first and last letters are alike, so that its occurrences can overlap."""
    t = term(name, 5)
    return t + t[0]


def test_a_whole_word_is_found_behind_an_overlapping_occurrence(here, capsys):  # PT26 (the tool's second)
    t = bordered("PT26")
    glued = "z" + t[:-1] + t.capitalize()  # the first occurrence, glued to the letter before it, overlaps the camelCase one
    code, out, _ = scan(capsys, [("a.txt", f"see {glued} here\n"), (f"{glued}.md", "one\n")], f"word:{t}\n")
    assert (code, out) == (1, found("a.txt:1: private_term", f"z{t[:-1]}[private_term].md: in the path: private_term"))
    from privacy_kit import terms
    assert [(hit.start, hit.end) for hit in terms.PrivateTerms(terms.parse(f"word:{t}\n".encode()))(f"see {glued}", "message", "")] == [
        (4 + len(t), 4 + 2 * len(t))]


def test_the_search_from_every_start_is_linear(here, capsys):  # PT27, PF6's hostile class for the search from every start
    from privacy_kit import engine, terms
    left, right = term("PT27-a", 1), term("PT27-b", 1)
    t = left + right + left  # occurrences that overlap at every second letter
    write("list.txt", f"word:{t}\n")
    detector = terms.PrivateTerms(terms.parse(Path("list.txt").read_bytes()))
    unit = left + right
    n = (engine.SIZE_LIMIT - 4096) // len(unit) // 4
    write("a.txt", unit * 4 * n + "\n")  # one word of 4n overlapping starts, none a whole word but the run's own ends
    start = time.perf_counter()
    code = main(["--terms", "list.txt", "scan", "a.txt"])
    gate = time.perf_counter() - start
    out = capsys.readouterr().out.splitlines()
    small, large = costs(detector, unit * n + "\n"), costs(detector, unit * 4 * n + "\n")
    assert (gate <= GATE, code, [line for line in out if ": review: " in line], large[0] / small[0] <= GROWTH) == (True, 0, [], True)
