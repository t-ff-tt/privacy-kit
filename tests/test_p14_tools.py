"""The tools that measure, at P14 (its expectation, C): what gitleaks' report may not carry, the planted values and the clean set's, but for the markers of documentation, which are no value and which its report shows beside
what it redacts; and which kit an output has to name, this one's or v1.0.0's, each by its own record; and the times over another repository's files, so that two versions are timed over the same ones."""
import hashlib
import sys
from pathlib import Path

from caught import caught
from evaluation import clean, planted
from tools import measured

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import counts  # noqa: E402  as tests/test_counts.py reaches it
import timing  # noqa: E402

from repos import made  # noqa: E402


def test_a_marker_of_documentation_is_no_value_to_hide():
    built, made = [planted.build(name) for name in planted.cases()[:3]], clean.files(planted.SEED)
    traps = [trap for f in made for trap in f["traps"]]
    markers = {id(trap["value"]) for trap in traps if trap["trap"] == "marker"}
    kept = caught((AttributeError,), lambda: [id(value) for value in counts.hidden(built, made)])
    assert (len(markers) > 0, markers & set(kept), len(kept)) == (True, set(), sum(len(case["values"]) for case in built) + len(traps) - len(markers))


def test_an_output_of_v1_0_0_names_that_version_s_own_record(tmp_path, monkeypatch):  # by the sha256 of its record, once this version is out: the kit that an output measures, or the other one beside it
    one, two = (hashlib.sha256(text).hexdigest() for text in (b"this\n", b"the other\n"))
    (tmp_path / "evaluation").mkdir()
    (tmp_path / "evaluation/measured.sha256").write_bytes(b"this\n"), (tmp_path / "evaluation/measured-v1.0.0.sha256").write_bytes(b"the other\n")
    monkeypatch.setattr(measured, "released", lambda root: "1.1.0")
    said = lambda which, sha, **more: caught((TypeError, AttributeError), lambda: measured.unnamed(tmp_path, f"the {which}kit: sha256 {sha} (x\n", before=True, **more))
    other = getattr(measured, "OTHER", None)
    assert [said("", two), said("", one), said("other ", two, said=other), said("other ", one, said=other)] == [None, "it names another kit than the record's"] * 2


def test_the_times_read_another_repository_s_files(tmp_path, capsys):
    made(tmp_path / "r", {"a.txt": "one\n", "b.txt": "three\n"})
    caught((SystemExit,), lambda: timing.main(["--small", "--files", str(tmp_path / "r")]))
    largest = [line for line in capsys.readouterr().out.splitlines() if line.startswith("the largest file: ")]
    assert largest == ["the largest file: 6 bytes, of 2; limit 1048576 bytes: within"]


def test_the_times_leave_out_the_file_that_passes_by_an_exception():  # a measure has no list of exceptions, and reads what is clean alone
    names = {path.relative_to(timing.ROOT).as_posix() for path in timing.own_files()}
    assert ("docs/usage.md" in names, "docs/false-alarms.md" in names) == (False, True)
