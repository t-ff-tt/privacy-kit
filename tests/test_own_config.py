"""The repository's own `.privacy-kit` never reaches a test or a tool (the expectation of P6, its note "The class closed";
the family's second time, AGENTS.md, 1.4): one source for the kit's own files, which leaves it out (OC2), and a guard in the
conftest that refuses any opening or listing of it by the test run's process, so that every test is the guard (OC1)."""
import os
import subprocess
from pathlib import Path

from privacy_kit import cli
from repos import IDENTITY
from tools import mutants

ROOT = Path(__file__).resolve().parent.parent
OWN = ROOT / ".privacy-kit"


def reached(action):
    """The class's name of the error the action raised, or None."""
    try:
        action()
    except Exception as error:
        return type(error).__name__
    return None


def test_the_guard_refuses_the_repositorys_own_configuration():  # OC1
    assert OWN.is_dir() or not (ROOT / ".git").exists()  # the repository holds it from P6's swap, (5)
    assert (reached(lambda: (OWN / "config.toml").read_bytes()), reached(lambda: os.listdir(OWN)),  # and the kit's own reader, so that
            reached(lambda: cli.list_on_disk(str(OWN / "config.toml")))) == ("OwnConfigReached",) * 3  # None-check sees it (CI)


def test_the_kits_own_files_leave_the_configuration_out(tmp_path):  # OC2, on a repository and a loose folder of its own
    repo, loose, copy = tmp_path / "repo", tmp_path / "loose", tmp_path / "copy"
    for folder in (repo, loose):  # a repository read by git ls-files, and a copy's own files, with no .git
        (folder / ".privacy-kit").mkdir(parents=True)
        (folder / ".privacy-kit" / "identities").write_text(f"{IDENTITY}\n")
        (folder / "a.txt").write_text("one\n")
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, capture_output=True)
    copy.mkdir()
    mutants.copy_repository(repo, copy)
    names = mutants.own_files(repo) + mutants.own_files(loose)
    assert (sorted(names), (copy / ".privacy-kit").exists(), (copy / "a.txt").exists()) == (["a.txt", "a.txt"], False, True)


def test_the_guard_judges_a_relative_path_by_the_current_folder(monkeypatch):  # OC3: the owner's question on the guard's form
    monkeypatch.chdir(ROOT)
    assert (reached(lambda: Path(".privacy-kit/identities").read_bytes()), reached(lambda: os.listdir(".privacy-kit")),
            reached(lambda: cli.list_on_disk(".privacy-kit/config.toml"))) == ("OwnConfigReached",) * 3  # the kit's own reader, too
