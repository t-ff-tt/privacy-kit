"""The counts' script (P1; PLAN.md, 2.12): what the two sets hold, by script, with the seed and
the freeze said; only counts, never a value.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

from evaluation import clean, planted

ROOT = Path(__file__).resolve().parent.parent
RUNS = {}


def counts(*args, hash_seed="0"):
    if (args, hash_seed) not in RUNS:
        RUNS[args, hash_seed] = subprocess.run([sys.executable, str(ROOT / "tools" / "counts.py"), *args], cwd=ROOT,
                                               env={**os.environ, "PYTHONHASHSEED": hash_seed}, capture_output=True, text=True)
    return RUNS[args, hash_seed]


def test_counts_print_the_totals():
    done = counts()
    lines = done.stdout.splitlines()
    assert done.returncode == 0 and lines[0] == "seed: 2026"
    assert [line.split(";")[0] for line in lines if line.startswith(("planted:", "clean:"))] == [
        "planted: 257 cases, 7 near misses", "clean: 40 files, 321 traps"]
    for line in ("planted bare_11_digits content md: 9", "planted token message -: 2", "planted identity trailer -: 4",
                 "planted review content bin: 3", "planted env_file path -: 10", "planted private_key content pem: 5",
                 "planted private_key content json: 6", "planted meta_user_id content json: 2", "clean hash content: 50",
                 "clean env_example path: 3", "clean timestamp14_valid content: 11"):
        assert line in lines


def test_counts_never_print_a_value():
    out = counts().stdout
    values = [value.reveal() for case_id in planted.cases() for value in planted.build(case_id)["values"]]
    values += [trap["value"].reveal() for f in clean.files() for trap in f["traps"]]
    assert len(values) == 252 + 321 and out
    assert not [value for value in values if value in out]


def test_counts_name_the_freeze():
    frozen = hashlib.sha256((ROOT / "evaluation" / "frozen.sha256").read_bytes()).hexdigest()
    assert f"the freeze: evaluation/frozen.sha256, sha256 {frozen}; it holds" in counts().stdout.splitlines()


def test_counts_are_the_same_in_two_processes():
    one, two, other = counts(hash_seed="1"), counts(hash_seed="2"), counts("--seed", "7")
    digests = [[line for line in run.stdout.splitlines() if "bytes' sha256" in line] for run in (one, two, other)]
    assert one.stdout == two.stdout and len(digests[0]) == 2
    assert digests[0] != digests[2] and digests[0][0] != digests[2][0] and digests[0][1] != digests[2][1]
    assert [line for line in one.stdout.splitlines() if "sha256" not in line][1:] == [
        line for line in other.stdout.splitlines() if "sha256" not in line][1:]


def named(rule, first, last):
    return [f"{rule}-{n:02d}" for n in range(first, last + 1)]


# P12's re-freeze (its expectation, RZ3): the cases that the rules of before miss, and the traps they stop, by the item whose commit takes each out; at the last rule's commit both leave this file
WAITING = {"the URL and the tokens": named("url_credentials", 13, 18) + named("token", 17, 17), "the e-mail": named("email", 16, 20), "Meta's id": named("meta_user_id", 1, 4),
           "the password": named("password_assignment", 13, 38),
           "the escape": named("token", 18, 22) + named("home_path", 14, 18) + ["cpf-14", "bare_11_digits-16", "phone-16", "cnpj_numeric-15", "cnpj_alphanumeric-13"]}
HITS = (("the e-mail", 33, 1, "email", "retina"), ("the URL and the tokens", 33, 2, "token", "sk_name"), ("the URL and the tokens", 38, 1, "url_credentials", "url_fields"),
        ("the URL and the tokens", 27, 3, "url_credentials", "url_fields"), ("the password", 32, 1, "password_assignment", "template"), ("the URL and the tokens", 32, 2, "url_credentials", "url_fields"),
        ("the URL and the tokens", 32, 3, "url_credentials", "digest"), ("the password", 26, 4, "password_assignment", "text_s_end"), ("the e-mail", 39, None, "email", "retina"),
        ("the password", 31, 1, "password_assignment", "interpolation"), ("the password", 30, 1, "password_assignment", "command"), ("the password", 30, 2, "password_assignment", "command"),
        ("the password", 30, 3, "password_assignment", "message"), ("the password", 30, 4, "password_assignment", "command"), ("the password", 30, 5, "password_assignment", "text_s_end"),
        ("the e-mail", 36, 1, "email", "decorator"), ("the e-mail", 36, 2, "email", "decorator"))  # in the kit's own order


def test_counts_with_the_kit():  # CT1, the expectation of P4: the kit on both sets, by the runner
    done = counts("--kit")
    missed, hits = [i for ids in WAITING.values() for i in ids], [hit[1:] for hit in HITS]
    assert done.returncode == (1 if missed or hits else 0)
    planted_lines = [("bare_11_digits content", 14), ("bare_11_digits message", 1), ("bare_11_digits path", 1),
                     ("cnpj_alphanumeric content", 12), ("cnpj_alphanumeric message", 1), ("cnpj_numeric content", 13),
                     ("cnpj_numeric message", 1), ("cnpj_numeric tag_message", 1), ("cpf content", 12), ("cpf message", 1),
                     ("cpf tag_message", 1), ("email content", 25),
                     ("email message", 2), ("email path", 1), ("env_file path", 10), ("home_path content", 18),
                     ("home_path message", 1), ("identity author", 3), ("identity committer", 3), ("identity tagger", 2),
                     ("identity trailer", 4),
                     ("meta_user_id content", 3), ("meta_user_id path", 1), ("password_assignment content", 38), ("phone content", 14), ("phone message", 2), ("private_key content", 16),
                     ("private_term content", 5), ("private_term message", 3), ("private_term path", 3), ("review content", 5), ("token content", 20),
                     ("token message", 2), ("url_credentials content", 16), ("url_credentials message", 2)]  # P6: every place; P7: the tag's too
    assert [line for line in done.stdout.splitlines() if line.startswith("kit")] == [  # the expectation of P5: both branches
        line for branch in ("without_word", "with_word") for line in [
            *[f"kit, not as expected, {branch}: {i}" for i in planted.cases() if i in waits(branch, missed)],
            *[f"kit, planted {where}, {branch}: {n - lost(where, waits(branch, missed))} of {n} as expected" for where, n in planted_lines],
            f"kit, {branch}: the planted set's other cases: 5; with a finding of the kit's types: 0",  # P6: the review's five
            *[f"kit, a clean hit, {branch}: file {file}, line {line}: {kind}; on the trap {trap}" for file, line, kind, trap in hits],
            f"kit, {branch}: the clean set: 40 files; hits: {len(hits)}"]]
    values = [value.reveal() for case_id in planted.cases() for value in planted.build(case_id)["values"]]
    values += [trap["value"].reveal() for f in clean.files() for trap in f["traps"]]
    assert len(values) == 252 + 321 and not [value for value in values if value in done.stdout]


def waits(branch, missed):
    """The waiting cases of a branch: with the word asked for, bare digits with none near pass, as their own expected result says."""
    return [i for i in missed if branch == "without_word" or not i.startswith("bare_11_digits")]


def lost(where, missed):
    """How many of a rule's waiting cases stand in a place."""
    rule, place = where.rsplit(" ", 1)
    return sum(1 for i in missed if i.rsplit("-", 1)[0] == rule and planted.INDEX[i][1] == place)


def test_counts_report_a_miss_and_a_clean_hit():  # CT2, in process: the report's lines from outcomes made by hand
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    case = {"id": "token-01", "rule": "token", "expected": {"without_word": {"outcome": "block", "findings": [
        {"types": ["token"], "place": "content", "file": 0, "line": 2}]}}}
    made = [{"traps": [{"trap": "uuid", "place": "content", "line": 3}]}]
    hit = {"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 3}]}
    assert tool.kit_report([case], [{"outcome": "pass"}], made, hit) == ([  # the lines name their branch (the expectation of P5)
        "kit, not as expected, without_word: token-01", "kit, planted token content, without_word: 0 of 1 as expected",
        "kit, without_word: the planted set's other cases: 0; with a finding of the kit's types: 0",
        "kit, a clean hit, without_word: file 0, line 3: token; on the trap uuid",
        "kit, without_word: the clean set: 1 file; hits: 1"], 1)


def test_counts_report_a_miss_in_the_word_branch():  # CT3, the expectation of P5: each branch against its own expected result
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    finding = {"types": ["cpf"], "place": "content", "file": 0, "line": 1}
    case = {"id": "bare_11_digits-01", "rule": "bare_11_digits",
            "expected": {"without_word": {"outcome": "block", "findings": [finding]}, "with_word": {"outcome": "pass"}}}
    got, clean_outcome = {"outcome": "block", "findings": [finding]}, {"outcome": "pass"}
    reports = [tool.kit_report([case], [got], [], clean_outcome, branch) for branch in ("without_word", "with_word")]
    assert [code for _, code in reports] == [0, 1]
    assert reports[1][0][0] == "kit, not as expected, with_word: bare_11_digits-01"


def test_the_tags_places_are_planted_places():  # RP4, in process (the expectation of P7, I): RN3 of P6's, its place taken
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    case = {"id": "identity-07", "rule": "identity", "expected": {"without_word": {"outcome": "block", "findings": [
        {"types": ["identity"], "place": "tagger", "file": None, "line": None}]}}}
    lines, code = tool.kit_report([case], [{"outcome": "pass"}], [], {"outcome": "pass"})
    assert (code, [line for line in lines if "tagger" in line or "not as expected" in line]) == (
        1, ["kit, not as expected, without_word: identity-07", "kit, planted identity tagger, without_word: 0 of 1 as expected"])


def test_counts_judge_the_review_cases_too():  # RC1 (the expectation of P11, G), in process: one of the five given as a pass
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    built = [planted.build(case_id) for case_id in planted.cases() if case_id.startswith("review")]
    outcomes = [case["expected"]["without_word"] for case in built]
    outcomes[2] = {"outcome": "pass"}
    lines, code = tool.kit_report(built, outcomes, [], {"outcome": "pass"})
    assert (code, [line for line in lines if "review" in line]) == (
        1, ["kit, not as expected, without_word: review-03", "kit, planted review content, without_word: 4 of 5 as expected"])


def test_counts_say_apart_a_review_case_not_measured():  # RC3 (the expectation of P11, G; decision 84): never a miss
    sys.path.insert(0, str(ROOT / "tools"))
    import counts as tool
    built = [planted.build(case_id) for case_id in planted.cases() if case_id.startswith("review")]
    outcomes = [case["expected"]["without_word"] for case in built]
    outcomes[2] = {"outcome": "not_measured", "why": "a stand-in"}
    lines, code = tool.kit_report(built, outcomes, [], {"outcome": "pass"})
    assert (code, [line for line in lines if "review" in line]) == (1, [
        "kit, another case not measured, without_word: review-03: a stand-in",
        "kit, planted review content, without_word: 4 of 4 as expected; of 5 cases, not measured: 1"])
