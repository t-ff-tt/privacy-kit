"""The single run's script and the generator's child (P9's expectation, D1 and D4; decision 84): the kit's and the harness's
sha256 checked before the read; the read; the sentinels before and after the reserve in one run; every case scored by `same()`
by rule and kind; the contract of PLAN.md, 4.4; gitleaks' side under a guard; one write at the end, counts only; a stop only
by decision 84, (4)'s three. Every generator is a stand-in the test writes, never the reserve; its values are built at run
time; a fake gitleaks stands for the binary. BL1 runs the kit itself; the others give the script's run of the places a known
answer, so that they test the script, not the kit.
"""
import hashlib
import importlib
import importlib.util
import json
import os
import shutil
import string
import subprocess
import sys
from pathlib import Path

import pytest

from caught import caught
from evaluation import reader
from evaluation.masked import MaskedValue
from test_p9_gitleaks import FAKE

ROOT = Path(__file__).resolve().parent.parent
GENERATOR = '''import random, string
SEED = 9
{head}

def token(size=36):
    g = random.Random(f"P9 stand-in {{size}}")
    return "gh" + "p_" + "".join(g.choice(string.ascii_letters + string.digits) for _ in range(size))


def case(case_id, **extra):
    base = {{"id": case_id, "rule": "token", "near_miss": False, "files": [{{"path": "a.md", "data": b"one\\n"}}],
            "message": None, "author": None, "committer": None, "tag": None, "terms": None,
            "expected": {{"without_word": {{"outcome": "pass"}}, "with_word": {{"outcome": "pass"}}}}}}
    return {{**base, **extra}}


def block(case_id, value):
    found = {{"outcome": "block", "findings": [{{"types": ["token"], "place": "content", "path": "a.txt", "line": 1}}]}}
    return case(case_id, files=[{{"path": "a.txt", "data": (value + "\\n").encode()}}],
                expected={{"without_word": found, "with_word": found}})


def cases():
    return {ids}


def build(case_id):
{body}
'''


def generator(folder, ids, body, head=""):
    folder.mkdir(parents=True)
    (folder / "reserve.py").write_text(GENERATOR.format(ids=ids, body=body, head=head))
    return folder


def module():
    return importlib.import_module("evaluation.blind")


def named():
    return (ModuleNotFoundError, AttributeError, reader.ReaderError)


def fake_gitleaks(tmp_path, mode=0o755):
    path = tmp_path / "fake-gitleaks"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(mode)
    path.with_suffix(".json").write_text(json.dumps({"triggers": ["zzzzzzzzzzzz"]}))
    return path


def run(tmp_path, folder, gitleaks, kit_sha=None, harness_sha=None, places=None, monkeypatch=None):
    """The script's main, in this process: its exit, its standard output's lines and the result's files, by name."""
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)

    def call():
        blind = module()
        if places is not None:
            monkeypatch.setattr(blind, "run_places", places)
        args = ["--reserve", str(folder), "--gitleaks", str(gitleaks), "--out", str(out),
                "--kit-sha", kit_sha or blind.measured_by(ROOT, str(gitleaks), blind.gitleaks.CONFIG),
                "--harness-sha", harness_sha or blind.harness_sha256(ROOT)]
        return blind.main(args)
    return caught((ModuleNotFoundError, AttributeError, OSError), call), out


def files(out):
    return {p.name: json.loads(p.read_text()) for p in sorted(out.glob("*.json"))}


def ideal(cases):
    """A known answer of the places' run: each case's expected branch without the word, the clean sentinel a pass, and a case
    not measured at the read as the runner gives it."""
    return [{"outcome": "not_measured", "why": c["not_measured"]} if c.get("not_measured")
            else c["expected"]["without_word"] if "expected" in c else {"outcome": "pass"} for c in cases]


# D1. The generator's child

def test_a_build_json_cannot_write_is_that_case_s_not_measured(tmp_path):  # GC1
    folder = generator(tmp_path / "g", '["g0", "g1", "g2", "g3"]',
                       '    return case(case_id, near_miss={True}) if case_id == "g2" else case(case_id)')
    got = caught(named, lambda: reader.load(folder))
    assert ([c.get("not_measured") for c in got[1]] if isinstance(got, tuple) else got) == [None, None, "generator: TypeError", None]


def test_an_id_json_cannot_write_is_the_interface_s(tmp_path):  # GC2
    folder = generator(tmp_path / "g", '["g0", {"g1"}, "g2"]', "    return case(case_id)")
    got = caught(named, lambda: reader.load(folder))
    assert ([c.get("not_measured") for c in got[1]] if isinstance(got, tuple) else got) == [None, "interface: id", None]


# D4. The script

BODY = '''    if case_id == "b-block":
        return block(case_id, "key " + token())
    if case_id == "b-near":
        return case(case_id, near_miss=True, files=[{"path": "a.txt", "data": (token(8) + "\\n").encode()}])
    if case_id == "b-review":
        big = {"outcome": "review", "paths": ["big.txt"]}
        return case(case_id, rule="review", files=[{"path": "big.txt", "data": b"x\\n" * (1 << 20)}],
                    expected={"without_word": big, "with_word": big})
    if case_id == "b-break":
        return case(case_id, near_miss=1)
    if case_id == "b-raise":
        raise RuntimeError("never shown")
    return case(case_id)
'''
IDS = '["b-block", "b-pass", "b-near", "b-review", "b-break", "b-raise"]'


def test_the_run_scores_every_case_by_rule_and_kind_with_the_kit_itself(tmp_path):  # BL1
    folder = generator(tmp_path / "g", IDS, BODY)
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path))
    got = files(out)
    score = got.get("counts.json", {}).get("score")
    row = lambda measured: {"total": 1, "not measured": {}, "measured": 1, "as expected": measured, "divergences": {}}
    assert (code, sorted(got), score, got.get("counts.json", {}).get("not measured at the read"),
            (out / "divergences.json").exists()) == (
        0, ["counts.json", "divergences.json"],
        {"review": {"review": row(1)}, "token": {"must block": row(1), "must pass": row(1), "near miss": row(1)}},
        {"generator: RuntimeError": 1, "interface: near_miss": 1}, True)


def test_a_kit_that_passes_everything_stops_the_run_at_a_sentinel(tmp_path, monkeypatch, capsys):  # BL2
    folder = generator(tmp_path / "g", IDS, BODY)
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), places=lambda cases: [{"outcome": "pass"}] * len(cases),
                    monkeypatch=monkeypatch)
    assert (code, files(out), capsys.readouterr().out.splitlines()[-1:]) == (
        2, {"stop.json": {"stop": "a sentinel", "counted": True}}, ["blind: stop: a sentinel; counted: yes"])


def test_the_last_sentinels_are_checked_too(tmp_path, monkeypatch):  # BL3
    folder = generator(tmp_path / "g", IDS, BODY)
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path),
                    places=lambda cases: ideal(cases)[:-2] + [{"outcome": "pass"}] * 2, monkeypatch=monkeypatch)
    assert (code, files(out)) == (2, {"stop.json": {"stop": "a sentinel", "counted": True}})


def test_a_generator_that_does_not_run_stops_before_the_run(tmp_path):  # BL4
    folder = generator(tmp_path / "g", IDS, BODY, head='raise RuntimeError("never shown")')
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path))
    assert (code, files(out)) == (2, {"stop.json": {"stop": "the generator: failed: RuntimeError", "counted": False}})


def test_a_kit_other_than_the_frozen_one_ends_before_the_read(tmp_path):  # BL5
    mark = tmp_path / "read-mark"
    folder = generator(tmp_path / "g", '["b-pass"]', "    return case(case_id)",  # no case that raises: no door's note
                       head=f"open({str(mark)!r}, 'w').write('read')")
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), kit_sha="0" * 64)
    assert (code, files(out), mark.exists()) == (3, {}, False)


def test_a_harness_other_than_the_frozen_one_ends_before_the_read(tmp_path):  # BL6
    mark = tmp_path / "read-mark"
    folder = generator(tmp_path / "g", '["b-pass"]', "    return case(case_id)",  # no case that raises: no door's note
                       head=f"open({str(mark)!r}, 'w').write('read')")
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), harness_sha="0" * 64)
    assert (code, files(out), mark.exists()) == (3, {}, False)


def test_any_exception_of_gitleaks_side_is_its_failure_alone(tmp_path, monkeypatch):  # BL7
    folder = generator(tmp_path / "g", IDS, BODY)
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path, mode=0o644), places=ideal, monkeypatch=monkeypatch)
    got = files(out).get("counts.json", {})
    assert (code, got.get("gitleaks"), got.get("score", {}).get("token", {}).get("must block", {}).get("as expected")) == (
        0, {"failed": "failed: PermissionError"}, 1)


def stand(rule, kind_of, expected, near=False, with_word=None):
    return {"id": f"s-{rule}-{kind_of}", "rule": rule, "near_miss": near, "files": [],
            "expected": {"without_word": expected, "with_word": with_word or expected}}


BLOCK = {"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 1}]}
OTHER = {"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 2}]}
REVIEW = {"outcome": "review", "files": [0]}
PASS = {"outcome": "pass"}


def test_every_kind_and_every_class_is_counted(tmp_path):  # BL8
    cases = [stand("token", "review", REVIEW), stand("token", "pass", PASS), stand("token", "near", PASS, near=True),
             stand("token", "block", BLOCK), stand("cpf", "time", BLOCK), stand("cpf", "unread", PASS),
             stand("cpf", "stopped", PASS), {"id": "s-read", "not_measured": "interface: rule"},
             stand("email", "incoherent", BLOCK), stand("email", "unread-path", BLOCK), stand("email", "harness-time", BLOCK)]
    got = [PASS, BLOCK, PASS, OTHER, {"outcome": "time"}, {"outcome": "unread"}, {"outcome": "stopped"},
           {"outcome": "not_measured", "why": "interface: rule"}, {"outcome": "incoherent"}, {"outcome": "unread path"},
           {"outcome": "harness time"}]
    table = caught((ModuleNotFoundError, AttributeError), lambda: module().score(cases, got))
    div = lambda c: {"total": 1, "not measured": {}, "measured": 1, "as expected": 0, "divergences": {c: 1}}
    assert (module().plain(table[0]) if isinstance(table, tuple) else table, table[1] if isinstance(table, tuple) else None) == (
        {"cpf": {"must block": div("time"), "must pass": {"total": 2, "not measured": {}, "measured": 2, "as expected": 0,
                                                            "divergences": {"stopped": 1, "unread": 1}}},
         "email": {"must block": {"total": 3, "not measured": {}, "measured": 3, "as expected": 0,
                                  "divergences": {"harness time": 1, "incoherent": 1, "unread path": 1}}},
         "token": {"must block": div("block -> block"), "must pass": div("pass -> block"),
                   "near miss": {"total": 1, "not measured": {}, "measured": 1, "as expected": 1, "divergences": {}},
                   "review": div("review -> pass")}},
        {"interface: rule": 1})


def test_the_contract_counts_a_block_that_the_kit_sends_to_review(tmp_path):  # BL9
    big = {"path": MaskedValue("path", "big.txt"), "data": MaskedValue("data", b"x\n" * (1 << 20))}
    small = {"path": MaskedValue("path", "a.txt"), "data": MaskedValue("data", b"one\n")}
    nul = {"path": MaskedValue("path", "b.bin"), "data": MaskedValue("data", b"a\0b\n")}
    cases = [{**stand("token", "block", BLOCK), "files": [small, big]}, {**stand("token", "pass", PASS), "files": [big]},
             {**stand("token", "small", BLOCK), "files": [small]}, {**stand("token", "binary", BLOCK), "files": [small, nul]}]
    assert caught((ModuleNotFoundError, AttributeError), lambda: module().contract(cases)) == 2


def test_no_value_reaches_the_output_or_the_result(tmp_path, monkeypatch, capsys):  # BL10
    folder = generator(tmp_path / "g", IDS, BODY)
    spec = importlib.util.spec_from_file_location("stand_in_reserve", folder / "reserve.py")
    stand_in = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stand_in)
    values = [stand_in.token(), stand_in.token(8)]
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), places=ideal, monkeypatch=monkeypatch)
    seen = capsys.readouterr().out + "".join(p.read_text() for p in out.iterdir())
    assert (code, [v for v in values if v in seen]) == (0, [])


def test_the_harness_s_sha256_covers_what_the_run_executes(tmp_path):  # BL11 (amended at the review, decision 121, R5)
    blind = caught((ModuleNotFoundError,), module)
    names = caught((AttributeError,), lambda: blind.harness_files(ROOT))
    names = names if isinstance(names, list) else []
    for name in names:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, tmp_path / name)
    first = blind.harness_sha256(tmp_path) if names else None
    moved = []
    for name in names:
        data = (tmp_path / name).read_bytes()
        (tmp_path / name).write_bytes(data + b" ")
        moved.append(blind.harness_sha256(tmp_path) != first)
        (tmp_path / name).write_bytes(data)
    must = {"evaluation/blind.py", "evaluation/planted.py", "evaluation/__init__.py", "tools/counts.py", "tools/freeze.py",
            "evaluation/reader.py", "evaluation/runner.py", "evaluation/gitleaks.py", "evaluation/launch.py",
            "evaluation/reserve-sandbox.sb", "evaluation/generator_child.py", "evaluation/gitleaks.toml",
            "evaluation/probes_step.py", "src/privacy_kit/engine.py"}
    assert (sorted(must - set(names)), moved == [True] * len(names), len(names) > len(must) - 1,
            first == hashlib.sha256(b"").hexdigest()) == ([], True, True, False)


def test_the_branch_compared_is_the_one_the_kit_ships(tmp_path):  # BL12
    cases = [stand("cpf", "block", BLOCK, with_word=PASS)]
    table = caught((ModuleNotFoundError, AttributeError), lambda: module().score(cases, [BLOCK]))
    assert (module().plain(table[0]) if isinstance(table, tuple) else table) == {
        "cpf": {"must block": {"total": 1, "not measured": {}, "measured": 1, "as expected": 1, "divergences": {}}}}


# The review's fixes (decision 121)

def test_a_result_s_folder_that_holds_a_result_ends_the_script_before_the_read(tmp_path):  # BL13
    mark = tmp_path / "read-mark"
    folder = generator(tmp_path / "g", '["b-pass"]', "    return case(case_id)", head=f"open({str(mark)!r}, 'w').write('read')")
    out = tmp_path / "out"
    out.mkdir()
    (out / "stop.json").write_text("{}")
    code, _ = run(tmp_path, folder, fake_gitleaks(tmp_path))
    assert (code, mark.exists()) == (4, False)


def test_gitleaks_side_is_counted_by_rule_and_by_kind(tmp_path):  # BL14
    rows = [stand("token", "a", BLOCK), stand("token", "b", BLOCK), stand("token", "c", BLOCK, near=True),
            stand("token", "d", PASS), stand("password_assignment", "e", BLOCK), stand("cpf", "f", BLOCK)]
    side = {"failed": None, "no needle": {"token": 1},
            "cases": [{"verdict": "caught"}, {"verdict": "missed", "elsewhere": 0}, {"verdict": "caught"},
                      {"verdict": "alarm", "findings": 1}, {"verdict": "not measured", "why": "value: password_assignment"},
                      {"verdict": "not this side"}]}
    kit = [OTHER, BLOCK, BLOCK, PASS, BLOCK, BLOCK]
    blind = caught((ModuleNotFoundError,), module)
    lines = caught((AttributeError, KeyError), lambda: blind.gitleaks_lines(rows, side))
    both = caught((AttributeError, KeyError), lambda: blind.both_lines(rows, kit, side))
    zero = {"read": 0, "kit": 0, "gitleaks": 0, "both": 0}
    assert (lines, both) == (
        {"failed": None, "no needle": {"token": 1},
         "by rule and kind": {"private_key": {}, "token": {"must block": {"caught": 1, "missed": 1}, "must pass": {"alarm": 1},
                                                           "near miss": {"caught": 1}},
                              "password_assignment": {"must block": {"not measured: value: password_assignment": 1}},
                              "url_credentials": {}}},
        {"private_key": zero, "token": {"read": 2, "kit": 1, "gitleaks": 1, "both": 2}, "password_assignment": zero,
         "url_credentials": zero})


def copied(tmp_path):
    """A copy of the repository's own files, by the instrument's one source (decision 77)."""
    from tools.mutants import copy_repository
    copy = tmp_path / "copy"
    copy.mkdir()
    copy_repository(ROOT, copy)
    return copy


def in_copy(tmp_path, copy, changed):
    """The copy's script, run as a process, its sha256s taken before one of its files is changed."""
    sha = lambda code: subprocess.run([sys.executable, "-I", "-B", "-c", code, str(copy)], capture_output=True, text=True).stdout.strip()
    pre = ("import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + '/src', sys.argv[1] + '/tools', sys.argv[1] + '/evaluation']\n"
           "from evaluation import blind\n")
    kit = sha(pre + f"print(blind.measured_by(blind.ROOT, {str(fake_gitleaks(tmp_path))!r}, blind.gitleaks.CONFIG))")
    harness = sha(pre + "print(blind.harness_sha256(blind.ROOT))")
    (copy / changed).write_text((copy / changed).read_text() + "\n")
    mark = tmp_path / "read-mark"
    folder = generator(tmp_path / "g", '["b-pass"]', "    return case(case_id)", head=f"open({str(mark)!r}, 'w').write('read')")
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run([sys.executable, "-I", "-B", str(copy / "evaluation" / "blind.py"), "--reserve", str(folder),
                           "--gitleaks", str(tmp_path / "fake-gitleaks"), "--out", str(out), "--kit-sha", kit,
                           "--harness-sha", harness], capture_output=True, text=True)
    return done.returncode, done.stdout.strip().splitlines()[-1:], mark.exists()


def test_a_frozen_set_changed_after_the_freeze_ends_the_script_before_the_read(tmp_path):  # BL15
    assert in_copy(tmp_path, copied(tmp_path), "evaluation/planted.py") == (3, ["blind: not frozen: the frozen sets"], False)


def test_a_file_the_script_imports_changed_ends_it_before_the_read(tmp_path):  # BL16
    assert in_copy(tmp_path, copied(tmp_path), "tools/counts.py") == (3, ["blind: not frozen: the harness"], False)


def test_a_reserve_of_no_case_is_a_stop(tmp_path):  # BL17
    folder = generator(tmp_path / "g", "[]", "    return case(case_id)")
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path))
    assert (code, files(out)) == (2, {"stop.json": {"stop": "the generator: no case", "counted": False}})


def test_the_seed_and_an_id_leave_the_run_by_their_form(tmp_path, monkeypatch):  # BL18
    table = caught((ModuleNotFoundError, AttributeError),
                   lambda: module().score([{**stand("token", "x", BLOCK), "id": "a.b" + "@" + "c.example.org"}], [PASS]))
    folder = generator(tmp_path / "g", IDS, BODY, head="SEED = 'nine'")
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), places=ideal, monkeypatch=monkeypatch)
    assert ([d["id"] for d in table[2]] if isinstance(table, tuple) else table, code,
            files(out).get("counts.json", {}).get("seed")) == (["#0"], 0, "str")


def test_a_usage_error_of_the_script_exits_4(tmp_path):  # BL19
    assert caught((ModuleNotFoundError, AttributeError, SystemExit), lambda: module().main([])) == "SystemExit: 4"


def test_the_run_of_the_places_raising_is_the_harness_s_stop_counted(tmp_path, monkeypatch):  # BL20
    folder = generator(tmp_path / "g", IDS, BODY)

    def raising(cases):
        raise RuntimeError("never shown")
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path), places=raising, monkeypatch=monkeypatch)
    assert (code, files(out)) == (2, {"stop.json": {"stop": "the harness: RuntimeError", "counted": True}})


@pytest.mark.parametrize("head, why", [("import os; os._exit(0)", "the generator: wrote nothing"),
                                       ("import time; time.sleep(5)", "the generator: past its limit")],
                         ids=["wrote-nothing", "past-its-limit"])
def test_the_generator_s_stop_says_the_reader_s_reason(tmp_path, monkeypatch, head, why):  # BL21
    monkeypatch.setattr(reader, "LIMIT", 1)
    folder = generator(tmp_path / "g", IDS, BODY, head=head)
    code, out = run(tmp_path, folder, fake_gitleaks(tmp_path))
    assert (code, files(out)) == (2, {"stop.json": {"stop": why, "counted": False}})
