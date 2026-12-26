"""AF2, J and the items of measure 5, 13 and 16: the reserve's interface checks with no case of their own (`validate`), the
commit's fixed date, an interface refusal's why by its field (item 5), what `tools/counts.py` counts as measured, read from the
runner (item 13), and the files' run refusing an exit with no coherent summary, as the places' run does (item 16).

Every case is a stand-in: its identities at reserved domains, no planted value written whole.
"""
import copy
import os
import subprocess
import sys

import pytest

import files_run
from caught import caught
from evaluation import reader, runner
from evaluation.masked import MaskedValue
from test_reader import FINDING, WHO, change, raw_case


def named():
    return (reader.Invalid, reader.ReaderError, reader.NotFaithful, reader.BuildError, runner.RunnerError)


# J. validate's rules with no case of their own (AV1 to AV9), the fixed date (AV11)

@pytest.mark.parametrize("edit, where", [
    pytest.param(change(message=1), "message", id="AV1-message-no-string"),
    pytest.param(change(files={"a.md": b"one\n"}), "files", id="AV2-files-no-list"),
    pytest.param(change(tag={"name": "v1", "tagger": WHO, "message": 1}), "tag", id="AV3-tag-value-no-string"),
    pytest.param(change(expected__with_word={"outcome": "review", "paths": []}), "expected.with_word", id="AV4-review-no-path"),
    pytest.param(change(expected__with_word={"outcome": "pass", "paths": ["a.md"]}), "expected.with_word", id="AV5-pass-extra-key"),
    pytest.param(change(expected__with_word={"outcome": "stop", "findings": [
        {"types": ["cpf"], "place": "content", "path": "a.md", "line": 1}]}), "expected.with_word", id="AV6-unknown-outcome"),
    pytest.param(change(**{FINDING + "__note": "x"}), "expected.without_word.findings[0]", id="AV7-finding-extra-key"),
    pytest.param(change(**{FINDING + "__types": []}), "expected.without_word.findings[0]", id="AV8-empty-types"),
    pytest.param(change(**{FINDING + "__place": "body", FINDING + "__path": None, FINDING + "__line": None}),
                 "expected.without_word.findings[0]", id="AV9-unknown-place"),
])
def test_validate_refuses_each_field_with_no_case_before(edit, where):  # AV1 to AV9
    raw = edit(copy.deepcopy(raw_case()))
    assert caught(named, lambda: reader.validate("c", raw)) == f"Invalid: c: {where}"


def test_the_commit_s_dates_are_the_fixed_one(tmp_path):  # AV11
    case = reader.normalize(raw_case())
    assert caught(named, lambda: reader.commit(case, tmp_path / "repo")) is None
    dates = subprocess.run(["git", "-C", str(tmp_path / "repo"), "log", "-1", "--format=%at %ct"], capture_output=True,
                           check=True).stdout.decode()
    assert dates == "1767225600 1767225600\n"  # 2026-01-01T00:00:00+00:00, the reader's DATE, as Unix time


# item 5: an interface refusal's why, by its field, never cut from the message at its first ": "

RESERVE = '''SEED = 3


def cases():
    return ["x: y"]


def build(case_id):
    return {"id": case_id, "rule": "cpf", "near_miss": False, "files": [{"path": "a.md", "data": b"one\\n"}], "message": 1,
            "author": None, "committer": None, "tag": None, "terms": None,
            "expected": {"without_word": {"outcome": "pass"}, "with_word": {"outcome": "pass"}}}
'''


def test_the_reader_s_why_is_its_field_for_an_id_holding_a_colon(tmp_path):  # AY1
    folder = tmp_path / "gen"
    folder.mkdir()
    (folder / "reserve.py").write_text(RESERVE)
    loaded = caught(named, lambda: reader.load(folder))
    assert [case.get("not_measured") for case in loaded[1]] == ["interface: message"]


def test_the_runner_s_why_is_its_field_for_an_id_holding_a_colon(tmp_path):  # AY2
    case = reader.normalize(raw_case(id="x: y", expected={"without_word": {"outcome": "pass"}, "with_word": {"outcome": "pass"}}))
    case["files"][0]["path"] = MaskedValue("path", ".git/x")
    got = caught(named, lambda: runner.prepared(0, case, str(tmp_path)))
    assert got == {"outcome": "not_measured", "why": "interface: files[0].path"}


# item 13: measured is the runner's own three outcomes, read from the runner; anything else leaves named

def counts_tool():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import counts
    return counts


def test_an_outcome_the_runner_never_gives_is_named():  # CU1
    assert counts_tool().unmeasured({"outcome": "something new"}) == "something new"


def test_a_result_with_no_outcome_is_named():  # CU2
    assert counts_tool().unmeasured({}) == "no outcome"


def test_each_class_of_the_runner_s_order_is_named():  # CU3
    classes = [c for c in runner.ORDER if c not in ("block", "review", "pass")]
    assert [counts_tool().unmeasured({"outcome": c}) for c in classes] == [
        "stopped", "harness time", "incoherent", "unread", "unread path", "time"]


def test_the_runner_s_three_are_measured():  # CU4, beside a class named, so that a function giving None fails it
    assert [counts_tool().unmeasured({"outcome": c}) for c in ("block", "review", "pass", "time")] == [None, None, None, "time"]


# item 16: an exit with no coherent summary is never pass, in the files' run as in the places' run

def fake_kit(folder, lines, code):
    path = folder / "fake"
    path.write_text("#!/bin/sh\n" + "".join(f"echo '{line}'\n" for line in lines) + f"exit {code}\n")
    path.chmod(0o755)
    return str(path)


def test_the_files_run_refuses_an_exit_1_with_no_output(tmp_path):  # RX1
    python = fake_kit(tmp_path, [], 1)
    assert caught(named, lambda: files_run.run([[("a.txt", b"one\n")]], python=python)) == (
        "RunnerError: the kit's summary does not agree with its exit and its lines")


def test_the_files_run_refuses_an_exit_1_that_says_clean(tmp_path):  # RX2
    python = fake_kit(tmp_path, ["kit: clean: 1 file"], 1)
    assert caught(named, lambda: files_run.run([[("a.txt", b"one\n")]], python=python)) == (
        "RunnerError: the kit's summary does not agree with its exit and its lines")


def test_the_places_run_takes_an_exit_1_with_no_output_as_incoherent(tmp_path):  # RX3
    python = fake_kit(tmp_path, [], 1)
    case = reader.normalize(raw_case(expected={"without_word": {"outcome": "pass"}, "with_word": {"outcome": "pass"}}))
    assert caught(named, lambda: runner.run_places([case], python=python)) == [{"outcome": "incoherent"}]
