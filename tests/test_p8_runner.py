"""The runner's position (P8's expectation, A; decision 104): a finding's file placed by the kit's own order (Git's index in
the commit mode, the arguments in the scan mode), each group of lines with one shown path given the file at or after the last
one placed whose path it fits, a bracket fitting only its own types' characters; one placement alone holds, any other count
is refused, never guessed. Every value is built at run time.
"""
import random

from caught import caught
from evaluation import planted, runner
from evaluation.masked import MaskedValue


def cpf(seed, near=False):
    """A CPF's 11 bare digits, valid or a near miss of the same shape, by the planted generator's own functions."""
    g = random.Random(f"P8:{seed}")
    if not near:
        return planted.bare_11(g, "cpf")
    value = planted.bare_11(g, "cpf")
    return value[:-1] + str((int(value[-1]) + 1) % 10)


def case(*files):
    return {"files": [{"path": MaskedValue("path", p), "data": MaskedValue("data", d)} for p, d in files],
            "message": None, "author": None, "committer": None, "tag": None, "terms": None}


def placing(lines, raws, n=0):
    """The runner's placement of a case's lines, each (shown path, its place: 'path', a line's number or 'review'), over its
    raw paths in the kit's own order; or the refusal's class and message."""
    return caught(lambda: (runner.RunnerError, AttributeError), lambda: runner.placed(lines, raws, n))


def test_two_files_in_one_folder_a_value_in_one_name_by_the_commit_mode():  # PO1
    plain, named = ("docs/notes.txt", b"one\n"), (f"docs/{cpf('PO1')}.txt", b"one\n")
    assert runner.run_places([case(plain, named)]) == [
        {"outcome": "block", "findings": [{"types": ["cpf"], "place": "path", "file": 1, "line": None}]}]


def test_two_files_in_one_folder_a_value_in_one_name_by_the_scan_mode():  # PO2
    plain, named = ("docs/notes.txt", b"one\n"), (f"docs/{cpf('PO2')}.txt", b"one\n")
    got = caught((runner.RunnerError,), lambda: runner.run([[plain, named]]))
    assert got == [{"outcome": "block", "findings": [{"types": ["cpf"], "place": "path", "file": 1, "line": None}]}]


def test_two_files_in_one_folder_each_with_a_value_in_its_name():  # PO3
    first, second = sorted([cpf("PO3a"), cpf("PO3b")])
    files = [(f"docs/{second}.txt", b"one\n"), (f"docs/{first}.txt", b"one\n")]  # the case's order is not Git's
    assert runner.run_places([case(*files)]) == [
        {"outcome": "block", "findings": [{"types": ["cpf"], "place": "path", "file": 1, "line": None},
                                          {"types": ["cpf"], "place": "path", "file": 0, "line": None}]}]


def test_two_paths_that_print_alike_are_placed_by_the_order():  # PO4, P2's reviewer's R-09: U+0085 and a byte 0x85
    lines = [("a\\x85", 1), ("a\\x85", 1)]
    assert placing(lines, ["a\x85", "a\udc85"], 7) == [0, 1]


def test_a_silent_near_miss_beside_a_value_is_placed_on_the_value():  # PO5, decision 104's residual, closed by decision 128
    valid, near = cpf("PO5"), cpf("PO5", near=True)
    raws = sorted([f"docs/{valid}.txt", f"docs/{near}.txt"])
    assert placing([("docs/[cpf].txt", "path")], raws, 4) == [raws.index(f"docs/{valid}.txt")]


def test_a_plain_file_and_a_file_with_a_content_finding():  # PO6
    from test_personal import eleven, rng
    text = f"the one {eleven(rng('PO6'), True, False)} here\n".encode()
    assert runner.run_places([case(("docs/notes.txt", b"one\n"), ("docs/other.txt", text))]) == [
        {"outcome": "block", "findings": [{"types": ["cpf"], "place": "content", "file": 1, "line": 1}]}]


def test_a_shown_path_that_fits_no_file_is_refused():  # PO7
    assert placing([("b.txt", 1)], ["a.txt"], 2) == "RunnerError: case 2: its lines fit 0 placements of its files"


def test_a_bracket_fits_only_its_own_types():  # PO8 (amended at decision 128: by the path the kit itself would print)
    address = planted.email(random.Random("P8:PO8"))
    assert (placing([("docs/[cpf].txt", "path")], ["docs/notes.txt", f"docs/{cpf('PO8')}.txt"], 0),
            placing([("[email]/a.txt", "path")], ["notes/a.txt", f"{address}/a.txt"], 0)) == ([1], [1])


def test_a_file_s_lines_go_down_its_places_and_a_new_file_starts_again():  # PO9
    lines = [("a.txt", "path"), ("a.txt", 2), ("a.txt", 5), ("a.txt", "review"), ("a.txt", 3)]
    assert placing(lines, ["a.txt", "a.txt"], 0) == [0, 0, 0, 0, 1]
