"""P10b's D and E: the generated blocks live on more than one page, each on one alone, its links written for its page; and a
number inside the README's prose stands between two marks and is computed from its record, so that none is typed (P10b's
expectation; decisions 154, 157 and 158). PG1 reads this repository's own pages; the other cases build roots of their own, with the records
test_p10_readme.py fabricates. The tool is reached at the call, by `call` (decision 86); every value is a count or a name."""
import re

import pytest

from caught import caught
from privacy_kit.cli import main
from test_p10_readme import (RESULT, ROOT, SECRETS, TIMING, WHOLE, block, call, errors, known, method_root, named_as_before, outputs, readme,  # noqa: F401
                             refusals_root, tool)

MADE = "docs/how-it-was-made.md"
MORE = "\nthe secrets' must-block cases gitleaks read, beta: read 3; the kit 3; gitleaks 0; both together 3"


def mark(name, value):
    return f"<!-- n: {name} -->{value}<!-- /n -->"


def on_page(root, name, page):
    """A block written for a page; a tool that takes no page gives a value here, never an exception (decision 86)."""
    return str(caught(lambda: errors() + (TypeError,), lambda: tool().generated(root, name, page=page)))


def of(root, name):
    """A number of the prose; a name the tool does not know gives a value here, never an exception (decision 86)."""
    return str(caught(lambda: errors() + (KeyError,), lambda: tool().number(root, name)))


def test_this_repository_s_pages_equal_their_records():  # PG1
    assert call("check_pages", ROOT) == []


def test_a_block_on_another_page_is_named_with_its_own(tmp_path):  # PG2
    root = refusals_root(tmp_path)
    path = readme(root, block("refusals", call("generated", root, "refusals")))
    assert f"refusals: its page is {MADE}" in call("check", root, path)


def test_a_page_that_does_not_exist_is_named(tmp_path):  # PG3
    assert f"{MADE}: not found" in call("check_pages", tmp_path)


def test_a_block_s_links_are_written_for_its_page(tmp_path):  # PG4
    root = refusals_root(tmp_path)
    assert ("([the record](method/own-data-refusals.md))" in on_page(root, "refusals", MADE),
            call("relinked", "[a](docs/method/skeptic/) [b](AGENTS.md) [c](docs/DECISIONS.md#x)", MADE)) == (
        True, "[a](method/skeptic/) [b](../AGENTS.md) [c](DECISIONS.md#x)")


def test_an_address_on_the_web_and_an_anchor_stay(tmp_path):  # PG5
    text = "[w](https://example.com/docs/a) [h](#a-part)"
    assert call("relinked", text, MADE) == text


def test_write_pages_rewrites_each_page_and_no_other_byte(tmp_path):  # PG6
    root = refusals_root(tmp_path)
    path = readme(root)
    before = path.read_bytes()
    page = root / MADE
    page.write_text("# Made\n\nProse.\n\n" + block("refusals", "a stale text") + "\n")
    names = call("write_pages", root)
    assert (names, page.read_text() == "# Made\n\nProse.\n\n" + block("refusals", on_page(root, "refusals", MADE))
            + "\n", path.read_bytes() == before) == ([f"{MADE}: refusals"], True, True)


def test_a_page_with_a_number_of_its_own_unmarked_is_named(tmp_path):  # PG7 (decision 158)
    root = refusals_root(tmp_path)
    page = root / "docs" / "how-it-was-measured.md"
    page.write_text(f"# Measured\n\nAt most 3.418, and {mark('whole-commit', 1.5)} times.\n")
    found = call("check", root, page)
    assert ("number planted-entropy: missing" in found, "number whole-commit: missing" in found) == (True, False)


def test_the_page_of_use_names_each_command_of_the_kit(capsys):  # US1 (decision 158)
    with pytest.raises(SystemExit):
        main(["--help"])
    modes = re.search(r"\{([a-z,]+)\}", capsys.readouterr().out).group(1).split(",")
    page = (ROOT / "docs" / "usage.md").read_text()
    assert (sorted(re.findall(r"^- `kit ([a-z]+)", page, re.M)), "those of [Try it](../README.md#try-it)" in page) == (sorted(modes), True)


def test_a_changed_digit_in_a_marked_number_is_named(tmp_path):  # FN1
    root = refusals_root(tmp_path)
    right, wrong = (readme(root, f"The kit stopped my data {mark('own-refusals', n)} times.") and call("check", root, root / "README.md",
                                                                                                        required=[]) for n in (2, 3))
    assert (right, wrong) == ([], ["number own-refusals: differs from its source"])


def test_an_unknown_number_is_named(tmp_path):  # FN2a
    path = readme(tmp_path, f"It read {mark('nonesuch', 5)} files.")
    assert call("check", tmp_path, path, required=[]) == ["number nonesuch: an unknown name"]


def test_a_mark_with_no_end_is_named(tmp_path):  # FN2b
    path = readme(refusals_root(tmp_path), "It stopped <!-- n: own-refusals -->two times.")
    assert call("check", tmp_path, path, required=[]) == ["number own-refusals: no end mark"]


def test_write_fills_the_stale_number_alone(tmp_path):  # FN3
    root = refusals_root(tmp_path)
    (root / "docs" / "not-caught.md").write_text("# Not caught\n\n- one thing.\n")
    path = readme(root, f"Of {mark('limits', 1)} limits, the kit stopped my data {mark('own-refusals', 9)} times, so.")
    before = path.read_text()
    assert (call("write", root, path), path.read_text() == before.replace(mark("own-refusals", 9), mark("own-refusals", 2))) == (
        ["number own-refusals"], True)


def test_a_number_typed_in_the_prose_is_named_by_its_line(tmp_path):  # FN4
    path = readme(tmp_path, "It read 15,734 files.")
    assert call("check", tmp_path, path, required=[]) == ["line 5: a number typed by hand"]


def test_a_decimal_typed_in_the_prose_is_named_by_its_line(tmp_path):  # FN9 (decision 158)
    path = readme(tmp_path, "It took 0.46 s, and 8.5% of them.")
    assert call("check", tmp_path, path, required=[]) == ["line 5: a number typed by hand"]


def decided(root):
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "DECISIONS.md").write_text("# Decisions\n\n1. **One.**\n\n2. **Two.**\n")


def test_what_may_be_typed_with_a_digit(tmp_path):  # FN5
    decided(tmp_path)
    path = readme(tmp_path, "Python 3.13 and v1.0.0 (GS12); an 11-digit id, `kit 2`, [x](docs/a1.md); why (1), and both (1, 2).")
    assert call("check", tmp_path, path, required=[]) == []


def test_a_decision_that_does_not_exist_is_named(tmp_path):  # FN6
    decided(tmp_path)
    path = readme(tmp_path, "It is so (1, 999).")
    assert call("check", tmp_path, path, required=[]) == ["line 5: a decision that does not exist"]


def test_the_number_behind_all_is_refused_with_one_not_killed(tmp_path):  # FN7 (decision 158: each defect once)
    distinct = "ok: the list at the freeze: entries, distinct defects, and more: ({}, 2, 1, 1)"
    outputs(tmp_path, "P10b", [("checker-proofs-p10b-2.out", distinct.format(3))])
    outputs(tmp_path, "P9", [("whole-list-p9-freeze-last.out", WHOLE)])
    some = call("number", tmp_path, "planted-defects")
    outputs(tmp_path, "P9", [("whole-list-p9-freeze-last.out", WHOLE.replace("error: the case fell by an exception", "killed"))])
    every = call("number", tmp_path, "planted-defects")
    outputs(tmp_path, "P10b", [("checker-proofs-p10b-2.out", distinct.format(4))])
    assert (some, every, call("number", tmp_path, "planted-defects")) == (
        "SourceError: number planted-defects: 2 of 3 killed, where its sentence says all", "2",
        "SourceError: number planted-defects: P10b's checker-proofs-p10b-2.out: no count of the distinct defects of a list of 3")


def test_the_run_s_the_times_and_the_corpus_s_numbers(tmp_path):  # FN8
    outputs(tmp_path, "P9", [("run-1-result.out", RESULT + MORE), ("timing-pin-p9.out", TIMING)])
    outputs(tmp_path, "P10", [("corpus-secrets-p10.out", SECRETS), ("machine-p10.out", "the machine: a fabricated model (X1), macOS 0")])
    names = ("blind", "cases", "secrets", "secrets-gitleaks", "time-ten-files", "time-thousand-files", "time-history",
             "time-ten-thousand-commits", "machine", "corpus-files", "corpus-passwords", "corpus-passwords-in-tests")
    assert [call("number", tmp_path, name) for name in names] == [
        "7 of 7", "7 of 7", "5 of 5", "1", "0.46 s", "6.4 s", "42 s", "7 minutes", "a fabricated model", "1,500", "30", "20"]


def test_the_table_of_the_secrets_by_type(tmp_path):  # SB1
    outputs(tmp_path, "P9", [("run-1-result.out", RESULT.replace("gitleaks read, alpha", "gitleaks read, url_credentials"))])
    text = call("generated", tmp_path, "secrets") if known("secrets") else "no secrets block"
    assert (text.startswith("| Must-block secrets of the test's cases, run again, no longer blind |"), text.splitlines()[2:]) == (
        True, ["| URLs with credentials | 2 | 2 | 1 | 2 |"])


def test_the_near_misses_that_must_block(tmp_path):  # NM1 (decision 157)
    sides = ('\ngitleaks, token: must block {"caught": 1, "missed": 1}; must pass {"quiet": 1}; near miss {"caught": 1, "missed": 2, '
             '"quiet": 4}\ngitleaks, url_credentials: must block {}; must pass {}; near miss {"missed": 3}')
    outputs(tmp_path, "P9", [("run-1-result.out", RESULT.replace("alpha: measured", "token: measured") + sides)])
    assert ("gitleaks read 6 of them and caught 1; the kit gave the expected result on 1 of the 1 near misses of these types"
            in call("generated", tmp_path, "reserve-gitleaks"),
            "on the reserve's must-block secrets it read" in call("generated", tmp_path, "headline")) == (True, True)  # NM2 (decision 158)


def test_the_numbers_read_from_a_step_s_outputs(tmp_path):  # RN1, RN2 (decision 157)
    outputs(tmp_path, "P10b", [
        ("ids-and-commit-p10b.out", "ids of 11 digits: 80 of 1,000 read as a datum, 8.00%: phone 80\nids of 12 digits: 5 of 1,000 read as a "
         "datum, 0.50%: phone 5\nids of 14 digits: 20 of 1,000 read as a datum, 2.00%: cnpj_numeric 20"),
        ("audit-proofs-2-p10b.out", "    the highest entropy in 10 drawn: 3.000; the highest such a word can have: 3.100")])
    outputs(tmp_path, "P9", [("timing-pin-p9.out", "a whole git commit of 10 files: 0.654 s, exit 0; limit 1 s: within")])  # LM3 (decision 180)
    names = ("rate-longer-ids", "whole-commit", "planted-entropy")
    found = [of(tmp_path, name) for name in names]
    outputs(tmp_path, "P10b", [("ids-and-commit-p10b.out", "another line"), ("audit-proofs-2-p10b.out", "another line")])
    outputs(tmp_path, "P9", [("timing-pin-p9.out", "a whole git commit of 10 files: 1.654 s, exit 0; limit 1 s: past its limit")])
    assert (found, [of(tmp_path, name) for name in names]) == (
        ["0.50% of 1,000 12-digit ids, 2.00% of 1,000 14-digit ids", "0.65 s", "3.100"],
        [f"SourceError: number {name}: its line not found" for name in names])


def test_the_push_s_numbers_are_a_clean_push_s_own(tmp_path):  # TP3 (P13a; decision 173): each case's middle, of a push that read what it had to
    names, found = ("push-known", "push-new"), []
    for few, many in ((10, 1000), (11, 11)):
        outputs(tmp_path, "P9", [("timing-pin-p9.out", f"a push to a branch the remote has, 10 commits of 1000: 0.512 s, exit 0, {few} commits read; limit 3 s: within\n"
                                  f"a push of a new branch, 10 commits of 1000: 45.948 s, exit 0, {many} commits read; limit 5 s: past its limit")])
        found.append([of(tmp_path, name) for name in names])
    assert found == [["0.51 s", "46 s"], [f"SourceError: number {name}: its line not found" for name in names]]


def test_a_first_time_reader_s_brief_has_its_role(tmp_path):  # RD1 (the owner's second agent beside the checker)
    method_root(tmp_path, ["session-p0-checker.md", "p0-reader.md"])
    assert "2 briefs to agents ([the briefs](docs/method/briefs/)), by the role each brief's name gives: 1 checker, 1 first-time reader;" in str(
        call("generated", tmp_path, "process"))
