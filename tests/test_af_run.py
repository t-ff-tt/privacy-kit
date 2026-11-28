"""P9's run (AF's expectation, C, E and F; decision 84, with its notes): `run_places` in two phases, chained, every case built
and read back before the kit runs on any; a case decided without the kit is "not measured", with its class; what depends on
the kit's output is an outcome of its own, which `same()` never equals to an expected one, one order deciding between two.

Most cases run a stand-in kit, a script given to the runner as its Python, which prints, by the mode it is called in, the lines
and the exit code a test names in its environment; the rest run the kit itself. Every case is a stand-in, its identities at
reserved domains and its values built at run time.
"""
import json
import os
import random
import subprocess
import sys
import time

import pytest

from caught import caught
from evaluation import planted, reader
from evaluation.masked import MaskedValue

WHO = "Lume Rava <lume.rava@example.org>"
STANDIN = '''#!{python}
import json, os, subprocess, sys, time
plan = json.loads(os.environ["AF_STANDIN"])
kit = sys.argv[6:]
mode = "pre-push" if "pre-push" in kit else "commit-msg" if "commit-msg" in kit else "commit"
default = {{"commit": [0, ["kit: clean: 1 file"]], "commit-msg": [0, ["kit: clean: the message"]],
           "pre-push": [0, ["kit: clean: 1 commit, 0 files, 1 tag, 1 name"]]}}
code, lines = plan.get(mode, default[mode])
if plan.get("sleep") and mode == "commit":
    child = subprocess.Popen(["sleep", "30"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # off the pipe the runner reads
    with open(plan["child"], "w") as handle:
        handle.write(str(child.pid))
    time.sleep(plan["sleep"])
sys.stdout.write("".join(line + "\\n" for line in lines))
sys.exit(code)
'''


@pytest.fixture
def standin(tmp_path, monkeypatch):
    """The stand-in kit's path, and a function that sets the lines and codes it gives, by mode."""
    path = tmp_path / "standin"
    path.write_text(STANDIN.format(python=sys.executable))
    path.chmod(0o755)
    return str(path), lambda plan: monkeypatch.setenv("AF_STANDIN", json.dumps(plan))


def placed(files=(("a.md", b"one\n"),), message=None, author=None, committer=None, tag=None, terms=None):
    return {"files": [{"path": MaskedValue("path", p), "data": MaskedValue("data", d)} for p, d in files],
            "message": None if message is None else MaskedValue("message", message),
            "author": None if author is None else MaskedValue("author", author),
            "committer": None if committer is None else MaskedValue("committer", committer),
            "tag": None if tag is None else {k: MaskedValue(f"tag_{k}", v) for k, v in tag.items()},
            "terms": None if terms is None else MaskedValue("terms", terms)}


TAG = {"name": "v1", "tagger": reader.DEFAULT_IDENTITY, "message": "A tag\n"}


def named():
    """The exceptions this file's cases name, read when one comes (decision 88): any other rises."""
    return (reader.ReaderError, reader.Invalid)


def places(cases, python=None):
    from evaluation.runner import run_places
    return caught(named, lambda: run_places(cases, **({"python": python} if python else {})))


def cpf_text(seed):
    value = planted.cpf(random.Random(seed))
    return f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"


GENERATOR = '''SEED = 5


def case(case_id, **extra):
    base = {{"id": case_id, "rule": "cpf", "near_miss": False, "files": [{{"path": "a.md", "data": b"one\\n"}}], "message": None,
            "author": None, "committer": None, "tag": None, "terms": None,
            "expected": {{"without_word": {{"outcome": "pass"}}, "with_word": {{"outcome": "pass"}}}}}}
    return {{**base, **extra}}


def cases():
    return {ids}


def build(case_id):
{body}
'''


def generator(folder, ids, body):
    folder.mkdir(parents=True)
    (folder / "reserve.py").write_text(GENERATOR.format(ids=ids, body=body))
    return folder


def not_measured(loaded):
    return [case.get("not_measured") for case in loaded[1]] if isinstance(loaded, tuple) else loaded


# C. The two phases

def test_every_build_comes_before_the_first_kit_call(monkeypatch):  # AP1
    log = []

    class Logged(subprocess.Popen):
        def __init__(self, args, *rest, **options):
            log.append("git" if os.path.basename(str(args[0])) == "git" else "kit")
            super().__init__(args, *rest, **options)

    monkeypatch.setattr(subprocess, "Popen", Logged)
    cases = [placed(), placed(files=(("a.md", f"{cpf_text('AF:AP1')}\n".encode()),)),
             placed(files=(("big.txt", b"x\n" * (1 << 20)),)), placed(tag=TAG)]
    got = places(cases)
    last_git = max(n for n, who in enumerate(log) if who == "git")
    assert (got, log.index("kit") > last_git) == ([
        {"outcome": "pass"}, {"outcome": "block", "findings": [{"types": ["cpf"], "place": "content", "file": 0, "line": 1}]},
        {"outcome": "review", "files": [0]}, {"outcome": "pass"}], True)


def test_a_case_that_breaks_the_interface_is_not_measured(tmp_path):  # AP2
    folder = generator(tmp_path / "g", '["g0", "g1", "g2", "g3"]', '    return case(case_id, near_miss=1) if case_id == "g1" else case(case_id)')
    assert not_measured(caught(named, lambda: reader.load(folder))) == [None, "interface: near_miss", None, None]


def test_a_case_git_records_otherwise_is_not_measured():  # AP3
    assert places([placed(author="Lume Rava; <lume.rava@example.org>", committer=WHO)]) == [
        {"outcome": "not_measured", "why": "recorded otherwise: author"}]


def test_a_build_that_fails_is_not_measured():  # AP4
    assert places([placed(tag={**TAG, "name": "v1..2"})]) == [{"outcome": "not_measured", "why": "build: tag"}]


@pytest.mark.parametrize("field, fields", [
    ("message", {"message": "a\ud800b\n"}),
    ("path", {"files": (("a\ud800.md", b"one\n"),)}),
    ("author", {"author": "Lu\0me <lume.rava@example.org>", "committer": WHO}),
], ids=["surrogate-message", "surrogate-path", "nul-author"])
def test_any_exception_of_a_build_is_not_measured(field, fields):  # AP4b, the build
    assert places([placed(**fields)]) == [{"outcome": "not_measured", "why": f"build: {field}"}]


def test_an_id_that_is_no_text_is_not_measured(tmp_path):  # AP4b, the load (split from its pair by rule 15, decision 88)
    folder = generator(tmp_path / "g", '[["g", 0], "g1"]', "    return case(case_id)")
    assert not_measured(caught(named, lambda: reader.load(folder))) == ["interface: id", None]


def test_an_id_that_repeats_is_not_measured(tmp_path):  # AP4b, the load
    folder = generator(tmp_path / "g", '["g0", "g0", "g1"]', "    return case(case_id)")
    assert not_measured(caught(named, lambda: reader.load(folder))) == [None, "interface: id", None]


def test_a_generator_s_case_that_raises_is_not_measured(tmp_path):  # AP17 (decision 84, its note of 07:56)
    folder = generator(tmp_path / "g", '["g0", "g1", "g2", "g3"]',
                       '    if case_id == "g2":\n        raise RuntimeError("no")\n    return case(case_id)')
    assert not_measured(caught(named, lambda: reader.load(folder))) == [None, None, "generator: RuntimeError", None]


# C. The kit's answers, by a stand-in kit

def test_an_exit_outside_0_1_3_in_the_message_mode_stops_the_case(standin):  # AP5
    python, plan = standin
    plan({"commit-msg": [4, ["kit: a configuration error"]]})
    got = places([placed()], python)
    assert (got, caught(named, lambda: reader.same({"outcome": "pass"}, got[0]))) == ([{"outcome": "stopped"}], False)


def test_an_exit_2_in_the_push_mode_stops_the_case(standin):  # AP5b
    python, plan = standin
    plan({"pre-push": [2, ["usage"]]})
    assert places([placed(tag=TAG)], python) == [{"outcome": "stopped"}]


def test_a_line_read_by_no_shape_is_unread(standin):  # AP6
    python, plan = standin
    plan({"commit": [0, ["what is this", "kit: clean: 1 file"]]})  # coherent but for its crooked line
    assert places([placed()], python) == [{"outcome": "unread"}]


@pytest.mark.parametrize("step", [[0, []], [1, ["kit: clean: 1 file"]], [1, ["a.md:1: cpf", "a.md:2: cpf", "kit: blocked: 1 finding"]]],
                         ids=["nothing", "clean-exit-1", "two-for-one"])
def test_a_summary_that_disagrees_is_incoherent(standin, step):  # AP7
    python, plan = standin
    plan({"commit": step})
    assert places([placed()], python) == [{"outcome": "incoherent"}]


def test_the_push_mode_s_summary_counts_places():  # AP7b, the kit itself: a tag's message with a NUL is in review
    assert places([placed(tag={**TAG, "message": "A tag\0with a nul\n"})]) == [{"outcome": "review", "files": []}]


@pytest.mark.parametrize("line", ["a.md: review: its search passed 2 s; to let it pass, add a whole-file exception",
                                  "a.md: review: its search failed; to let it pass, add a whole-file exception"],
                         ids=["by-time", "by-failure"])
def test_a_review_by_the_engine_is_time(standin, line):  # AP8
    python, plan = standin
    plan({"commit": [3, [line, "kit: review: 1 file"]]})
    assert places([placed()], python) == [{"outcome": "time"}]


@pytest.mark.parametrize("mode, line, summary", [
    ("commit", "[a path whose search passed 2 s]: review: its path's search passed 2 s; rename it", "kit: review: 1 file"),
    ("pre-push", "ref [a name not searched]: review: its search passed 2 s; rename it", "kit: review: 1 place"),
    ("commit-msg", "message: review: its search passed 2 s", "kit: review: 1 file"),
], ids=["path", "name", "message"])
def test_a_review_with_no_file_is_read_by_its_reason(standin, mode, line, summary):  # AP8b
    python, plan = standin
    plan({mode: [3, [line, summary]]})
    assert places([placed(tag=TAG)], python) == [{"outcome": "time"}]


def test_a_case_past_the_harness_s_limit_is_harness_time(standin, tmp_path, monkeypatch):  # AP9
    from evaluation import runner
    python, plan = standin
    child = tmp_path / "child"
    plan({"sleep": 3, "child": str(child)})
    monkeypatch.setattr(runner, "CASE_LIMIT", 1, raising=False)
    got = places([placed(), placed()], python)
    pid = int(child.read_text())
    alive = True
    for _ in range(40):
        try:
            os.kill(pid, 0)
            if subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip().startswith("Z"):
                alive = False
                break
        except ProcessLookupError:
            alive = False
            break
        time.sleep(0.05)
    if alive:
        os.kill(pid, 9)
    assert (got, alive) == ([{"outcome": "harness time"}, {"outcome": "harness time"}], False)


def test_the_harness_s_limit(monkeypatch):  # AP9b: the limit run_places gives each case's calls, read where it is used
    from evaluation import runner
    given = []
    monkeypatch.setattr(runner, "answered", lambda n, ready, python, branch, limit: given.append(limit) or {"outcome": "pass"})
    runner.run_places([placed()])
    assert given == [120]


@pytest.mark.parametrize("commit, expected", [
    ([1, ["a.md:1: cpf", "kit: blocked: 1 finding"]],
     {"outcome": "block", "findings": [{"types": ["cpf"], "place": "content", "file": 0, "line": 1}]}),
    ([0, ["kit: clean: 1 file"]], {"outcome": "review", "files": []}),
], ids=["with-a-finding", "alone"])
def test_a_message_s_review_joins_the_case(standin, commit, expected):  # AP10
    python, plan = standin
    plan({"commit": commit, "commit-msg": [3, ["message: review: binary; write the message as text", "kit: review: 1 file"]]})
    assert places([placed()], python) == [expected]


def test_a_tag_s_review_joins_the_case(standin):  # AP11
    python, plan = standin
    plan({"pre-push": [3, ["tag v1: message: review: binary; write the message as text", "kit: review: 1 place"]]})
    assert places([placed(tag=TAG)], python) == [{"outcome": "review", "files": []}]


@pytest.mark.parametrize("files, shown", [((("a.md", b"one\n"),), "zz.md:1: cpf"),
                                          ((("a1.md", b"one\n"), ("a2.md", b"two\n")), "a[cpf].md:1: cpf")],
                         ids=["none", "two"])
def test_a_shown_path_that_matches_none_or_two_is_unread_path(standin, files, shown):  # AP12
    python, plan = standin
    plan({"commit": [1, [shown, "kit: blocked: 1 finding"]]})
    assert places([placed(files=files)], python) == [{"outcome": "unread path"}]


def test_a_generator_that_fails_stops(tmp_path):  # AP13
    folder = generator(tmp_path / "g", '["g0"]', "    return case(case_id)")
    (folder / "reserve.py").write_text("raise RuntimeError('no')\n")
    assert caught(named, lambda: reader.load(folder)) == "ReaderError: the generator failed: RuntimeError"


def test_a_wrapper_that_writes_nothing_stops(tmp_path):  # AP13b
    folder = generator(tmp_path / "g", '["g0"]', "    return case(case_id)")
    assert caught(named, lambda: reader.load(folder, wrapper=("sh", "-c", "exit 0", "w"))) == "ReaderError: the generator wrote nothing"


@pytest.mark.parametrize("outcome", ["stopped", "harness time", "incoherent", "unread", "unread path", "time", "not_measured"])
def test_same_never_equals_a_new_outcome_to_an_expected_pass(outcome):  # AP14
    assert reader.same({"outcome": "pass"}, {"outcome": outcome}) is False


def test_the_report_counts_each_class_apart():  # AP15
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import counts as tool
    found = {"outcome": "block", "findings": [{"types": ["token"], "place": "content", "file": 0, "line": 1}]}
    built = [{"id": f"token-0{n}", "rule": "token", "expected": {"without_word": found}} for n in (1, 2)]
    got = [{"outcome": "not_measured", "why": "recorded otherwise: author"}, {"outcome": "stopped"}]
    assert caught(named, lambda: tool.kit_report(built, got, [], {"outcome": "pass"})) == ([
        "kit, not measured, without_word: token-01: recorded otherwise: author",
        "kit, not as expected, without_word: token-02: stopped",
        "kit, planted token content, without_word: 0 of 1 as expected; of 2 cases, not measured: 1; stopped: 1",
        "kit, without_word: the planted set's other cases: 0; with a finding of the kit's types: 0",
        "kit, without_word: the clean set: 0 files; hits: 0"], 1)


def test_time_wins_over_block(standin):  # AP16 (split by rule 15, decision 88)
    python, plan = standin
    plan({"commit": [1, ["a.md:1: cpf", "b.md: review: its search passed 2 s; to let it pass, add a whole-file exception",
                         "kit: blocked: 1 finding; 1 file in review"]]})
    assert places([placed(files=(("a.md", b"one\n"), ("b.md", b"two\n")))], python) == [{"outcome": "time"}]


@pytest.mark.parametrize("plan_, expected", [
    ({"commit": [1, ["a.md:1: cpf", "kit: blocked: 1 finding"]], "commit-msg": [4, ["kit: x"]]}, "stopped"),
    ({"commit": [1, ["what is this", "kit: clean: 1 file"]]}, "incoherent"),
], ids=["stopped-over-block", "incoherent-over-unread"])
def test_one_order_decides_between_two_outcomes(standin, plan_, expected):  # AP16b
    python, plan = standin
    plan(plan_)
    assert places([placed()], python) == [{"outcome": expected}]


# F. The clean set's tag

def test_clean_cases_with_a_tag_pass():  # AT1
    from evaluation import clean
    made = [f for f in clean.files() if f["path"].reveal().endswith((".md", ".txt"))][:3]
    cases = [placed(tag={**TAG, "name": f"v1.0.{n}", "message": f["data"].reveal().decode()}) for n, f in enumerate(made)]
    assert (len(cases), places(cases)) == (3, [{"outcome": "pass"}] * 3)


# decision 89: one function says whether a case was measured, for the planted cases, the other cases and the clean set

def counts_tool():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import counts
    return counts


def test_a_clean_set_not_measured_is_named_and_fails():  # CM1: its 0 only when it was measured
    lines, code = counts_tool().kit_report([], [], [], {"outcome": "incoherent"})
    assert (lines[-1], code) == ("kit, without_word: the clean set: 0 files; not measured: incoherent", 1)


def test_a_clean_set_not_built_is_named_with_its_why():  # CM2
    lines, code = counts_tool().kit_report([], [], [], {"outcome": "not_measured", "why": "build: index"})
    assert (lines[-1], code) == ("kit, without_word: the clean set: 0 files; not measured: build: index", 1)


def test_another_case_not_measured_is_named_and_fails():  # CM3
    case = {"id": "bare_11_digits-02", "rule": "bare_11_digits", "expected": {"without_word": {"outcome": "pass"}}}
    lines, code = counts_tool().kit_report([case], [{"outcome": "stopped"}], [], {"outcome": "pass"})
    assert (lines[0], code) == ("kit, another case not measured, without_word: bare_11_digits-02: stopped", 1)
