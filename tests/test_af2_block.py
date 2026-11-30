"""AF2's close: the code-review pass's seven points (decision 96; the expectation's section N): the clock's collection read by
its exit, a door's call by its bare name alone, a red proved by a FAILED line alone, the group's end that fails followed by the
child's end within a grace, an unmutated run past its limit named as such, Git's white space in the identities list's last places,
and `Invalid` rebuilt by copy and pickle. The instrument's cases run on AF's stand-in project; none holds a value.
"""
import copy
import os
import pickle
import signal
import subprocess

from caught import caught
from ready import ready_first
from test_af2_identity import parsed
from test_af2_instrument import form_on, instrument, mutants, stand_in
from test_af_instrument import FILES

REFUSING = FILES["conftest.py"] + ('''

def pytest_collection_modifyitems(config, items):
    if config.getoption("markexpr") == "clock":
        raise RuntimeError("the clock's collection refused, in this stand-in alone")
''')


def test_a_clock_s_collection_that_fails_stops_the_run(tmp_path):  # BK1
    project = stand_in(tmp_path / "p", ["makes-slow"], {"conftest.py": REFUSING})
    assert mutants(project, "--only", "makes-slow") == (1, ["the clock's tests could not be read: no mutant can be judged"])


def test_a_door_s_call_by_an_attribute_is_no_door(tmp_path, capsys):  # BK3
    cli = "import subprocess\n\n\ndef main():\n    try:\n        subprocess.run(['x'])\n    except Exception:\n        pass\n"
    code = form_on(tmp_path, {"src/privacy_kit/cli.py": cli}, ["src/privacy_kit/cli.py"])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "src/privacy_kit/cli.py:7: main: a generic except", "broad_except: 1 files read; generic excepts: 1"])


def test_a_door_s_call_in_a_nested_function_is_no_door(tmp_path, capsys):  # BK4
    cli = "def main():\n    try:\n        def later():\n            run()\n    except Exception:\n        pass\n"
    code = form_on(tmp_path, {"src/privacy_kit/cli.py": cli}, ["src/privacy_kit/cli.py"])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "src/privacy_kit/cli.py:5: main: a generic except", "broad_except: 1 files read; generic excepts: 1"])


def test_an_error_line_by_assertion_is_no_red():  # BK5: a fixture's, not the test's own assertion
    from tools import no_red
    assert no_red.red("ERROR tests/test_a.py::test_x - AssertionError\nFAILED tests/test_a.py::test_y - AssertionError\n") == {
        ("tests/test_a.py", "test_y")}


def refusing_end(error=PermissionError):
    """os.killpg as when the group cannot be ended: nothing ended, the error raised."""
    def kill(pid, sig):
        raise error(1, "the group's end refused")
    return kill


HOLDER = 'sleep 12 &\necho $! > "$PWD/held"\nsleep 12\n'  # a grandchild holds the pipe past the child; its id written first


def state(folder):
    """The grandchild's state: "alive", "gone" (a process ended and not yet reaped counts as gone) or "never started"."""
    held = folder / "held"
    if not held.is_file():
        return "never started"
    stat = subprocess.run(["ps", "-o", "stat=", "-p", held.read_text().strip()], capture_output=True, text=True).stdout.strip()
    return "alive" if stat and not stat.startswith("Z") else "gone"


def ended(folder, killpg):
    """The grandchild ended by its group, with the real killpg, so that no process holds a pipe past its own test (in the CI and
    in the whole list's copies); its state after, polled a moment for its end."""
    held = folder / "held"
    if held.is_file():
        pid = int(held.read_text().strip())
        try:
            killpg(os.getpgid(pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
    for _ in range(50):
        if state(folder) != "alive":
            break
        subprocess.run(["sleep", "0.1"])
    return state(folder)


def test_the_instrument_s_run_gives_up_the_pipe_after_its_grace(tmp_path, monkeypatch):  # BK6
    tool, real = instrument(), os.killpg
    monkeypatch.setattr(os, "killpg", refusing_end())
    ready_first(monkeypatch, tool, tmp_path / "held")  # the limit from the holder's own word (decision 108)
    try:
        got = caught((PermissionError,), lambda: tool.limited(["sh", "-c", HOLDER], str(tmp_path), dict(os.environ), 0.3))
        when_back = state(tmp_path)
    finally:
        after = ended(tmp_path, real)
    assert (got, when_back, after) == ((None, ""), "alive", "gone")  # it gave up the pipe, the holder alive then, and ended here


def test_the_runner_s_call_gives_up_the_pipe_after_its_grace(tmp_path, monkeypatch):  # BK7
    from evaluation import runner
    python = tmp_path / "holder"
    python.write_text("#!/bin/sh\n" + HOLDER)
    python.chmod(0o755)
    real = os.killpg
    monkeypatch.setattr(os, "killpg", refusing_end())
    ready_first(monkeypatch, runner, tmp_path / "held")  # the limit from the holder's own word (decision 108)
    try:
        got = caught((PermissionError,), lambda: runner.kit(str(python), str(tmp_path), dict(os.environ), "ships", "commit", limit=0.3))
        when_back = state(tmp_path)
    finally:
        after = ended(tmp_path, real)
    assert (got, when_back, after) == (None, "alive", "gone")  # it gave up the pipe, the holder alive then, and ended here


SLOW_ALONE = '''

def test_takes_its_time():
    assert label("t") == "T"
    time.sleep(3)
'''


def test_an_unmutated_run_past_its_limit_is_named_as_such(tmp_path):  # BK8
    project = stand_in(tmp_path / "p", [], {"test_slow_alone.py": "import time\n\nfrom privacy_kit.personal import label\n" + SLOW_ALONE})
    (project / "mutants.json").write_text(
        '[{"id": "label-first", "kills": "test_slow_alone.py::test_takes_its_time", "file": "src/privacy_kit/personal.py", '
        '"old": "text.upper()", "new": "text.lower()"}]')
    assert mutants(project, "--case-limit", "2", "--only", "label-first") == (1, [
        "label-first: error (its unmutated case passed its limit)", "mutants: 1; killed by their case: 0"])


def test_a_name_starting_with_a_no_break_space_and_a_hash_is_no_comment():  # BK9
    line = " #Kit Test <kit@example.com>"
    assert parsed(line) == {line}


def test_a_continuation_line_of_a_space_and_a_no_break_space_is_in_the_span():  # BK10
    from privacy_kit import identities
    value = "Kit Test <kit@example.com>"
    message = f"A change\n\nCo-authored-by: {value}\n  \n"
    found, unplaced = identities.trailers(message, [f"Co-authored-by: {value}  "])
    begin = message.index(value)
    end = message.index("\n  ") + 1 + len("  ")
    assert (found, unplaced) == ([(3, f"{value}  ", (begin, end))], 0)


def test_an_invalid_is_rebuilt_by_copy_and_pickle():  # BK11
    from evaluation import reader
    error = reader.Invalid("c", "rule")
    rebuilt = [caught((TypeError,), lambda: copy.copy(error)), caught((TypeError,), lambda: pickle.loads(pickle.dumps(error)))]
    assert [(str(e), getattr(e, "field", None)) if isinstance(e, reader.Invalid) else e for e in rebuilt] == [("c: rule", "rule")] * 2
