"""P10's D: the known false alarm of the bare 11 digits' rule, a CI run's id read as a phone or a CPF, its rate measured by the
kit's own detector on a seeded sample of 11-digit ids (decision 81; P10's expectation, D). Every id is built at run time; the
CPF's check digits come from the planted generator's own code, never the detector's. The tool is reached at the call, by
`caught`, so that the red is an assertion's (decision 86)."""
import importlib
import re
import subprocess
import sys
from pathlib import Path

from caught import caught

ROOT = Path(__file__).resolve().parent.parent
MISSING = (ModuleNotFoundError, AttributeError, ImportError)


def tool():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module("tools.false_alarms")


def call(name, *args):
    return caught(MISSING + (ValueError,), lambda: getattr(tool(), name)(*args))


def digits():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module("evaluation.digits")


def not_a_cpf(first9):
    """The 11 digits whose last two are not the CPF's check digits of the first nine."""
    right = digits().cpf_digits(first9)
    wrong = f"{(int(right) + 1) % 100:02d}"
    return first9 + wrong


def test_the_rate_by_default(capsys):  # FA1
    code = caught(MISSING, lambda: tool().main([]))
    out = capsys.readouterr().out
    pattern = (r"bare-id: \d+\.\d% of 100,000 11-digit ids, seed 2026 \(the kit's bare 11 digits' rule, read as a phone "
               r"or a CPF\)\n")
    hits = call("rate", 2026, 1000)
    assert (code, re.fullmatch(pattern, out) is not None, isinstance(hits, tuple) and 0 < hits[0] < 1000) == (0, True, True)


def test_the_tool_reads_each_id_as_the_kit_does():  # FA2
    phone = not_a_cpf("119" + "482736")         # a valid area code, then 9: a phone, its CPF digits made wrong
    no_area = not_a_cpf("209" + "482736")       # 20 is no area code
    eight = not_a_cpf("118" + "482736")         # a valid area code, then 8
    base = "204" + "827361"                     # no phone's shape
    cpf = base + digits().cpf_digits(base)       # a CPF by the generator's own digits
    assert [call("reads_as", text) for text in (phone, no_area, eight, cpf)] == [{"phone"}, set(), set(), {"cpf"}]


def test_an_empty_sample_has_no_rate(capsys):  # FA3
    code = caught(MISSING, lambda: tool().main(["--sample", "0"]))
    assert (code, capsys.readouterr().err) == (1, "false_alarms: an empty sample has no rate\n")


def test_the_same_seed_gives_the_same_rate():  # FA4
    assert (call("rate", 7, 2000) == call("rate", 7, 2000), call("sample", 7, 5) == call("sample", 7, 5),
            call("sample", 7, 5) != call("sample", 8, 5)) == (True, True, True)


def test_the_sample_is_of_11_digit_ids():  # FA5
    ids = call("sample", 2026, 500)
    assert (isinstance(ids, list), all(len(i) == 11 and i.isdigit() and i[0] != "0" for i in ids), len(ids)) == (True, True, 500)


def test_the_tool_runs_by_its_module_s_name_too():  # NE9 (the expectation of P11, D)
    done = subprocess.run([sys.executable, "-m", "tools.false_alarms", "--sample", "9"], cwd=ROOT, capture_output=True, text=True)
    assert (done.returncode, [line.split(":")[0] for line in done.stdout.splitlines()]) == (0, ["the kit", "bare-id"])
