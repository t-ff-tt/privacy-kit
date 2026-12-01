"""P9's pre-mortem's fixes in the runner (decision 128; P9's expectation, "The pre-mortem's fixes"): each line's file placed by
the path the kit itself would print for it, so that a silent file of the same folder never takes a bracket's line (PM-F-01's
family), and the placements counted with no recursion (PM-F-02). Every value is built at run time.
"""
import random
import string

import pytest

from caught import caught
from evaluation import planted, runner
from evaluation.masked import MaskedValue


def case(files, terms=None):
    return {"files": [{"path": MaskedValue("path", p), "data": MaskedValue("data", d)} for p, d in files],
            "message": None, "author": None, "committer": None, "tag": None,
            "terms": None if terms is None else MaskedValue("terms", terms)}


def in_path(kind, index):
    return [{"outcome": "block", "findings": [{"types": [kind], "place": "path", "file": index, "line": None}]}]


@pytest.mark.parametrize("files, index", [
    (((".env", b"NAME=one\n"), ("README.md", b"one\n")), 0),
    ((("config/app.txt", b"one\n"), ("config/.env", b"NAME=one\n")), 1),
    (((".env", b"NAME=one\n"), (".env.example", b"NAME=one\n")), 0)],
    ids=["at-the-root", "in-a-folder", "beside-its-example"])
def test_an_env_file_beside_a_silent_file_of_its_folder_is_placed(files, index):  # PF1
    assert runner.run_places([case(files)]) == in_path("env_file", index)


def test_a_term_as_a_file_s_name_beside_a_silent_file_is_placed():  # PF2
    term = "".join(random.Random("P9:PF2").choice(string.ascii_lowercase) for _ in range(9))
    files = ((f"notes/{term}.md", b"one\n"), ("notes/other.md", b"one\n"))
    assert runner.run_places([case(files, terms=f"{term}\n")]) == in_path("private_term", 0)


def test_a_token_as_a_file_s_name_beside_a_silent_file_is_placed():  # PF3
    value = planted.token(random.Random("P9:PF3"), "gh" + "p_")
    files = (("keys/plain.txt", b"one\n"), (f"keys/{value}.txt", b"one\n"))
    assert runner.run_places([case(files)]) == in_path("token", 1)


def test_six_hundred_files_each_with_a_line_are_placed_in_order():  # PF4
    names = [f"f{i:04d}.txt" for i in range(600)]
    got = caught((RecursionError, runner.RunnerError), lambda: runner.placed([(name, 1) for name in names], names, 0))
    assert got == list(range(600))
