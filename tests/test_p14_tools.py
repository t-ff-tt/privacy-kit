"""The tools that measure, at P14 (its expectation, C): what gitleaks' report may not carry, the planted values and the clean set's, but for the markers of documentation, which are no value and which its report shows beside
what it redacts."""
import sys
from pathlib import Path

from caught import caught
from evaluation import clean, planted

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import counts  # noqa: E402  as tests/test_counts.py reaches it


def test_a_marker_of_documentation_is_no_value_to_hide():
    built, made = [planted.build(name) for name in planted.cases()[:3]], clean.files(planted.SEED)
    traps = [trap for f in made for trap in f["traps"]]
    markers = {id(trap["value"]) for trap in traps if trap["trap"] == "marker"}
    kept = caught((AttributeError,), lambda: [id(value) for value in counts.hidden(built, made)])
    assert (len(markers) > 0, markers & set(kept), len(kept)) == (True, set(), sum(len(case["values"]) for case in built) + len(traps) - len(markers))
