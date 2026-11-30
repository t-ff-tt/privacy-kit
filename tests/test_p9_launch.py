"""The launcher of the single run (P9's expectation, D5; the preparation's items P3, P10 and P14): R's profile around the whole
script, `-D RESERVE=<the reserve's real path>`, a new `TMPDIR` removed after the run, an environment by an allow-list, the
child's output and error into files, one line on the screen. A fake sandbox, written by the test, records what it is given
and exits as its plan says; the real profile is proved by R's probes and by the run's rehearsal, outside the suite.
"""
import importlib
import json
import os
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
FAKE = '''#!{python}
import json, os, sys
from pathlib import Path
here = Path(sys.argv[0])
plan = json.loads(here.with_suffix(".json").read_text())
here.with_suffix(".seen").write_text(json.dumps({{"argv": sys.argv[1:], "env": dict(os.environ), "cwd": os.getcwd(),
                                                 "tmp_is_dir": os.path.isdir(os.environ.get("TMPDIR", "-"))}}))
sys.stdout.write("blind: done\\n")
sys.stderr.write(plan.get("error", ""))
sys.exit(plan.get("exit", 0))
'''


def sandbox(tmp_path, **plan):
    path = tmp_path / "fake-sandbox"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(0o755)
    path.with_suffix(".json").write_text(json.dumps(plan))
    return path


def launch(tmp_path, fake, reserve, monkeypatch):
    for key, value in {"LANG": "C", "LC_ALL": "C", "USER": "kit", "LOGNAME": "kit", "P9_SESSION_TOKEN": "x" * 8}.items():
        monkeypatch.setenv(key, value)
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    args = ["--reserve", str(reserve), "--gitleaks", "/a/gitleaks", "--out", str(out), "--kit-sha", "k" * 64,
            "--harness-sha", "h" * 64, "--python", "/a/python", "--sandbox", str(fake), "--tmp-parent", str(tmp_path)]
    code = caught((ModuleNotFoundError, AttributeError), lambda: importlib.import_module("evaluation.launch").main(args))
    seen = fake.with_suffix(".seen")
    return code, json.loads(seen.read_text()) if seen.exists() else {}, out


def test_the_profile_wraps_the_script_with_an_allowed_environment_and_a_new_tmpdir(tmp_path, monkeypatch):  # LA1
    reserve = tmp_path / "reserve"
    reserve.mkdir()
    code, seen, _ = launch(tmp_path, sandbox(tmp_path), reserve, monkeypatch)
    argv = seen.get("argv", [])
    given = sorted(key for key in seen.get("env", {}) if not key.startswith("__CF_"))  # macOS adds its own to every child
    assert (code, argv[:4], argv[4:8], given, seen.get("tmp_is_dir"),
            seen.get("env", {}).get("TMPDIR", "").startswith(str(tmp_path / "blind-run."))) == (
        0, ["-f", str(ROOT / "evaluation" / "reserve-sandbox.sb"), "-D", f"RESERVE={os.path.realpath(reserve)}"],
        ["/a/python", "-I", "-B", str(ROOT / "evaluation" / "blind.py")],
        sorted(key for key in ("PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "TMPDIR") if key in os.environ or key == "TMPDIR"),
        True, True)


def test_the_reserve_given_through_a_link_is_denied_by_its_real_path(tmp_path, monkeypatch):  # LA2
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real)
    code, seen, _ = launch(tmp_path, sandbox(tmp_path), link, monkeypatch)
    assert (code, seen.get("argv", [None] * 4)[3]) == (0, f"RESERVE={os.path.realpath(real)}")


def test_the_child_s_error_goes_to_its_file_and_its_exit_through(tmp_path, monkeypatch, capfd):  # LA3
    reserve = tmp_path / "reserve"
    reserve.mkdir()
    code, _, out = launch(tmp_path, sandbox(tmp_path, error="a line of the child's error\n", exit=2), reserve, monkeypatch)
    printed = capfd.readouterr()
    err = (out / "blind.stderr").read_text() if (out / "blind.stderr").exists() else None
    assert (code, printed.out.splitlines(), printed.err, err) == (
        2, ["launch: exit 2; blind: done"], "", "a line of the child's error\n")


def test_the_new_tmpdir_is_gone_after_the_run(tmp_path, monkeypatch):  # LA4
    reserve = tmp_path / "reserve"
    reserve.mkdir()
    code, seen, _ = launch(tmp_path, sandbox(tmp_path, exit=1), reserve, monkeypatch)
    tmpdir = seen.get("env", {}).get("TMPDIR")
    assert (code, tmpdir is not None and not os.path.exists(tmpdir)) == (1, True)
