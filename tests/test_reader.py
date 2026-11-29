"""The reserve's reader (P1b; PLAN.md, 4.1): its load, its check, its form, its comparison and its commit.

Every generator here is a stand-in that the test writes into a temporary folder, with a package of
its own; none holds a planted value, and none is the blind reserve, which nothing reads until P9.
"""
import copy
import os
import subprocess
import sys

import pytest

from caught import caught
from evaluation import planted, reader
from evaluation.masked import MaskedValue

WHO, OTHER = "Lume Rava <lume.rava@example.org>", "Rava Lume <rava.lume@example.org>"
SHAPES = '''
WHO = "Lume Rava <lume.rava@example.org>"
LISTED = {"path": ".privacy-kit/identities", "data": (WHO + "\\n").encode()}


def case(case_id, rule, files, expected, **fields):
    return {"id": case_id, "rule": rule, "near_miss": False, "files": files, "message": None, "author": None,
            "committer": None, "tag": None, "terms": None, "expected": expected, **fields}


def both(outcome):
    return {"without_word": outcome, "with_word": outcome}


def block(place, path, line, *types):
    return {"outcome": "block", "findings": [{"types": list(types), "place": place, "path": path, "line": line}]}


CASES = {
    "s-content": lambda: case("s-content", "cpf", [{"path": "notes/a.md", "data": b"one\\ntwo\\n"}],
                              {"without_word": block("content", "notes/a.md", 2, "cpf"), "with_word": {"outcome": "pass"}}),
    "s-path": lambda: case("s-path", "email", [{"path": "dir/name.txt", "data": b"x\\n"}],
                           both(block("path", "dir/name.txt", None, "email"))),
    "s-tag": lambda: case("s-tag", "cpf", [{"path": "a.md", "data": b"a\\n"}, LISTED], both(block("tag_message", None, 2, "cpf")),
                          author=WHO, committer=WHO, tag={"name": "v1.0.1", "tagger": WHO, "message": "one\\ntwo\\n"}),
    "s-terms": lambda: case("s-terms", "private_term", [LISTED], both(block("message", None, 3, "private_term")),
                            author=WHO, committer=WHO, message="Lume\\n\\nrava\\n", terms="vabo\\n"),
    "s-review": lambda: case("s-review", "review", [{"path": "a.md", "data": b"a\\n"}, {"path": "b/big.bin", "data": b"\\0"}],
                             both({"outcome": "review", "paths": ["b/big.bin"]})),
}
'''
RESERVE = "from lib.shapes import CASES\nSEED = 77\n\n\ndef cases():\n    return list(CASES)\n\n\ndef build(case_id):\n{body}"
BUILD = "    return CASES[case_id]()\n"


def stand_in(folder, body=BUILD, reserve=True, **extra):
    (folder / "lib").mkdir(parents=True)
    (folder / "lib" / "__init__.py").write_text("")
    (folder / "lib" / "shapes.py").write_text(SHAPES)
    if reserve:
        (folder / "reserve.py").write_text(RESERVE.format(body=body))
    for name, text in extra.items():
        (folder / name).write_text(text)
    return folder


def named():
    """The exceptions this file's cases name, read when one comes (decision 88): any other rises."""
    return (reader.Invalid, reader.ReaderError, reader.NotFaithful, reader.BuildError)


def block(place, file, line, *types):
    return {"outcome": "block", "findings": [{"types": list(types), "place": place, "file": file, "line": line}]}


def test_load_reads_the_stand_in(tmp_path):
    seed, cases = reader.load(stand_in(tmp_path / "gen"))
    assert seed == 77
    assert [case["id"] for case in cases] == ["s-content", "s-path", "s-tag", "s-terms", "s-review"]
    content, path, tag, terms, review = cases
    assert [type(entry[key]) for entry in content["files"] for key in ("path", "data")] == [MaskedValue, MaskedValue]
    assert [entry[key].kind for entry in content["files"] for key in ("path", "data")] == ["path", "data"]
    assert [content[key] for key in ("message", "author", "committer", "tag", "terms")] == [None] * 5
    assert [tag["tag"][key].kind for key in ("name", "tagger", "message")] == ["tag_name", "tag_tagger", "tag_message"]
    assert [terms[key].kind for key in ("message", "author", "committer", "terms")] == ["message", "author", "committer", "terms"]
    assert content["files"][0]["data"].reveal() == b"one\ntwo\n"
    assert content["expected"] == {"without_word": block("content", 0, 2, "cpf"), "with_word": {"outcome": "pass"}}
    assert path["expected"]["with_word"] == block("path", 0, None, "email")
    assert tag["expected"]["without_word"] == block("tag_message", None, 2, "cpf")
    assert terms["expected"]["with_word"] == block("message", None, 3, "private_term")
    assert review["expected"]["without_word"] == {"outcome": "review", "files": [1]}


def test_load_prints_nothing_and_writes_nothing_beside_it(tmp_path, capfd):
    body = ('    import sys\n    print("printed by the stand-in")\n    print("to its errors", file=sys.stderr)\n'
            '    open("written.txt", "w").write("x")\n' + BUILD)
    folder = stand_in(tmp_path / "gen", body)
    before, root = sorted(folder.rglob("*")), sorted(os.listdir())
    assert len(reader.load(folder)[1]) == 5
    assert capfd.readouterr() == ("", "")
    assert (sorted(folder.rglob("*")), sorted(os.listdir())) == (before, root)


def test_load_imports_the_standard_library_before_the_generator(tmp_path):
    folder = stand_in(tmp_path / "gen", **{"json.py": "raise RuntimeError('not the standard json')\n"})
    assert caught(named, lambda: (lambda seed, cases: (seed, len(cases)))(*reader.load(folder))) == (77, 5)


@pytest.mark.parametrize("body, reserve, expected", [  # [raises] left in AF: a case's build that raises is not measured (AP17)
    pytest.param(BUILD, False, "ReaderError: the generator failed: ModuleNotFoundError", id="missing"),
])
def test_load_says_how_the_generator_failed(tmp_path, body, reserve, expected):
    folder = stand_in(tmp_path / "gen", body, reserve)
    assert caught(named, lambda: reader.load(folder)) == expected


def test_load_runs_through_a_wrapper(tmp_path):
    mark, wrapper = tmp_path / "mark", tmp_path / "wrapper.py"
    wrapper.write_text(f"import pathlib, subprocess, sys\npathlib.Path({str(mark)!r}).write_text('ran')\n"
                       "sys.exit(subprocess.run(sys.argv[1:]).returncode)\n")
    seed, cases = reader.load(stand_in(tmp_path / "gen"), wrapper=[sys.executable, str(wrapper)])
    assert (mark.exists(), seed, len(cases)) == (True, 77, 5)


def test_load_past_its_time(tmp_path, monkeypatch):
    monkeypatch.setattr(reader, "LIMIT", 1)
    folder = stand_in(tmp_path / "gen", "    import time\n    time.sleep(3)\n" + BUILD)
    assert caught(named, lambda: reader.load(folder)) == "ReaderError: the generator ran past its limit of 1 s"


def raw_case(**fields):
    raw = {"id": "c", "rule": "cpf", "near_miss": False, "files": [{"path": "a.md", "data": b"one\n"}], "message": None,
           "author": None, "committer": None, "tag": None, "terms": None,
           "expected": {"without_word": {"outcome": "block", "findings": [
               {"types": ["cpf"], "place": "content", "path": "a.md", "line": 1}]}, "with_word": {"outcome": "pass"}}}
    return {**raw, **fields}


def change(**fields):
    def apply(raw):
        for where, value in fields.items():
            target, *keys = where.split("__")
            holder = raw
            for key in [target, *keys][:-1]:
                holder = holder[int(key) if key.isdigit() else key]
            last = [target, *keys][-1]
            if value is DELETE:
                del holder[last]
            else:
                holder[int(last) if last.isdigit() else last] = value
        return raw
    return apply


DELETE = object()
FINDING = "expected__without_word__findings__0"


@pytest.mark.parametrize("edit, where", [
    pytest.param(change(values=[]), "its keys are not the interface's", id="extra-key"),
    pytest.param(change(terms=DELETE), "its keys are not the interface's", id="missing-key"),
    pytest.param(change(id="d"), "its id is not its own", id="other-id"),
    pytest.param(change(rule="ssn"), "rule", id="unknown-rule"),
    pytest.param(change(near_miss=1), "near_miss", id="near-miss-not-bool"),
    pytest.param(change(files__0__data="one\n"), "files[0]", id="data-as-text"),
    pytest.param(change(files__0__path=".git/config", **{FINDING + "__path": ".git/config"}), "files[0].path", id="path-into-git"),
    pytest.param(change(files=[{"path": "a.md", "data": b"a"}, {"path": "A.md", "data": b"b"}]), "files: a path repeats",
                 id="path-repeats-by-case"),
    pytest.param(change(author="Lume Rava lume.rava@example.org"), "author", id="author-shape"),
    pytest.param(change(tag={"name": "v1", "message": "m\n"}), "tag", id="tag-keys"),
    pytest.param(change(terms="# a comment\n\n"), "terms", id="terms-comments-only"),
    pytest.param(change(expected__with_word=DELETE), "expected", id="one-branch"),
    pytest.param(change(expected__with_word={"outcome": "review", "paths": ["b.md"]}), "expected.with_word",
                 id="review-unknown-path"),
    pytest.param(change(expected__without_word__findings=[]), "expected.without_word", id="empty-findings"),
    pytest.param(change(**{FINDING + "__types": ["phone", "cpf"]}), "expected.without_word.findings[0]", id="types-unsorted"),
    pytest.param(change(**{FINDING + "__types": ["ssn"]}), "expected.without_word.findings[0]", id="unknown-type"),
    pytest.param(change(**{FINDING + "__place": "path"}), "expected.without_word.findings[0]", id="line-on-a-path"),
    pytest.param(change(**{FINDING + "__line": 0}), "expected.without_word.findings[0]", id="line-zero"),
    pytest.param(change(**{FINDING + "__line": True}), "expected.without_word.findings[0]", id="line-bool"),
    pytest.param(change(**{FINDING + "__path": "b.md"}), "expected.without_word.findings[0]", id="path-of-no-file"),
])
def test_validate_refuses(edit, where):
    raw = edit(copy.deepcopy(raw_case()))
    assert caught(named, lambda: reader.validate("c", raw)) == f"Invalid: c: {where}"


@pytest.mark.parametrize("place, path, line", [
    ("content", "a.md", 1), ("path", "a.md", None), ("message", None, 1), ("trailer", None, 2), ("tag_message", None, 1),
    ("author", None, None), ("committer", None, None), ("tagger", None, None)])
def test_validate_accepts_each_place(place, path, line):
    raw = change(**{FINDING + "__place": place, FINDING + "__path": path, FINDING + "__line": line})(raw_case())
    checked = caught(named, lambda: (reader.validate("c", raw), reader.normalize(raw)["expected"]["without_word"])[1])
    assert checked == block(place, None if path is None else 0, line, "cpf")


def test_normalize_masks_every_value():
    raw = raw_case(files=[{"path": "MARK-p.md", "data": b"MARK-data"}], message="MARK-m", author="Mark A <mark.a@example.org>",
                   committer="Mark B <mark.b@example.org>", terms="MARK-t\n",
                   tag={"name": "MARK-v1", "tagger": "Mark C <mark.c@example.org>", "message": "MARK-tm\n"})
    raw["expected"]["without_word"]["findings"][0]["path"] = "MARK-p.md"
    case = reader.normalize(raw)
    assert "MARK" not in repr(case) and "mark." not in repr(case)
    kinds = [case["files"][0]["path"].kind, case["files"][0]["data"].kind] + [case[key].kind for key in (
        "message", "author", "committer", "terms")] + [case["tag"][key].kind for key in ("name", "tagger", "message")]
    assert kinds == ["path", "data", "message", "author", "committer", "terms", "tag_name", "tag_tagger", "tag_message"]


def test_outcome_follows_the_branch():
    case = reader.normalize(raw_case())
    assert reader.outcome(case, "with_word") == {"outcome": "pass"}
    assert reader.outcome(case, "without_word") == block("content", 0, 1, "cpf")
    assert caught((ValueError,), lambda: reader.outcome(case, "neither")) == "ValueError: no branch 'neither'"


TWO = {"outcome": "block", "findings": [{"types": ["cpf"], "place": "content", "file": 0, "line": 3},
                                        {"types": ["phone"], "place": "content", "file": 0, "line": 3}]}


@pytest.mark.parametrize("expected, actual, same", [
    pytest.param(block("content", 0, 3, "cpf", "phone"), TWO, True, id="grouping"),
    pytest.param(block("content", 0, 3, "cpf", "phone"), block("content", 0, 4, "cpf", "phone"), False, id="other-line"),
    pytest.param(block("content", 0, 3, "cpf", "phone"), block("content", 0, 3, "cpf"), False, id="a-type-missing"),
    pytest.param({"outcome": "pass"}, {"outcome": "review", "files": []}, False, id="other-outcome"),  # C4, rewritten in AF2: the outcome alone differs
    pytest.param({"outcome": "review", "files": [0]}, {"outcome": "review", "files": [1]}, False, id="review-files"),
    pytest.param(block("content", 0, 3, "cpf"), {"outcome": "block", "findings": block("content", 0, 3, "cpf")["findings"] + [
        {"types": ["email"], "place": "content", "file": 0, "line": 5}]}, False, id="one-more-finding"),
])
def test_same(expected, actual, same):
    assert reader.same(expected, actual) is same


def git(folder, *args):
    """A Git command's output, empty when it fails: so that a commit that never came fails at the test's own assertion (AF)."""
    return subprocess.run(["git", "-C", str(folder), *args], capture_output=True).stdout


def blob(folder, path):
    """The file's bytes in the commit, or None when it is not there."""
    done = subprocess.run(["git", "-C", str(folder), "cat-file", "blob", "HEAD:" + path], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def message_of(folder, kind="commit", name="HEAD"):
    return git(folder, "cat-file", kind, name).split(b"\n\n", 1)[-1]


def made(tmp_path, **fields):
    case = reader.normalize(raw_case(**fields))
    terms = caught(named, lambda: reader.commit(case, tmp_path / "repo"))  # a refusal kept as a value, so that it fails at the assertion
    return tmp_path / "repo", terms


def test_commit_keeps_the_message_verbatim(tmp_path):
    message = "Subject  \n\n\nBody line \n\n"
    folder, _ = made(tmp_path, message=message)
    assert message_of(folder) == message.encode()


def test_commit_keeps_the_tag_and_its_tagger(tmp_path):
    tag = {"name": "v1.0.1", "tagger": OTHER, "message": "Tag line \n\n\nmore\n\n"}
    folder, _ = made(tmp_path, author=WHO, committer=WHO, tag=tag)
    assert message_of(folder, "tag", "v1.0.1") == tag["message"].encode()
    assert git(folder, "for-each-ref", "refs/tags/v1.0.1", "--format=%(taggername) %(taggeremail)") == (OTHER + "\n").encode()


def test_commit_sets_the_author_and_the_committer(tmp_path):
    folder, _ = made(tmp_path, author=WHO, committer=OTHER)
    assert git(folder, "log", "-1", "--format=%an <%ae>%n%cn <%ce>") == f"{WHO}\n{OTHER}\n".encode()


def test_commit_defaults(tmp_path):
    folder, terms = made(tmp_path)
    default = "Kasu Tozi <kasu.tozi@example.org>"
    assert git(folder, "log", "-1", "--format=%an <%ae>%n%cn <%ce>") == f"{default}\n{default}\n".encode()
    assert message_of(folder) == b"Kasu tozi pake sute\n"
    assert blob(folder, ".privacy-kit/identities") == (default + "\n").encode()
    assert terms is None


def test_commit_never_adds_to_the_case_identities(tmp_path):
    listed = {"path": ".privacy-kit/identities", "data": (WHO + "\n").encode()}
    folder, _ = made(tmp_path, files=[{"path": "a.md", "data": b"one\n"}, listed], author=WHO, committer=WHO)
    assert blob(folder, ".privacy-kit/identities") == (WHO + "\n").encode()


def test_commit_keeps_the_bytes(tmp_path):
    folder, _ = made(tmp_path, files=[{"path": "a.md", "data": b"one\n"}, {"path": "deep/er/c.txt", "data": b"one\r\ntwo"}])
    assert blob(folder, "deep/er/c.txt") == b"one\r\ntwo"


@pytest.mark.parametrize("path", ["absolute", "a/../../x.md", ".git/hooks/post-commit", ".GIT/hooks/post-commit", "a//b.md"],
                         ids=["absolute", "up", "into-git", "into-git-capitals", "empty-part"])
def test_commit_refuses_an_unsafe_path(tmp_path, path):
    path = str(tmp_path / "x.md") if path == "absolute" else path
    case = reader.normalize(raw_case())
    case["files"] = [{"path": MaskedValue("path", path), "data": MaskedValue("data", b"one\n")}]
    assert caught(named, lambda: reader.commit(case, tmp_path / "repo")) == "Invalid: c: files[0].path"
    assert not (tmp_path / "x.md").exists() and not (tmp_path / "repo").exists()


def test_commit_writes_the_terms_outside_the_repository(tmp_path):
    folder, terms = made(tmp_path, terms="vabo\n", message="Lume\n", author=WHO, committer=WHO)
    assert (terms.parent, terms.is_relative_to(folder), terms.read_bytes()) == (tmp_path, False, b"vabo\n")


@pytest.mark.parametrize("setting", ["global-config", "git-dir"])
def test_commit_ignores_the_caller_git(tmp_path, monkeypatch, setting):
    mark, other = tmp_path / "mark", tmp_path / "other"
    hooks, home = tmp_path / "hooks", tmp_path / "home"
    hooks.mkdir()
    home.mkdir()
    (hooks / "pre-commit").write_text(f"#!/bin/sh\ntouch '{mark}'\n")
    (hooks / "pre-commit").chmod(0o755)
    gpg = tmp_path / "gpg"  # commit-tree signs when the configuration says so: a program of its own that marks (AF, K9)
    gpg.write_text(f"#!/bin/sh\ntouch '{mark}'\nexit 1\n")
    gpg.chmod(0o755)
    (home / ".gitconfig").write_text(f"[core]\n\thooksPath = {hooks}\n[commit]\n\tgpgsign = true\n[tag]\n\tgpgSign = true\n"
                                     f"[gpg]\n\tprogram = {gpg}\n")  # git tag signs by tag.gpgSign; commit-tree reads none
    subprocess.run(["git", "init", "-q", str(other)], check=True)
    if setting == "global-config":
        monkeypatch.setenv("HOME", str(home))
    else:
        monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    folder, _ = made(tmp_path, author=WHO, committer=WHO, tag={"name": "v1", "tagger": WHO, "message": "A tag\n"})
    monkeypatch.delenv("GIT_DIR", raising=False)
    has_commit = subprocess.run(["git", "-C", str(other), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True).returncode == 0
    assert (mark.exists(), has_commit) == (False, False)
    assert message_of(folder) == b"Kasu tozi pake sute\n"


def test_commit_runs_planted_cases(tmp_path):
    for place in ("content", "path", "message", "tag_message"):
        case_id = next(key for key in planted.cases() if planted.INDEX[key][1] == place)
        case, folder = planted.build(case_id), tmp_path / place
        reader.commit(case, folder)
        for entry in case["files"]:
            assert blob(folder, entry["path"].reveal()) == entry["data"].reveal()
        assert message_of(folder) == (case["message"].reveal().encode() if case["message"] else b"Kasu tozi pake sute\n")
        if case["tag"]:
            assert message_of(folder, "tag", case["tag"]["name"].reveal()) == case["tag"]["message"].reveal().encode()
