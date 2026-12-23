"""The timing tool (PLAN.md, 2.3; the expectation of P2, T1 and T2, and of P3, T3 and T4), on its small setting."""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import timing  # noqa: E402
from venvs import SRC, make_venv  # noqa: E402

LABELS = ["detectors", "a commit of 2 files", "a commit of 5 files", "the trap", "the largest file", "the slowest search",
          "a dense file", "a history of 20 commits", "timing"]  # the dense file, from P5; the history, from P7


def labels(out):
    return [line.split(":")[0] for line in out]


def test_timing_passes_within_its_limits(capsys):  # T1
    code = timing.main(["--small"])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out), [line.endswith("within") for line in out[1:8]]) == (0, LABELS, [True] * 7)
    assert out[-1] == "timing: 7 measures; within their limits: 7"  # P7: TH1, the history read clean within its limit


def test_timing_fails_past_a_limit(capsys):  # T2
    code = timing.main(["--small", "--limits", "0", "0", "0"])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out), [line.endswith("past its limit") for line in out[1:4] + out[6:7]]) == (1, LABELS, [True] * 4)
    assert out[-1] == "timing: 7 measures; within their limits: 3"  # P7: the history's own limit is not among the three


def test_the_history_s_limit_is_a_limit(capsys):  # TH3, the expectation of P7
    code = timing.main(["--small", "--history-limit", "0"])
    out = capsys.readouterr().out.splitlines()
    assert (code, out[7].startswith("a history of 20 commits: "), out[7].endswith("past its limit"), out[-1]) == (
        1, True, True, "timing: 7 measures; within their limits: 6")


def test_timing_times_a_hook_by_its_python(tmp_path, capsys):  # T3, the expectation of P3
    python = make_venv(tmp_path / "venv")
    code = timing.main(["--small", "--python", str(python)])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)) == (0, LABELS[:-1] + ["the installed hook", "timing"])
    assert (", exit 0;" in out[-2], out[-2].endswith("within"), out[-1]) == (True, True, "timing: 8 measures; within their limits: 8")


def test_timing_fails_a_hook_that_fails(tmp_path, capsys):  # T4: a kit's line on its output, so only its exit fails it
    blocks = tmp_path / "blocks"
    blocks.write_text("#!/bin/sh\necho 'privacy kit: pre-commit: blocked' >&2\nexit 1\n")
    blocks.chmod(0o755)
    code = timing.main(["--small", "--python", str(blocks)])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)[-2], out[-2].endswith("; the hook did not pass")) == (1, "the installed hook", True)
    assert out[-1] == "timing: 8 measures; within their limits: 7"  # P7: the history's measure among them


def test_timing_fails_a_program_that_is_not_the_kit(capsys):  # T5, R-05
    code = timing.main(["--small", "--python", shutil.which("true")])
    out = capsys.readouterr().out.splitlines()
    assert (code, labels(out)[-2], out[-2].endswith("; it did not run the kit")) == (1, "the installed hook", True)
    assert out[-1] == "timing: 8 measures; within their limits: 7"  # P7: the history's measure among them


def test_timing_runs_the_kits_rules(capsys):  # T6, the expectation of P4
    code = timing.main(["--small"])
    out = capsys.readouterr().out.splitlines()
    assert (code, out[0], out[-1]) == (0, "detectors: the kit's rules (private_key, token, password_assignment, url_credentials, env_file, "
                                          "cpf, bare_11_digits, cnpj_numeric, cnpj_alphanumeric, phone, email, home_path), "
                                          "the private terms with 25 fake terms, and the tests' stall for the trap",  # P6, H
                                          "timing: 7 measures; within their limits: 7")  # P7: the history's measure


def test_timing_takes_a_dense_file(capsys):  # T7, the expectation of P5 (P2's reviewer, R-04)
    dense = re.compile(r"a dense file: [0-9]+\.[0-9]{3} s, exit 1, 100 findings; limit (10|0) s: (within|past its limit)")
    runs = []
    for limits in ([], ["--limits", "1", "0", "5"]):
        timing.main(["--small", *limits])
        line = [line for line in capsys.readouterr().out.splitlines() if line.startswith("a dense file: ")]
        runs.append(dense.fullmatch(line[0]).group(2) if len(line) == 1 and dense.fullmatch(line[0]) else line)
    assert runs == ["within", "past its limit"]


def test_the_history_s_summary_is_compared_whole():  # TH4 (decision 79; the reviewer's R-16)
    files = [(f"f{n}.txt", b"x") for n in range(6)]
    right = [f"kit: clean: 3 commits, {6 + 1 + 5 * 2} files, 0 tags, 1 name"]  # the first commit's files and the list, then five a commit
    wrong = ["kit: clean: 3 commits, 999 files, 0 tags, 1 name"]
    assert (timing.read_whole(right, files, 3), timing.read_whole(wrong, files, 3)) == (True, False)


def test_the_installed_hook_of_another_kit_is_said(tmp_path, capsys, monkeypatch):  # TM1 (the expectation of P11, E); the other measures stand in, so
    #   that the hook's alone runs
    monkeypatch.setattr(timing, "commit_time", lambda files: (0.0, 0, []))
    monkeypatch.setattr(timing, "history_time", lambda files, commits: (0.0, 0, []))
    monkeypatch.setattr(timing, "own_files", lambda: [SRC / "privacy_kit" / name for name in ("__init__.py", "cli.py")])
    got = []
    for name, more in (("same", ""), ("other", "# another\n")):
        shutil.copytree(SRC / "privacy_kit", tmp_path / name / "privacy_kit", ignore=shutil.ignore_patterns("__pycache__"))
        with (tmp_path / name / "privacy_kit" / "rules.py").open("a") as handle:
            handle.write(more)
        timing.main(["--small", "--limits", "60", "60", "60", "--python", str(make_venv(tmp_path / f"venv-{name}", tmp_path / name))])
        got.append(capsys.readouterr().out.splitlines()[-2:])
    assert ([line.rpartition(": ")[2] for line, _ in got], [last.rpartition(" ")[2] for _, last in got]) == (
        ["within", "within; its kit is not the one named above"], ["3", "2"])
