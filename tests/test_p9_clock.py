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
from repos import committed, git, made, write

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
    (f"2026-11-29T{HMS}", "HH:MM"), (f"{HMS}Z", "HH:MM"), (f"at {HM}: the run ended", "HH:MM"), (f"{HMS}: started", "HH:MM"),
    (f"recorded at {HM}:", "HH:MM"), (f"at {HOURS}h{MINUTES}min", "HHhMM"), (f"a T{HM}", "HH:MM"),
], ids=["after-at", "after-by", "in-parentheses", "with-seconds", "with-h", "with-pm", "with-am-dots", "iso", "zulu",
        "followed-by-a-colon", "seconds-and-a-colon", "a-colon-at-the-line-s-end", "h-and-min", "a-t-at-a-word-s-edge"])
def test_each_form_of_a_clock_time_is_found(line, form):  # CT1
    assert forms(line) == [form]


@pytest.mark.parametrize("line", [
    "v8.30.1", f"x{HM}y", f"host:{HM}", f"a:{HM}", f"ATZ{HM}", f"AT{HM}", "a ratio 1:1", "2026-11-29", "2.95 s",
    "3be84f67da477f8d", "12h of work", "decision 84, (5)", "10.0.0" + f".{HM}", "1:75 of them", f"{HM}h glued",
], ids=["version", "inside-a-word", "after-a-host", "after-a-colon", "after-atz", "after-at-glued", "ratio", "date-alone",
        "decimal", "sha256-prefix", "hours-alone", "decision", "after-a-dot", "past-fifty-nine", "a-letter-glued-after"])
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


# The review's fixes (decision 121; decisions 123 and 124)

def test_a_time_inside_the_stamp_s_sentence_is_found():  # CT3b
    phrase = "The clock at this bring, by bring.py's `date`: "
    assert (forms(phrase + f"Mon Nov 30 {HMS} -03 2026, and it closed at {HM}."), forms(phrase + f"{HM}.")) == (
        ["HH:MM"], ["HH:MM"])


@pytest.mark.parametrize("name, text", [("docs/a b.md", f"typed at {HM}\n"), ("docs/caf\u00e9.md", f"typed at {HM}\n"),
                                        ("docs/plus.md", f"++ a line\ntyped at {HM}\n")],
                         ids=["a-space", "an-accent", "two-plus-signs"])
def test_a_name_or_a_line_git_writes_otherwise_is_read(tmp_path, name, text):  # CT6
    repo = tmp_path / "r"
    base = made(repo, {name: "one\n"})
    write(repo, {name: "one\n" + text})
    found = offenders(repo, base)
    assert ([(f, which) for f, _, which in found] if isinstance(found, list) else found) == [(name, ["HH:MM"])]


def test_the_repository_s_own_diff_settings_change_nothing(tmp_path):  # CT7
    repo = tmp_path / "r"
    base = made(repo, {"docs/a.md": "one\n"})
    git(repo, "config", "color.ui", "always")
    git(repo, "config", "diff.noprefix", "true")
    write(repo, {"docs/a.md": f"one\nat {HM}\n"})
    assert offenders(repo, base) == [("docs/a.md", 2, ["HH:MM"])]


def test_an_untracked_output_s_header_is_read(tmp_path):  # CT8
    repo = tmp_path / "r"
    base = made(repo, {"docs/a.md": "one\n"})
    folder = repo / "docs" / "method" / "P0"
    folder.mkdir(parents=True)
    (folder / "notes-outputs.txt").write_text(f"*Brought at {HM}.*\n\n## 1. x\n{HMS}\n")
    assert offenders(repo, base) == [("docs/method/P0/notes-outputs.txt", 1, ["HH:MM"])]


def test_the_sections_titles_of_an_output_and_a_red_record_are_read(tmp_path):  # CT9
    repo = tmp_path / "r"
    base = made(repo, {"docs/method/P0/notes-outputs.txt": "*Brought by phase.*\n", "docs/method/P0/red.txt": "# red\n"})
    write(repo, {"docs/method/P0/notes-outputs.txt": f"*Brought by phase.*\n\n## 1. x: at {HM}\n{HMS}\n",
                 "docs/method/P0/red.txt": f"# red\n\n## 1. the run at {HM}\n{HMS}\n"})
    assert offenders(repo, base) == [("docs/method/P0/notes-outputs.txt", 3, ["HH:MM"]), ("docs/method/P0/red.txt", 3, ["HH:MM"])]


def test_a_line_committed_after_the_base_is_read(tmp_path):  # CT10
    repo = tmp_path / "r"
    base = made(repo, {"docs/a.md": "one\n"})
    committed(repo, {"docs/a.md": f"one\nat {HM}\n"})
    assert offenders(repo, base) == [("docs/a.md", 2, ["HH:MM"])]


def test_a_base_the_clone_lacks_is_one_line(tmp_path, capsys):  # CT11
    repo = tmp_path / "r"
    made(repo, {"docs/a.md": "one\n"})
    code = caught((ModuleNotFoundError, AttributeError, Exception),
                  lambda: tool().main(["--base", "0" * 40, "--root", str(repo)]))
    assert (code, capsys.readouterr().out.splitlines()[-1:]) == (1, ["clock_times: the base is not in this clone's history"])
