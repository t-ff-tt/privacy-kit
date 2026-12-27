"""P10's G: the clean clone runs the README's one marked block to the letter, in a throwaway folder with its own HOME, the
URL's placeholder replaced by the source given; then commits a value built at run time that must be refused by the token
rule, and reads the block's last command, `kit status`, which must exit 0 (P10's expectation, G; AGENTS.md, 10). The cases
build a source repository of their own and a fake `kit` first on the PATH, whose hook refuses or lets pass, so that nothing
is installed and nothing reaches the network. The tool is reached at the call, by `caught` (decision 86)."""
import importlib
import os
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
MISSING = (ModuleNotFoundError, AttributeError, ImportError)
FENCE = "`" * 3
MARK = "<!-- the clean clone runs this block -->"
PLACE = "<repository-url>"  # no apostrophe: a quote left open would keep the block from pasting (decision 137, its note)


def tool():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module("tools.clean_clone")


def block_text(*commands):
    return f"{MARK}\n{FENCE}sh\n" + "\n".join(commands) + f"\n{FENCE}\n"


STEPS = (f"git clone {PLACE} privacy-kit", "git init -q demo", "cd demo", "git config user.name 'Ana Example'",
         "git config user.email ana@example.com", "kit install", "kit status")


def fake_kit(folder, hook_exit=1, status_exit=0):
    """A fake `kit` whose install writes a pre-commit that prints the kit's lines for a token and exits as told."""
    folder.mkdir()
    hook = f"#!/bin/bash\\necho 'planted.txt:1: token'\\necho 'kit: blocked: 1 finding'\\nexit {hook_exit}\\n"
    (folder / "kit").write_text(
        "#!/bin/bash\n"
        f'case "$1" in\n  install) printf "{hook}" > .git/hooks/pre-commit; chmod +x .git/hooks/pre-commit ;;\n'
        f"  status) exit {status_exit} ;;\nesac\n")
    (folder / "kit").chmod(0o755)


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A source repository with one commit, a README file, a work folder, and the fake kit's folder first on the PATH."""
    source = tmp_path / "source"
    subprocess.run(["git", "init", "-q", str(source)], check=True)
    subprocess.run(["git", "-C", str(source), "-c", "user.name=Ana Example", "-c", "user.email=ana@example.com", "commit",
                    "-q", "--allow-empty", "-m", "one"], check=True)
    monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}")
    return tmp_path, source


def run(world, readme, capsys):
    root, source = world
    path = root / "README.md"
    path.write_text("# Try it\n\n" + readme)
    code = caught(MISSING, lambda: tool().main(["--readme", str(path), "--source", str(source), "--workdir", str(root / "work")]))
    captured = capsys.readouterr()
    return code, captured.out.splitlines(), captured.out + captured.err


def test_the_block_runs_and_the_planted_value_is_refused(world, capsys):  # CC1
    fake_kit(world[0] / "bin")
    code, lines, _ = run(world, block_text(*STEPS), capsys)
    assert (code, lines) == (0, ["clean_clone: commands: 7"] + [f"clean_clone: command {n}: exit 0" for n in range(1, 8)]
                             + ["clean_clone: refused: yes, by token", "clean_clone: status: 0"])


def test_a_failing_command_stops_the_block(world, capsys):  # CC2
    fake_kit(world[0] / "bin")
    code, lines, _ = run(world, block_text(STEPS[0], "false", *STEPS[1:]), capsys)
    assert (code, lines) == (1, ["clean_clone: commands: 8", "clean_clone: command 1: exit 0", "clean_clone: command 2: exit 1"])


def test_a_planted_value_that_passes_fails_the_run(world, capsys):  # CC3
    fake_kit(world[0] / "bin", hook_exit=0)
    code, lines, _ = run(world, block_text(*STEPS), capsys)
    assert (code, lines[-2:]) == (1, ["clean_clone: refused: no", "clean_clone: status: 0"])


def test_a_status_that_fails_fails_the_run(world, capsys):  # CC4
    fake_kit(world[0] / "bin", status_exit=1)
    code, lines, _ = run(world, block_text(*STEPS), capsys)
    assert (code, lines[-2:]) == (1, ["clean_clone: command 7: exit 1", "clean_clone: status: 1"])


@pytest.mark.parametrize("readme, said", [
    ("No block here.\n", "clean_clone: the README holds no block marked for the clean clone"),
    (block_text(*STEPS) + "\n" + block_text(*STEPS), "clean_clone: the README holds 2 blocks marked for the clean clone")])
def test_a_readme_with_no_marked_block_or_two(world, capsys, readme, said):  # CC5
    code, lines, _ = run(world, readme, capsys)
    assert (code, lines) == (1, [said])


def test_the_placeholder_is_replaced_by_the_source(tmp_path):  # CC6
    commands = caught(MISSING, lambda: tool().block(block_text(f"git clone --branch v9.9.9 {PLACE} privacy-kit", "kit status")))
    script = caught(MISSING, lambda: tool().script(commands, "/a/source"))
    checkout = caught(MISSING, lambda: tool().script(commands, "/a/checkout", from_checkout=True))
    assert ("git clone --branch v9.9.9 /a/source privacy-kit" in script, PLACE in script,
            "git clone /a/checkout privacy-kit" in checkout, "v9.9.9" in checkout) == (True, False, True, False)


def test_this_repository_s_block_pastes_into_a_shell():  # CC9 (P10b)
    commands = caught(MISSING, lambda: tool().block((ROOT / "README.md").read_text(encoding="utf-8")))
    split = [caught((ValueError,), lambda command=command: shlex.split(command)) for command in commands]
    assert ([s for s in split if isinstance(s, str)], [n for n, c in enumerate(commands) if PLACE in c]) == ([], [0])


def test_the_planted_value_is_never_printed(world, capsys):  # CC7
    fake_kit(world[0] / "bin")
    code, _, everything = run(world, block_text(*STEPS), capsys)
    planted = (world[0] / "work" / "demo" / "planted.txt").read_text() if (world[0] / "work" / "demo" / "planted.txt").exists() else ""
    assert (code, len(planted) > 20, planted in everything if planted else None) == (0, True, False)


def test_a_relative_work_folder_is_read_whole(world, capsys, monkeypatch):  # NE4 (the expectation of P11, D)
    root, source = world
    fake_kit(root / "bin")
    (root / "README.md").write_text("# Try it\n\n" + block_text(*STEPS))
    monkeypatch.chdir(root)
    code = caught(MISSING, lambda: tool().main(["--readme", "README.md", "--source", str(source), "--workdir", "work"]))
    assert (code, capsys.readouterr().out.splitlines()[-2:]) == (0, ["clean_clone: refused: yes, by token", "clean_clone: status: 0"])


def test_the_block_runs_under_a_pip_set_to_install_for_the_user(world, capsys):  # P14's D: such a pip stops at a virtual environment, unless the README tells it --no-user
    fake_kit(world[0] / "bin")
    code, _, _ = run(world, block_text(*STEPS[:-1], 'grep -qx "user = true" "$HOME/.config/pip/pip.conf"', STEPS[-1]), capsys)
    assert (code, "/bin/pip install --no-user ./privacy-kit" in (ROOT / "README.md").read_text(encoding="utf-8")) == (0, True)
