"""The launcher of the single run (P9's expectation, D5 and the review's fixes; decision 121; the preparation's items P3, P10
and P14): R's profile around the whole script, `-D RESERVE=<the reserve's real path>`, the three paths resolved, the result's
folder checked, R's table checked, a new `TMPDIR` removed after the run and its removal checked, the launcher's own signals
ending the child, an environment by an allow-list, the child's output and error into files, one line on the screen in the
script's own forms. A fake sandbox, written by the test, records what it is given and does what its plan says; the real
profile is proved by R's probes and by the run's rehearsal, outside the suite.
"""
import importlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
FAKE = '''#!{python}
import json, os, signal, sys, time
from pathlib import Path
here = Path(sys.argv[0])
plan = json.loads(here.with_suffix(".json").read_text())
seen = here.with_suffix(".seen")
runs = json.loads(seen.read_text()) if seen.exists() else []
runs.append({{"argv": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd(), "tmp_is_dir": os.path.isdir(os.environ.get("TMPDIR", "-"))}})
seen.write_text(json.dumps(runs))
if plan.get("lock"):
    locked = Path(os.environ["TMPDIR"], "locked")
    locked.mkdir()
    (locked / "a").write_text("x")
    locked.chmod(0o500)
if plan.get("pidfile"):
    Path(plan["pidfile"]).write_text(str(os.getpid()))
if plan.get("sleep"):
    time.sleep(plan["sleep"])
if plan.get("kill"):
    os.kill(os.getpid(), signal.SIGKILL)
sys.stdout.write(plan.get("line", "blind: done") + "\\n")
sys.stderr.write(plan.get("error", ""))
sys.exit(plan.get("exit", 0))
'''


def module():
    return importlib.import_module("evaluation.launch")


def sandbox(tmp_path, **plan):
    path = tmp_path / "fake-sandbox"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(0o755)
    path.with_suffix(".json").write_text(json.dumps(plan))
    return path


def runs(fake):
    seen = fake.with_suffix(".seen")
    return json.loads(seen.read_text()) if seen.exists() else []


def environment(monkeypatch):
    for key, value in {"LANG": "C", "LC_ALL": "C", "USER": "kit", "LOGNAME": "kit", "P9_SESSION_TOKEN": "x" * 8}.items():
        monkeypatch.setenv(key, value)


def arguments(tmp_path, fake, reserve, out, extra=()):
    return ["--reserve", str(reserve), "--gitleaks", "/a/gitleaks", "--out", str(out), "--kit-sha", "k" * 64,
            "--harness-sha", "h" * 64, "--python", "/a/python", "--sandbox", str(fake), "--tmp-parent", str(tmp_path), *extra]


def launch(tmp_path, fake, reserve, monkeypatch, out=None):
    environment(monkeypatch)
    out = out or tmp_path / "out"
    out.mkdir(exist_ok=True)
    code = caught((ModuleNotFoundError, AttributeError, SystemExit), lambda: module().main(arguments(tmp_path, fake, reserve, out)))
    seen = runs(fake)
    return code, seen[-1] if seen else {}, out


def a_reserve(tmp_path):
    reserve = tmp_path / "reserve"
    reserve.mkdir()
    return reserve


def test_the_profile_wraps_the_script_with_an_allowed_environment_and_a_new_tmpdir(tmp_path, monkeypatch):  # LA1
    reserve = a_reserve(tmp_path)
    code, seen, out = launch(tmp_path, sandbox(tmp_path), reserve, monkeypatch)
    argv = seen.get("argv", [])
    given = sorted(key for key in seen.get("env", {}) if not key.startswith("__CF_"))  # macOS adds its own to every child
    assert (code, argv, given, seen.get("tmp_is_dir"), seen.get("cwd") == seen.get("env", {}).get("TMPDIR", "").rstrip("/"),
            seen.get("env", {}).get("TMPDIR", "").startswith(str(tmp_path / "blind-run."))) == (
        0, ["-f", str(ROOT / "evaluation" / "reserve-sandbox.sb"), "-D", f"RESERVE={os.path.realpath(reserve)}", "/a/python",
            "-I", "-B", str(ROOT / "evaluation" / "blind.py"), "--reserve", os.path.realpath(reserve), "--gitleaks",
            "/a/gitleaks", "--out", os.path.realpath(out), "--kit-sha", "k" * 64, "--harness-sha", "h" * 64],
        sorted(key for key in ("PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "TMPDIR") if key in os.environ or key == "TMPDIR"),
        True, True, True)


def test_the_reserve_given_through_a_link_is_denied_by_its_real_path(tmp_path, monkeypatch):  # LA2
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real)
    code, seen, _ = launch(tmp_path, sandbox(tmp_path), link, monkeypatch)
    assert (code, seen.get("argv", [None] * 4)[3]) == (0, f"RESERVE={os.path.realpath(real)}")


def test_the_child_s_error_goes_to_its_file_and_its_exit_through(tmp_path, monkeypatch, capfd):  # LA3
    code, _, out = launch(tmp_path, sandbox(tmp_path, error="a line of the child's error\n", exit=2), a_reserve(tmp_path),
                          monkeypatch)
    printed = capfd.readouterr()
    err = (out / "blind.stderr").read_text() if (out / "blind.stderr").exists() else None
    assert (code, printed.out.splitlines(), printed.err, err) == (
        2, ["launch: exit 2; blind: done"], "", "a line of the child's error\n")


def test_the_new_tmpdir_is_gone_after_the_run(tmp_path, monkeypatch):  # LA4
    code, seen, _ = launch(tmp_path, sandbox(tmp_path, exit=1), a_reserve(tmp_path), monkeypatch)
    tmpdir = seen.get("env", {}).get("TMPDIR")
    assert (code, tmpdir is not None and not os.path.exists(tmpdir)) == (1, True)


def test_relative_paths_reach_the_child_resolved(tmp_path, monkeypatch):  # LA5
    environment(monkeypatch)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out").mkdir()
    fake, reserve = sandbox(tmp_path), a_reserve(tmp_path)
    args = ["--reserve", str(reserve), "--gitleaks", "g", "--out", "out", "--kit-sha", "k" * 64, "--harness-sha", "h" * 64,
            "--python", "p", "--sandbox", str(fake), "--tmp-parent", str(tmp_path)]
    code = caught((ModuleNotFoundError, AttributeError), lambda: module().main(args))
    argv = (runs(fake) or [{}])[-1].get("argv", [])
    value = lambda flag: argv[argv.index(flag) + 1] if flag in argv else None
    assert (code, argv[4:5], value("--gitleaks"), value("--out")) == (
        0, [os.path.realpath(tmp_path / "p")], os.path.realpath(tmp_path / "g"), os.path.realpath(tmp_path / "out"))


@pytest.mark.parametrize("shape", ["missing", "not-empty", "under-the-denied-folder"])
def test_a_result_s_folder_that_cannot_serve_is_refused_before_the_run(tmp_path, monkeypatch, shape):  # LA6
    environment(monkeypatch)
    fake, reserve = sandbox(tmp_path), a_reserve(tmp_path)
    out = {"missing": tmp_path / "none", "not-empty": tmp_path / "full", "under-the-denied-folder": reserve / "out"}[shape]
    if shape != "missing":
        out.mkdir()
    if shape == "not-empty":
        (out / "a").write_text("x")
    code = caught((ModuleNotFoundError, AttributeError, FileNotFoundError),
                  lambda: module().main(arguments(tmp_path, fake, reserve, out)))
    assert (code, runs(fake), sorted(p.name for p in tmp_path.glob("blind-run.*"))) == (4, [], [])


def test_a_changed_isolation_ends_the_launcher_before_the_run(tmp_path, monkeypatch):  # LA7
    environment(monkeypatch)
    fake, reserve = sandbox(tmp_path), a_reserve(tmp_path)
    (tmp_path / "out").mkdir()
    launch_module = caught((ModuleNotFoundError,), module)
    monkeypatch.setattr(launch_module, "isolation", lambda root: {"probes/raises.py": "0" * 64}, raising=False)
    code = caught((ModuleNotFoundError, AttributeError), lambda: launch_module.main(arguments(tmp_path, fake, reserve, tmp_path / "out")))
    assert (code, runs(fake)) == (3, [])


def test_a_signal_to_the_launcher_ends_the_child_and_removes_its_folder(tmp_path):  # LA8
    reserve, out, pidfile = a_reserve(tmp_path), tmp_path / "out", tmp_path / "pid"
    out.mkdir()
    fake = sandbox(tmp_path, sleep=30, pidfile=str(pidfile))
    env = {key: os.environ[key] for key in ("PATH", "HOME") if key in os.environ}
    launcher = subprocess.Popen([sys.executable, "-I", "-B", str(ROOT / "evaluation" / "launch.py"),
                                 *arguments(tmp_path, fake, reserve, out)], env=env, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 20
    while not pidfile.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    launcher.send_signal(signal.SIGTERM)
    code = launcher.wait(timeout=30)
    child = int(pidfile.read_text()) if pidfile.exists() else None
    alive = child is not None and subprocess.run(["kill", "-0", str(child)], capture_output=True).returncode == 0
    assert (code, alive, sorted(p.name for p in tmp_path.glob("blind-run.*"))) == (128 + signal.SIGTERM, False, [])


def test_a_folder_the_removal_cannot_empty_is_said(tmp_path, monkeypatch, capsys):  # LA9
    launch_module = caught((ModuleNotFoundError,), module)
    monkeypatch.setattr(launch_module.shutil, "rmtree", lambda path, ignore_errors=False: None)
    code, _, _ = launch(tmp_path, sandbox(tmp_path), a_reserve(tmp_path), monkeypatch)
    left = sorted(p.name for p in tmp_path.glob("blind-run.*"))
    for folder in tmp_path.glob("blind-run.*"):
        folder.rmdir()
    assert (code, capsys.readouterr().out.splitlines()[-1:], len(left)) == (5, ["launch: tmp left"], 1)


def test_a_folder_left_unwritable_is_removed_on_the_second_try(tmp_path, monkeypatch):  # LA9b
    code, seen, _ = launch(tmp_path, sandbox(tmp_path, lock=True), a_reserve(tmp_path), monkeypatch)
    assert (code, sorted(p.name for p in tmp_path.glob("blind-run.*"))) == (0, [])


def test_a_last_line_of_no_form_of_the_script_s_is_not_printed(tmp_path, monkeypatch, capsys):  # LA10
    code, _, _ = launch(tmp_path, sandbox(tmp_path, line="a line of another shape"), a_reserve(tmp_path), monkeypatch)
    assert (code, capsys.readouterr().out.splitlines()[-1:]) == (0, ["launch: exit 0; another line"])


def test_a_usage_error_exits_4(tmp_path, monkeypatch):  # LA11
    environment(monkeypatch)
    assert caught((ModuleNotFoundError, AttributeError, SystemExit), lambda: module().main(["--reserve", str(tmp_path)])) == (
        "SystemExit: 4")


def test_a_child_ended_by_a_signal_is_said_so(tmp_path, monkeypatch, capsys):  # LA12
    code, _, _ = launch(tmp_path, sandbox(tmp_path, kill=True), a_reserve(tmp_path), monkeypatch)
    assert (code, capsys.readouterr().out.splitlines()[-1:]) == (128 + 9, ["launch: signal 9; no line"])


def test_a_sandbox_command_that_does_not_exist_is_one_line(tmp_path, monkeypatch, capsys):  # LA13
    environment(monkeypatch)
    reserve, out = a_reserve(tmp_path), tmp_path / "out"
    out.mkdir()
    code = caught((ModuleNotFoundError, AttributeError, OSError),
                  lambda: module().main(arguments(tmp_path, tmp_path / "no-such-sandbox", reserve, out)))
    assert (code, capsys.readouterr().out.splitlines()[-1:], sorted(p.name for p in tmp_path.glob("blind-run.*"))) == (
        4, ["launch: the sandbox's command cannot start"], [])


def test_two_runs_take_two_folders(tmp_path, monkeypatch):  # LA14
    fake, reserve = sandbox(tmp_path), a_reserve(tmp_path)
    launch(tmp_path, fake, reserve, monkeypatch, out=tmp_path / "out1")
    launch(tmp_path, fake, reserve, monkeypatch, out=tmp_path / "out2")
    folders = [run.get("env", {}).get("TMPDIR") for run in runs(fake)]
    assert (len(folders), len(set(folders))) == (2, 2)
