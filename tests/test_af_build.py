"""The cases' build and its read-back (AF's expectation, B and D; decisions 82, (b), and 85, (2)): one function builds a case's
repository for the reader and the runner, by Git's plumbing with no filter, so that no exclude and no attribute applies; after
each build, what Git recorded is read back and compared with the case byte by byte, refused otherwise by the field; and the
reader splits an identity by its shape alone. The reader's raw errors (E) become its own.

Every case is a stand-in written here, its identities at reserved domains and its values built at run time; a home folder of
the test's own (tests/conftest.py) holds the ignore and the attributes files a case meets.
"""
import random
import subprocess
import unicodedata

import pytest

from caught import caught
from evaluation import planted, reader
from evaluation.masked import MaskedValue
from gits import VERSION

WHO = "Lume Rava <lume.rava@example.org>"
DEFAULT = "Kasu Tozi <kasu.tozi@example.org>"


def raw(**fields):
    base = {"id": "c", "rule": "cpf", "near_miss": False, "files": [{"path": "a.md", "data": b"one\n"}], "message": None,
            "author": None, "committer": None, "tag": None, "terms": None,
            "expected": {"without_word": {"outcome": "pass"}, "with_word": {"outcome": "pass"}}}
    return {**base, **fields}


def case(**fields):
    return reader.normalize(raw(**fields))


def named():
    """The exceptions this file's cases name, read when one comes (decision 88): any other rises."""
    return (reader.Invalid, reader.NotFaithful, reader.BuildError)


def git(folder, *args):
    """A Git command's output, empty when it fails, so that a commit that never came fails at the test's own assertion."""
    return subprocess.run(["git", "-C", str(folder), *args], capture_output=True).stdout


def blob(folder, path):
    done = subprocess.run(["git", "-C", str(folder), "cat-file", "blob", "HEAD:" + path], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def tree_paths(folder):
    return [p.decode("utf-8", "surrogateescape") for p in git(folder, "ls-tree", "-r", "-z", "--name-only", "HEAD").split(b"\0") if p]


def cpf_text(seed):
    value = planted.cpf(random.Random(seed))
    return f"{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}"


def home_git(name, text):
    import os
    from pathlib import Path
    target = Path(os.environ["HOME"], ".config", "git", name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)


# B. The build

def test_a_case_s_own_ignore_file_leaves_nothing_out_of_the_commit(tmp_path):  # AB1, the reader
    files = [{"path": ".gitignore", "data": b"kept.txt\n"}, {"path": "kept.txt", "data": b"one\n"}]
    got = caught(named, lambda: reader.commit(case(files=files), tmp_path / "repo"))
    assert (got, blob(tmp_path / "repo", "kept.txt")) == (None, b"one\n")


def test_a_case_s_own_ignore_file_leaves_nothing_out_of_the_index():  # AB1, the runner
    from evaluation.runner import run_places
    files = [{"path": MaskedValue("path", ".gitignore"), "data": MaskedValue("data", b"kept.txt\n")},
             {"path": MaskedValue("path", "kept.txt"), "data": MaskedValue("data", f"{cpf_text('AF:AB1')}\n".encode())}]
    got = run_places([{"files": files, "message": None, "author": None, "committer": None, "tag": None, "terms": None}])
    assert got == [{"outcome": "block", "findings": [{"types": ["cpf"], "place": "content", "file": 1, "line": 1}]}]


def test_the_home_s_ignore_file_leaves_nothing_out(tmp_path):  # AB2
    home_git("ignore", "*.txt\n")
    got = caught(named, lambda: reader.commit(case(files=[{"path": "a.txt", "data": b"one\n"}]), tmp_path / "repo"))
    assert (got, blob(tmp_path / "repo", "a.txt")) == (None, b"one\n")


def test_the_home_s_attributes_change_no_byte(tmp_path):  # AB3
    home_git("attributes", "*.txt text eol=lf\n")
    got = caught(named, lambda: reader.commit(case(files=[{"path": "a.txt", "data": b"one\r\ntwo\r\n"}]), tmp_path / "repo"))
    assert (got, blob(tmp_path / "repo", "a.txt")) == (None, b"one\r\ntwo\r\n")


def test_a_case_s_own_attributes_change_no_byte(tmp_path):  # AB4
    files = [{"path": ".gitattributes", "data": b"* text eol=lf\n"}, {"path": "b.txt", "data": b"one\r\ntwo\r\n"}]
    got = caught(named, lambda: reader.commit(case(files=files), tmp_path / "repo"))
    assert (got, blob(tmp_path / "repo", "b.txt")) == (None, b"one\r\ntwo\r\n")


def test_a_path_in_nfd_is_recorded_as_given_or_refused(tmp_path):  # AB5 (to be validated by the red)
    nfd = unicodedata.normalize("NFD", "café.md")
    got = caught(named, lambda: reader.commit(case(files=[{"path": nfd, "data": b"one\n"}]), tmp_path / "repo"))
    assert got == "NotFaithful: paths" or (got is None and tree_paths(tmp_path / "repo") == [".privacy-kit/identities", nfd])


def test_a_tag_name_in_nfd_is_recorded_as_given_or_refused(tmp_path):  # AB5b (to be validated by the red)
    nfd = unicodedata.normalize("NFD", "vé")
    tag = {"name": nfd, "tagger": WHO, "message": "A tag\n"}
    got = caught(named, lambda: reader.commit(case(tag=tag, author=WHO, committer=WHO), tmp_path / "repo"))
    names = git(tmp_path / "repo", "for-each-ref", "--format=%(refname)", "refs/tags").decode("utf-8", "surrogateescape").split()
    assert got == "NotFaithful: tag name" or (got is None and names == ["refs/tags/" + nfd])


def test_folders_that_differ_in_case_alone_are_recorded_as_given(tmp_path):  # AB6 (to be validated by the red)
    files = [{"path": "A/x.md", "data": b"one\n"}, {"path": "a/y.md", "data": b"two\n"}]
    reader.commit(case(files=files), tmp_path / "repo")
    assert tree_paths(tmp_path / "repo") == [".privacy-kit/identities", "A/x.md", "a/y.md"]


@pytest.mark.parametrize("field, fields", [
    ("author", {"author": 'Lume Rava" <lume.rava@example.org>', "committer": WHO}),
    ("committer", {"author": WHO, "committer": "Rava Lume <rava.lume@example.org'>"}),
    ("tagger", {"author": WHO, "committer": WHO, "tag": {"name": "v1", "tagger": "Lume Rava; <lume.rava@example.org>",
                                                          "message": "A tag\n"}}),
], ids=["author", "committer", "tagger"])
def test_an_identity_git_records_otherwise_is_refused(tmp_path, field, fields):  # AB7
    assert caught(named, lambda: reader.commit(case(**fields), tmp_path / "repo")) == f"NotFaithful: {field}"


def test_an_identity_ending_in_a_dot_is_recorded(tmp_path):  # AB8
    who = "Lume Rava Jr. <lume.rava@example.org>"
    got = caught(named, lambda: reader.commit(case(author=who, committer=who), tmp_path / "repo"))
    kept = VERSION >= (2, 42)  # an older Git takes the last period out, and the reader says so
    assert (got, git(tmp_path / "repo", "log", "-1", "--format=%an <%ae>") if kept else None) == ((None, (who + "\n").encode()) if kept else ("NotFaithful: author", None))


def test_an_identity_ending_in_a_no_break_space_is_recorded(tmp_path):  # AB8b
    who = "Lume Rava  <lume.rava@example.org>"
    got = caught(named, lambda: reader.commit(case(author=who, committer=who), tmp_path / "repo"))
    assert got is None and git(tmp_path / "repo", "log", "-1", "--format=%an <%ae>") == (who + "\n").encode()


def test_a_tag_name_git_refuses_is_a_build_error(tmp_path):  # AB9
    tag = {"name": "v1..2", "tagger": WHO, "message": "A tag\n"}
    assert caught(named, lambda: reader.commit(case(tag=tag, author=WHO, committer=WHO), tmp_path / "repo")) == "BuildError: tag"


def test_a_message_is_recorded_byte_for_byte(tmp_path):  # AB10
    message = "Subject  \n\n\nBody line \n\nno final line feed"
    got = caught(named, lambda: reader.commit(case(message=message), tmp_path / "repo"))
    recorded = subprocess.run(["git", "-C", str(tmp_path / "repo"), "cat-file", "commit", "HEAD"], capture_output=True).stdout
    assert (got, recorded.split(b"\n\n", 1)[-1]) == (None, message.encode())


RECORD = {"paths": ["a.md"], "files": {"a.md": b"one\n"}, "author": WHO, "committer": WHO, "message": b"A subject\n",
          "tag name": "v1", "tagger": WHO, "tag message": b"A tag\n"}


@pytest.mark.parametrize("field, change", [
    ("bytes of file 0", {"files": {"a.md": b"onf\n"}}),
    ("paths", {"paths": ["a.md", "b.md"], "files": {"a.md": b"one\n", "b.md": b""}}),
    ("message", {"message": b"A subjecu\n"}),
    ("tag message", {"tag message": b"A tah\n"}),
    ("tag name", {"tag name": "v2"}),
], ids=["bytes", "paths", "message", "tag-message", "tag-name"])
def test_the_read_back_names_the_field_that_differs(field, change):  # AB11
    compare = reader.compare  # a name the code before lacks: read here, outside the comparison, never hidden
    try:
        compare(RECORD, {**RECORD, **change})
        got = None
    except reader.NotFaithful as error:  # the one exception this case names (decision 88)
        got = f"{type(error).__name__}: {error}"
    assert got == f"NotFaithful: {field}"


# D. An identity's shape in the reader (decision 85, (2)); E. the reader's raw errors

def test_the_reader_takes_an_identity_by_its_shape():  # AI9: validated, and split by its last " <" and its final ">"
    author = "Lume <x> Rava <lume.rava@example.org>"
    assert (caught(named, lambda: reader.validate("c", raw(author=author))), reader.split(author)) == (
        None, ("Lume <x> Rava", "lume.rava@example.org"))


def test_the_reader_refuses_a_text_with_no_address():  # AI9b
    assert caught(named, lambda: reader.validate("c", raw(author="Lume Rava lume.rava@example.org"))) == "Invalid: c: author"


def test_a_rule_that_is_a_list_is_invalid():  # AE1
    assert caught(named, lambda: reader.validate("c", raw(rule=["cpf"]))) == "Invalid: c: rule"


def test_a_place_that_is_a_list_is_invalid():  # AE2
    expected = {"without_word": {"outcome": "block", "findings": [{"types": ["cpf"], "place": ["content"], "path": "a.md",
                                                                   "line": 1}]},
                "with_word": {"outcome": "pass"}}
    assert caught(named, lambda: reader.validate("c", raw(expected=expected))) == "Invalid: c: expected.without_word.findings[0]"
