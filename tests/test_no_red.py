"""The tool that proves each test with no red by a mutant (decision 78; the expectation of P7, its note "The tests with no
red"): the tests new or changed since a base, by their functions and the module's constants they read; the ones that did not
fail in the step's red record; and, for each, a mutant of the list that names it. Each case builds its repository and its
records at run time, in the test's own folder.
"""
import json
import subprocess


def tool():
    """The tool, imported in each case, so that the red run gives each case its own reason (P6's report)."""
    from tools import no_red
    return no_red


def repository(folder, before, after):
    """A repository whose base commit holds `before` as tests/test_a.py, its working tree `after`; the base's id."""
    (folder / "tests").mkdir(parents=True)
    (folder / "tests" / "test_a.py").write_text(before)
    for args in (("init", "-q"), ("add", "tests/test_a.py"), ("-c", "user.name=K", "-c", "user.email=k@example.com",
                                                                 "commit", "-q", "-m", "base")):
        subprocess.run(["git", "-C", str(folder), *args], check=True, capture_output=True)
    (folder / "tests" / "test_a.py").write_text(after)
    return subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


BEFORE = 'LIMIT = 1\n\n\ndef test_kept():\n    assert 1\n\n\ndef test_changed():\n    assert 1\n\n\ndef test_reads():\n    assert LIMIT\n'
AFTER = ('LIMIT = 2\n\n\ndef test_kept():\n    assert 1\n\n\ndef test_changed():\n    assert 2\n\n\ndef test_reads():\n    assert LIMIT\n\n\n'
         'def test_new():\n    assert 3\n')


def test_new_and_changed_tests_by_body_and_by_constant(tmp_path):  # NR1
    base = repository(tmp_path, BEFORE, AFTER)
    assert sorted(tool().touched(tmp_path, base)) == [("tests/test_a.py", "test_changed"), ("tests/test_a.py", "test_new"),
                                                      ("tests/test_a.py", "test_reads")]


def test_the_red_record_s_failures_by_function():  # NR2, under decision 86's rule since AF2: an exit proves no red
    record = ("FAILED tests/test_a.py::test_changed - AssertionError\nERROR tests/test_a.py::test_new[one] - SystemExit\n"
              "FAILED tests/test_a.py::test_each[two] - AssertionError\na line of something else\n")
    assert sorted(tool().red(record)) == [("tests/test_a.py", "test_changed"), ("tests/test_a.py", "test_each")]


def test_a_test_with_no_red_and_no_mutant_fails_the_tool(tmp_path, capsys):  # NR3
    base = repository(tmp_path, BEFORE, AFTER)
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_changed - AssertionError\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text(json.dumps([
        {"id": "new-off", "kills": "tests/test_a.py::test_new", "file": "x.py", "old": "a", "new": "b"}]))
    code = tool().main([base, str(tmp_path / "red.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "no_red: 3 tests new or changed since the base; with no red: 2; with no mutant: 1",
        "no_red: no mutant names tests/test_a.py::test_reads"])


def test_a_red_record_with_no_failure_fails_the_tool(tmp_path, capsys):  # NR4: a red run that went red for nothing proves nothing
    base = repository(tmp_path, BEFORE, AFTER)
    (tmp_path / "red.txt").write_text("1 passed\n")
    code = tool().main([base, str(tmp_path / "red.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, ["no_red: a red record lists no failure: red.txt"])  # decision 79


def test_a_head_commit_and_several_red_records(tmp_path, capsys):  # NR5 (decision 78, (b), the owner's correction): an earlier
    #   step is checked against its own end, not the working tree, with each of its red records
    base = repository(tmp_path, BEFORE, AFTER)
    for args in (("add", "tests/test_a.py"), ("-c", "user.name=K", "-c", "user.email=k@example.com", "commit", "-q", "-m", "end")):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)
    end = subprocess.run(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (tmp_path / "tests" / "test_a.py").write_text(BEFORE)  # the working tree as it was at the base
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_changed - AssertionError\n")
    (tmp_path / "red-fixes.txt").write_text("FAILED tests/test_a.py::test_new - AssertionError\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text("[]")
    code = tool().main([base, str(tmp_path / "red.txt"), str(tmp_path / "red-fixes.txt"), "--head", end, "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "no_red: 3 tests new or changed since the base; with no red: 1; with no mutant: 1",
        "no_red: no mutant names tests/test_a.py::test_reads"])


def test_each_red_record_must_list_a_failure(tmp_path, capsys):  # NR6 (decision 79; the reviewer's R-10)
    base = repository(tmp_path, BEFORE, AFTER)
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_changed - AssertionError\n")
    (tmp_path / "red-empty.txt").write_text("1 passed\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text("[]")  # so that a mutant past the empty record dies at the assertion
    code = tool().main([base, str(tmp_path / "red.txt"), str(tmp_path / "red-empty.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, ["no_red: a red record lists no failure: red-empty.txt"])


def test_a_test_in_a_class_or_in_a_subfolder_is_refused_by_its_file(tmp_path, capsys):  # NE3 (the expectation of P11, D)
    base = repository(tmp_path, BEFORE, BEFORE + "\n\nclass TestGroup:\n    def test_inside(self):\n        assert 1\n")
    (tmp_path / "tests" / "sub").mkdir()
    (tmp_path / "tests" / "sub" / "test_b.py").write_text("def test_below():\n    assert 1\n")
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_changed - AssertionError\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text("[]")
    code = tool().main([base, str(tmp_path / "red.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [
        "no_red: tests this tool does not read: tests/sub/test_b.py: in a subfolder",
        "no_red: tests this tool does not read: tests/test_a.py: in a class"])


def test_a_test_in_another_form_is_refused_and_a_helper_s_class_is_not(tmp_path, capsys):  # NE3: what a test is comes from pytest's own collection
    base = repository(tmp_path, BEFORE, BEFORE + "\n\nclass Tested:\n    value = 1\n")
    for name, text in (("kit_test.py", "def test_named():\n    assert 1\n"), ("test_b.py", "def testkit():\n    assert 1\n"),
                       ("test_c.py", "import unittest\n\n\nclass Kit(unittest.TestCase):\n    def test_inside(self):\n        assert 1\n")):
        (tmp_path / "tests" / name).write_text(text)
    (tmp_path / "red.txt").write_text("FAILED tests/test_a.py::test_changed - AssertionError\n")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "mutants.json").write_text("[]")
    code = tool().main([base, str(tmp_path / "red.txt"), "--root", str(tmp_path)])
    assert (code, capsys.readouterr().out.splitlines()) == (1, [f"no_red: tests this tool does not read: tests/{name}" for name in (
        "kit_test.py: in another form", "test_b.py: in another form", "test_c.py: in a class")])
