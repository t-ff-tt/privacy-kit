"""Decision 110: no prose record of docs/ gets a clock time typed, by the rule's own pattern (P9's expectation, A). The forms are
written by their marks in the records, and these cases build their examples at run time, as the tests build their values. The
check of this repository's own lines is a step of tools/ci.sh (CI3), since a mutant's copy holds no `.git`; these cases read
repositories of their own. The names the code before lacks are reached at the call, by `caught`.
"""
import importlib
import sys
from pathlib import Path

import pytest

from caught import caught
from repos import made, write

ROOT = Path(__file__).resolve().parent.parent
HOURS, MINUTES, SECONDS = str(20 + 3), "0" + str(7), "0" + str(5)
HM, HMS = f"{HOURS}:{MINUTES}", f"{HOURS}:{MINUTES}:{SECONDS}"


def tool():
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    return importlib.import_module("clock_times")


def forms(line):
    return caught((ModuleNotFoundError, AttributeError), lambda: tool().forms(line))


def offenders(root, base):
    return caught((ModuleNotFoundError, AttributeError), lambda: tool().offenders(root, base))


@pytest.mark.parametrize("line, form", [
    (f"read at {HM}, then", "HH:MM"), (f"read by {HM}", "HH:MM"), (f"the clock ({HM})", "HH:MM"), (f"it gave {HMS}", "HH:MM"),
    (f"at {HOURS}h{MINUTES}", "HHhMM"), (f"{11} pm", "am/pm"), (f"{9} a.m.", "am/pm"),
    (f"2026-11-29T{HMS}", "HH:MM"), (f"{HMS}Z", "HH:MM"),
], ids=["after-at", "after-by", "in-parentheses", "with-seconds", "with-h", "with-pm", "with-am-dots", "iso", "zulu"])
def test_each_form_of_a_clock_time_is_found(line, form):  # CT1
    assert forms(line) == [form]


@pytest.mark.parametrize("line", [
    "v8.30.1", f"x{HM}y", f"host:{HM}", f"a:{HM}", f"ATZ{HM}", f"AT{HM}", "a ratio 1:1", "2026-11-29", "2.95 s",
    "3be84f67da477f8d", "12h of work", "decision 84, (5)",
], ids=["version", "inside-a-word", "after-a-host", "after-a-colon", "after-atz", "after-at-glued", "ratio", "date-alone",
        "decimal", "sha256-prefix", "hours-alone", "decision"])
def test_a_near_text_is_not_a_clock_time(line):  # CT2
    assert forms(line) == []


def test_the_stamp_of_bring_is_left_out_and_a_time_beside_it_is_not():  # CT3
    stamp = f"The clock at this bring, by bring.py's `date`: Mon Nov 30 {HMS} -03 2026."
    assert (forms(stamp), forms(stamp + f" Then at {HM}.")) == ([], ["HH:MM"])


def test_the_lines_added_to_docs_markdown_and_an_output_s_header_are_read(tmp_path):  # CT4
    repo = tmp_path / "r"
    base = made(repo, {"docs/a.md": "one\n", "docs/method/P0/notes-outputs.txt": "*Brought by phase.*\n\n## 1. x\n"})
    write(repo, {"docs/a.md": f"one\nat {HM}\n",
                 "docs/method/P0/notes-outputs.txt": f"*Brought at {HM}.*\n*Brought by phase.*\n\n## 1. x\n{HMS}\n",
                 "docs/method/P0/red.txt": f"{HMS}\n"})
    (repo / "docs" / "new.md").write_text(f"({HM})\n")
    assert offenders(repo, base) == [("docs/a.md", 2, ["HH:MM"]), ("docs/method/P0/notes-outputs.txt", 1, ["HH:MM"]),
                                     ("docs/new.md", 1, ["HH:MM"])]


def test_only_the_lines_added_since_the_base_are_read(tmp_path):  # CT5
    repo = tmp_path / "r"
    base = made(repo, {"docs/old.md": f"written at {HM}\n"})
    write(repo, {"docs/old.md": f"written at {HM}\nand a line\n"})
    assert offenders(repo, base) == []
