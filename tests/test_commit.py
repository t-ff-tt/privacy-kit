"""The commit mode: what the next commit holds, read from the index (PLAN.md, 2.6; the expectation of P2).

Each case makes a repository in a temporary folder, with no hook, and runs the kit from its
root, unless it says otherwise; each checks the whole output, the summary line included.
"""
import os
import subprocess

import pytest

from canary import CANARY, plant, seeded
from privacy_kit.cli import main
from repos import listed

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
IDENTITY = {"GIT_AUTHOR_NAME": "Kit Test", "GIT_AUTHOR_EMAIL": "kit@example.com",
            "GIT_COMMITTER_NAME": "Kit Test", "GIT_COMMITTER_EMAIL": "kit@example.com"}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for name, value in IDENTITY.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    git(tmp_path, "-c", "init.defaultBranch=main", "init", "-q")
    listed(tmp_path)  # decision 67: the commit mode reads the identities list from the index
    monkeypatch.chdir(tmp_path)
    return tmp_path


def git(folder, *args, data=None):
    return subprocess.run(["git", "-C", str(folder), "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                          input=data, capture_output=True, check=True).stdout


def stage(folder, name, data):
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    git(folder, "add", "--", name)


def index_only(folder, name, data, mode="100644"):
    """An entry in the index alone, by its raw bytes, with no file in the working folder."""
    oid = git(folder, "hash-object", "-w", "--stdin", data=data).strip()
    subprocess.run([b"git", b"-C", os.fsencode(folder), b"update-index", b"--add", b"--cacheinfo",
                    mode.encode() + b"," + oid + b"," + name], check=True)


def commit(folder):
    git(folder, "commit", "-q", "--no-verify", "-m", "a commit")


def run(capsys, detectors=(CANARY,)):
    code = main(["commit"], detectors=list(detectors))
    out = capsys.readouterr()
    return code, out.out.splitlines()


def test_a_staged_value_blocks(repo, capsys):  # C1
    commit_base(repo)
    stage(repo, "a.txt", f"one\n{plant(seeded()).reveal()}\n")
    assert run(capsys) == (1, ["a.txt:2: canary", "kit: blocked: 1 finding"])


def commit_base(folder):
    stage(folder, "base.txt", "base\n")
    commit(folder)


def test_a_clean_index_passes(repo, capsys):  # C2
    commit_base(repo)
    stage(repo, "a.txt", "clean\n")
    assert run(capsys) == (0, ["kit: clean: 1 file"])


def test_the_index_not_the_working_folder(repo, capsys):  # C3
    commit_base(repo)
    stage(repo, "a.txt", f"one\n{plant(seeded()).reveal()}\n")
    (repo / "a.txt").write_text("clean\n")
    stage(repo, "b.txt", "clean\n")
    (repo / "b.txt").write_text(f"{plant(seeded(5)).reveal()}\n")
    assert run(capsys) == (1, ["a.txt:2: canary", "kit: blocked: 1 finding"])


def test_nothing_staged(repo, capsys):  # C4
    commit_base(repo)
    assert run(capsys) == (0, ["kit: clean: 0 files"])


def test_before_the_first_commit(repo, capsys):  # C5
    git(repo, "update-ref", "-d", "HEAD")  # back to no commit, the identities list still staged (decision 67)
    stage(repo, "a.txt", f"one\n{plant(seeded()).reveal()}\n")
    assert run(capsys) == (1, ["a.txt:2: canary", "kit: blocked: 1 finding"])


def test_a_deleted_file_is_not_read(repo, capsys):  # C6
    stage(repo, "a.txt", f"{plant(seeded()).reveal()}\n")
    commit(repo)
    git(repo, "rm", "-q", "--", "a.txt")
    assert run(capsys) == (0, ["kit: clean: 0 files"])


def test_a_renamed_file_is_read_under_its_new_name(repo, capsys):  # C7
    stage(repo, "old.txt", f"{plant(seeded()).reveal()}\n")
    commit(repo)
    git(repo, "mv", "old.txt", "new.txt")
    assert run(capsys) == (1, ["new.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_symbolic_links_target_is_read(repo, capsys):  # C8
    commit_base(repo)
    os.symlink(f"target-{plant(seeded()).reveal()}", repo / "link")
    git(repo, "add", "link")
    assert run(capsys) == (1, ["link:1: canary", "kit: blocked: 1 finding"])


def test_only_the_index_is_read(repo, capsys):  # C9
    commit_base(repo)
    (repo / "base.txt").write_text(f"{plant(seeded()).reveal()}\n")
    (repo / "untracked.txt").write_text(f"{plant(seeded(5)).reveal()}\n")
    assert run(capsys) == (0, ["kit: clean: 0 files"])


def test_a_newline_in_a_path_from_git(repo, capsys):  # C10
    commit_base(repo)
    index_only(repo, b"a\nb.txt", f"{plant(seeded()).reveal()}\n".encode())
    assert run(capsys) == (1, ["a\\x0ab.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_path_byte_that_is_not_utf8(repo, capsys):  # C11
    commit_base(repo)
    index_only(repo, b"caf\xe9.txt", f"{plant(seeded()).reveal()}\n".encode())
    assert run(capsys) == (1, ["caf\\xe9.txt:1: canary", "kit: blocked: 1 finding"])


def test_a_staged_file_over_the_limit_is_review(repo, capsys):  # C12
    commit_base(repo)
    stage(repo, "big.txt", plant(seeded()).reveal().encode() + b"\n" + b"a" * (1 << 20))
    assert run(capsys) == (3, [f"big.txt: review: over 1 MiB; {WAY}", "kit: review: 1 file"])


def test_a_staged_binary_file_is_review(repo, capsys):  # C13
    commit_base(repo)
    stage(repo, "bin.dat", plant(seeded()).reveal().encode() + b"\n\0\n")
    assert run(capsys) == (3, [f"bin.dat: review: binary; {WAY}", "kit: review: 1 file"])


def test_a_submodules_path_is_read_not_its_content(repo, capsys):  # C14
    commit_base(repo)
    head = git(repo, "rev-parse", "HEAD").strip()
    subprocess.run(["git", "-C", str(repo), "update-index", "--add", "--cacheinfo", f"160000,{head.decode()},sub"], check=True)
    assert run(capsys) == (0, ["kit: clean: 1 file"])


def test_from_a_subfolder(repo, capsys, monkeypatch):  # C15
    commit_base(repo)
    stage(repo, "a.txt", f"one\n{plant(seeded()).reveal()}\n")
    stage(repo, "sub/b.txt", "clean\n")
    monkeypatch.chdir(repo / "sub")
    assert run(capsys) == (1, ["a.txt:2: canary", "kit: blocked: 1 finding"])


def test_outside_a_repository_is_a_configuration_error(tmp_path, capsys, monkeypatch):  # C16
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.chdir(tmp_path)
    code = main(["commit"], detectors=[CANARY])
    out = capsys.readouterr()
    assert (code, out.out, "Git gives no working tree here" in out.err) == (4, "", True)


def test_review_blocks_the_commit(repo, capsys):  # C17
    commit_base(repo)
    stage(repo, "a.txt", "clean\n")
    stage(repo, "bin.dat", b"\0\0\0\n")
    assert run(capsys) == (3, [f"bin.dat: review: binary; {WAY}", "kit: review: 1 file"])


def test_a_submodule_hidden_by_the_configuration_is_read(repo, capsys):  # C18, the reviewer's R-03
    commit_base(repo)
    git(repo, "config", "diff.ignoreSubmodules", "all")
    head = git(repo, "rev-parse", "HEAD").strip()
    index_only_mode(repo, f"sub-{plant(seeded()).reveal()}".encode(), head, "160000")
    assert run(capsys) == (1, ["sub-[canary]: in the path: canary", "kit: blocked: 1 finding"])


def index_only_mode(folder, name, oid, mode):
    subprocess.run([b"git", b"-C", os.fsencode(folder), b"update-index", b"--add", b"--cacheinfo",
                    mode.encode() + b"," + oid + b"," + name], check=True)


def test_a_retyped_file_is_read(repo, capsys):  # C19, the reviewer's R-05
    stage(repo, "link", "clean\n")
    commit(repo)
    (repo / "link").unlink()
    os.symlink(f"target-{plant(seeded()).reveal()}", repo / "link")
    git(repo, "add", "link")
    assert run(capsys) == (1, ["link:1: canary", "kit: blocked: 1 finding"])

