"""The runner (the expectation of P4; PLAN.md, 2.12 and 4.1): the kit run once, as a process, over many cases'
files, its output read back into each case's outcome and never printed; a shown path matched to its raw path,
or refused (P2's reviewer, R-09).
"""
import random

from canary import plant, seeded
from evaluation import planted
from evaluation.masked import MaskedValue
from caught import caught
from evaluation import runner
from evaluation.runner import RunnerError
from files_run import run


def refused(call, *args, **options):
    """What the runner returns, or its error's message: so a mutant that stops the refusal dies at an assertion."""
    try:
        return call(*args, **options)
    except RunnerError as error:
        return str(error)


def test_findings_are_read_back_by_file_and_line():  # RN1
    block = MaskedValue("private_key", planted.key_lines(random.Random("RN1"), "RSA PRIVATE KEY"))
    outcomes = run([[("keys/id.pem", f"one\n{block.reveal()}\n".encode()), ("config/.env", b"NAME=one\n")]])
    assert outcomes == [{"outcome": "block", "findings": [{"types": ["private_key"], "place": "content", "file": 0, "line": 2},
                                                          {"types": ["env_file"], "place": "path", "file": 1, "line": None}]}]


def test_a_clean_case_passes_and_a_binary_goes_to_review():  # RN2
    assert run([[("a.txt", b"one\n")], [("b.bin", b"\0one\n")]]) == [{"outcome": "pass"}, {"outcome": "review", "files": [0]}]


def placing(lines, raws, n):
    """P8 (decision 104): the placement of a case's lines over its raw paths in the kit's own order, or its refusal."""
    return caught(lambda: (RunnerError, AttributeError), lambda: runner.placed(lines, raws, n))


def test_a_shown_path_with_brackets_matches_its_raw_path():  # RN3, by P8's placement
    assert placing([("config/[env_file]", "path")], ["config/.env", "other/.env"], 3) == [0]


def test_a_shown_path_with_an_escaped_address_matches_its_raw_path():  # EA5 (P12), the runner's side
    address = planted.email(random.Random("EA5"))
    raws = [f"cv/%3C{address.replace('@', sign)}%3E" for sign in ("%40", "&#64;", "%2540")]
    assert [placing([("cv/%3C[email]%3E", "path")], [raw], 3) == [0] for raw in raws] == [True, True, False]


def test_a_shown_path_with_meta_s_id_fits_an_id_alone():  # MI3 (P12), the runner's side
    ids = [planted.meta_id(random.Random("MI3"), parent) for parent in (False, True)]
    assert [placing([("hooks/[meta_user_id].json", "path")], [f"hooks/{name}.json"], 3) == [0] for name in (*ids, "a name")] == [True, True, False]


def test_two_paths_that_print_alike_are_refused():  # RN4: U+0085, and a byte 0x85 that is not UTF-8, both shown as \x85; P8: a lone line
    assert placing([("a\\x85", 1)], ["a\x85", "a\udc85"], 7) == "RunnerError: case 7: its lines fit 2 placements of its files"


def test_a_shown_path_that_matches_no_file_is_refused():  # RN5, by P8's placement
    assert placing([("b.txt", 1)], ["a.txt"], 2) == "RunnerError: case 2: its lines fit 0 placements of its files"


def test_a_kit_that_ends_otherwise_is_refused(tmp_path, capsys):  # RN6: nothing printed, no value in the message
    value = plant(seeded())
    fake = tmp_path / "fake"
    fake.write_text(f"#!/bin/sh\necho 'a.txt:1: canary {value.reveal()}'\nexit 4\n")
    fake.chmod(0o755)
    assert (refused(run, [[("a.txt", b"one\n")]], python=str(fake)), capsys.readouterr()) == ("the kit exited 4", ("", ""))


def test_the_runner_runs_a_branch():  # RN7, the expectation of P5: the context word's branch, by its argument
    from test_personal import eleven, rng
    text = MaskedValue("value", f"the one {eleven(rng('RN7'), True, True)} here\n").reveal().encode()
    assert [run([[("n.md", text)]], word_required=word)[0]["outcome"] for word in (False, True)] == ["block", "pass"]


# P6: the runner of the places that are not a file (the expectation of P6, J: its RN1 to RN3)

PLACES = ("identity-01", "identity-04", "identity-09", "private_term-01", "private_term-06", "private_term-09", "email-13",
          "token-15", "cpf-12")  # an author, a committer and a trailer off the list; a term in a content, a message and a path;
#                                  an e-mail, a token and a CPF in a message


def test_each_place_is_read_back_as_the_planted_set_expects():  # RN1 of P6's expectation, a sample of the planted set
    from evaluation import clean, reader
    from evaluation.runner import run_places
    built = [planted.build(case_id) for case_id in PLACES]
    made = clean.files()[:26]  # P1's, before P12's: what the new rules let pass is CT1's
    clean_case = {"files": [{"path": f["path"], "data": f["data"]} for f in made], "message": None, "author": None,
                  "committer": None, "tag": None, "terms": None}
    outcomes = run_places(built + [clean_case])
    assert ([reader.same(case["expected"]["without_word"], got) for case, got in zip(built, outcomes)], outcomes[-1]) == (
        [True] * len(PLACES), {"outcome": "pass"})


def test_the_runner_always_names_its_terms_list():  # RN2 of P6's expectation: --terms with the case's list, or --no-private-terms
    from evaluation.runner import kit_flags
    assert (kit_flags(None), kit_flags("c3.terms")) == (["--no-private-terms"], ["--terms", "c3.terms"])


# the runner's terms flag on every run (R-08, R-09; the expectation of P6, its note "The fixes", F5)

def default_list(term):
    """A fake default terms list in the suite's own home folder, which a run with no flag would read."""
    import os
    from pathlib import Path
    path = Path(os.environ["HOME"], ".config", "privacy-kit", "private-terms.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{term}\n")


def fake_term(name):
    g = random.Random(f"P6:{name}")
    return "".join(g.choice("bcdfghjklmnpqrstvwxz") for _ in range(7))


def test_the_files_runner_names_its_terms_list():  # RN4 (R-09): run() passes --no-private-terms
    t = fake_term("RN4")
    default_list(t)
    assert run([[("a.txt", f"{t}\n".encode())]]) == [{"outcome": "pass"}]


def test_run_places_gives_its_flag_to_both_runs():  # RN5 (R-08): a case with no terms list, the default list in the home
    from evaluation.runner import run_places
    t = fake_term("RN5")
    default_list(t)
    case = {"files": [{"path": MaskedValue("path", "a.txt"), "data": MaskedValue("data", f"{t}\n".encode())}],
            "message": MaskedValue("message", f"A subject\n\nsee {t} here\n"), "author": None, "committer": None, "tag": None,
            "terms": None}
    assert run_places([case]) == [{"outcome": "pass"}]


# P7: the runner's tag places (the expectation of P7, I), the ones P9 uses for the blind reserve

TAGGED = {"tagger": ("identity-07", "identity-08"), "tag_message": ("cpf-13", "cnpj_numeric-14")}


def tagged(place):
    from evaluation import reader
    from evaluation.runner import run_places
    built = [planted.build(case_id) for case_id in TAGGED[place]]
    return [reader.same(case["expected"]["without_word"], got) for case, got in zip(built, run_places(built))]


def test_a_tagger_off_the_list_is_read_back():  # RP1
    assert tagged("tagger") == [True, True]


def test_a_tag_s_message_is_read_back():  # RP2
    assert tagged("tag_message") == [True, True]


def test_a_tag_s_name_is_read_into_a_place_of_its_own():  # RP3: no place of the reserve's interface holds it; never dropped
    from evaluation import reader
    from evaluation.runner import run_places
    value = planted.cpf(random.Random("P7:RP3"))
    name = f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"
    case = {"files": [{"path": MaskedValue("path", "a.txt"), "data": MaskedValue("data", b"one\n")}], "message": None,
            "author": None, "committer": None, "terms": None,
            "tag": {"name": MaskedValue("tag_name", name), "tagger": MaskedValue("tag_tagger", reader.DEFAULT_IDENTITY),
                    "message": MaskedValue("tag_message", "A tag\n")}}
    assert run_places([case]) == [{"outcome": "block", "findings": [{"types": ["cpf"], "place": "name", "file": None, "line": None}]}]
