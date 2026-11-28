"""The engine and the review causes (PLAN.md, 2.3; decisions 8 and 43; the expectation of P2).

Each case checks the whole output, the summary line included, and the exit code; "lowered"
cases set the engine's time limit to 0.3 s, so that the suite does not wait 2 s for each.
"""
import multiprocessing
import time

import pytest

from canary import CANARY, STALL, SlowStart, dies, exits, plant, prints, raises, seeded, trap
from privacy_kit import engine
from privacy_kit.cli import main
from privacy_kit.engine import Engine

WAY = "to let it pass, add a whole-file exception to .privacy-kit/exceptions.json"
MIB = 1 << 20


@pytest.fixture
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def lowered(monkeypatch):
    monkeypatch.setattr(engine, "TIMEOUT", 0.3)


def write(folder, name, data):
    (folder / name).write_bytes(data if isinstance(data, bytes) else data.encode())


def run(capsys, paths, detectors=(CANARY,)):
    code = main(["scan", *paths], detectors=list(detectors))
    return code, capsys.readouterr().out.splitlines()


def canary_line(rng):
    return f"key {plant(rng).reveal()}\n"


def test_one_child_serves_every_file(here, capsys):  # G1
    rng = seeded()
    for name in ("a.txt", "b.txt", "c.txt"):
        write(here, name, canary_line(rng))
    assert run(capsys, ["a.txt", "b.txt", "c.txt"]) == (1, ["a.txt:1: canary", "b.txt:1: canary", "c.txt:1: canary",
                                                            "kit: blocked: 3 findings"])
    with Engine([CANARY]) as searcher:
        found = [searcher.search(canary_line(rng))[0] for _ in range(3)]
        assert ([len(hits) for hits in found], searcher.children) == ([1, 1, 1], 1)


@pytest.mark.clock
def test_the_trap_ends_in_review_within_5_s(here, capsys):  # G2, at the real limit
    write(here, "trap.txt", trap())
    start = time.monotonic()
    result = run(capsys, ["trap.txt"], (CANARY, STALL))
    elapsed = time.monotonic() - start
    assert result == (3, [f"trap.txt: review: its search passed 2 s; {WAY}", "kit: review: 1 file"])
    assert elapsed < 5


def test_the_file_after_the_trap_is_searched(here, capsys, lowered):  # G3
    write(here, "trap.txt", trap())
    write(here, "a.txt", canary_line(seeded()))
    assert run(capsys, ["trap.txt", "a.txt"], (CANARY, STALL)) == (
        1, [f"trap.txt: review: its search passed 0.3 s; {WAY}", "a.txt:1: canary", "kit: blocked: 1 finding; 1 file in review"])
    with Engine([CANARY, STALL]) as searcher:
        outcomes = [searcher.search(trap()), searcher.search(canary_line(seeded()))]
        assert ([why for _, why in outcomes], len(outcomes[1][0]), searcher.children) == (["time", None], 1, 2)


def test_the_trap_in_the_middle(here, capsys, lowered):  # G15
    rng = seeded()
    write(here, "a.txt", canary_line(rng))
    write(here, "trap.txt", trap())
    write(here, "b.txt", canary_line(rng))
    assert run(capsys, ["a.txt", "trap.txt", "b.txt"], (CANARY, STALL)) == (
        1, ["a.txt:1: canary", f"trap.txt: review: its search passed 0.3 s; {WAY}", "b.txt:1: canary",
            "kit: blocked: 2 findings; 1 file in review"])


def test_a_detector_that_raises_sends_to_review(here, capsys, lowered):  # G5
    rng = seeded()
    value = plant(rng)
    write(here, "a.txt", f"KITRAISE {value.reveal()}\n")
    write(here, "b.txt", canary_line(rng))
    code, out = run(capsys, ["a.txt", "b.txt"], (CANARY, raises))
    assert (code, out) == (1, [f"a.txt: review: its search failed; {WAY}", "b.txt:1: canary",
                               "kit: blocked: 1 finding; 1 file in review"])
    assert value.reveal() not in "\n".join(out)


def test_a_child_that_dies_sends_to_review(here, capsys):  # G6
    write(here, "a.txt", "KITDIE\n")
    write(here, "b.txt", canary_line(seeded()))
    assert run(capsys, ["a.txt", "b.txt"], (CANARY, dies)) == (
        1, [f"a.txt: review: its search failed; {WAY}", "b.txt:1: canary", "kit: blocked: 1 finding; 1 file in review"])
    with Engine([CANARY, dies]) as searcher:
        outcomes = [searcher.search("KITDIE"), searcher.search(canary_line(seeded()))]
        assert ([why for _, why in outcomes], len(outcomes[1][0]), searcher.children) == (["failed", None], 1, 2)


def test_a_path_whose_search_stalls_is_not_shown(here, capsys, lowered):  # G7
    name = trap().strip() + ".txt"
    write(here, name, "clean\n")
    code, out = run(capsys, [name], (CANARY, STALL))
    assert (code, out) == (3, ["[a path whose search passed 0.3 s]: review: its path's search passed 0.3 s; rename it",
                               "kit: review: 1 file"])
    assert "KITSTALL" not in "\n".join(out)


def test_the_path_is_searched_apart_from_its_content(here, capsys, lowered):  # G8
    value = plant(seeded())
    write(here, f"x-{value.reveal()}.txt", trap())
    code, out = run(capsys, [f"x-{value.reveal()}.txt"], (CANARY, STALL))
    assert (code, out) == (1, ["x-[canary].txt: in the path: canary", f"x-[canary].txt: review: its search passed 0.3 s; {WAY}",
                               "kit: blocked: 1 finding; 1 file in review"])


def test_no_child_outlives_the_run(here, capsys):  # G9
    write(here, "a.txt", canary_line(seeded()))
    assert run(capsys, ["a.txt"])[0] == 1
    assert multiprocessing.active_children() == []


def sized(size, head):
    """A text of exactly `size` bytes whose first line is `head`."""
    return head.encode() + b"a" * (size - len(head.encode()) - 1) + b"\n"


def test_over_the_size_limit_is_review_unread(here, capsys):  # V1
    write(here, "big.txt", sized(MIB + 1, canary_line(seeded())))
    assert run(capsys, ["big.txt"]) == (3, [f"big.txt: review: over 1 MiB; {WAY}", "kit: review: 1 file"])


def test_at_the_size_limit_is_read(here, capsys):  # V2
    write(here, "big.txt", sized(MIB, canary_line(seeded())))
    assert run(capsys, ["big.txt"]) == (1, ["big.txt:1: canary", "kit: blocked: 1 finding"])


def test_16_mib_is_review(here, capsys):  # V3
    write(here, "big.txt", sized(16 * MIB, "clean\n"))
    assert run(capsys, ["big.txt"]) == (3, [f"big.txt: review: over 1 MiB; {WAY}", "kit: review: 1 file"])


def with_nul_at(index, head):
    data = bytearray(sized(9000, head))
    data[index] = 0
    return bytes(data)


def test_a_nul_in_the_first_8000_bytes_is_binary(here, capsys):  # V4
    write(here, "bin.dat", with_nul_at(7999, canary_line(seeded())))
    assert run(capsys, ["bin.dat"]) == (3, [f"bin.dat: review: binary; {WAY}", "kit: review: 1 file"])


def test_a_nul_after_8000_bytes_is_read(here, capsys):  # V5
    write(here, "bin.dat", with_nul_at(8000, canary_line(seeded())))
    assert run(capsys, ["bin.dat"]) == (1, ["bin.dat:1: canary", "kit: blocked: 1 finding"])


def test_invalid_utf8_is_read_as_latin1(here, capsys):  # V7, in place of P0's test_invalid_utf8_goes_to_review_until_p2
    write(here, "a.txt", b"\xff\xfe one\n" + canary_line(seeded()).encode())
    assert run(capsys, ["a.txt"]) == (1, ["a.txt:2: canary", "kit: blocked: 1 finding"])


def test_latin1_keeps_a_letter_outside_ascii(here, capsys):  # V8
    from canary import ACCENT
    value = plant(seeded(), "accent", "KITÇ-")
    write(here, "a.txt", value.reveal().encode("latin-1") + b"\n")
    assert run(capsys, ["a.txt"], (ACCENT,)) == (1, ["a.txt:1: accent", "kit: blocked: 1 finding"])


def test_a_utf16_spreadsheet_is_binary(here, capsys):  # V9: a spreadsheet program's "Unicode text"
    text = f"Nome\tDocumento\nJoão\t{plant(seeded()).reveal()}\n"
    write(here, "sheet.txt", b"\xff\xfe" + text.encode("utf-16-le"))
    assert run(capsys, ["sheet.txt"]) == (3, [f"sheet.txt: review: binary; {WAY}", "kit: review: 1 file"])


def test_utf16_never_reaches_latin1(here, capsys):  # V10: no NUL in its first 8,000 bytes
    text = "中" * 4000 + "\n" + canary_line(seeded())
    data = b"\xff\xfe" + text.encode("utf-16-le")
    assert b"\0" not in data[:8000] and b"\0" in data
    write(here, "wide.txt", data)
    assert run(capsys, ["wide.txt"]) == (3, [f"wide.txt: review: binary; {WAY}", "kit: review: 1 file"])


def test_a_path_whose_search_fails_says_so(here, capsys):  # G11, the reviewer's R-01
    write(here, "KITRAISE.txt", "clean\n")
    assert run(capsys, ["KITRAISE.txt"], (CANARY, raises)) == (
        3, ["[a path whose search failed]: review: its path's search failed; rename it", "kit: review: 1 file"])


def test_a_detector_that_exits_shows_no_value(here, capfd):  # G12, the reviewer's R-02
    value = plant(seeded())
    write(here, "a.txt", f"KITEXIT {value.reveal()}\n")
    code = main(["scan", "a.txt"], detectors=[CANARY, exits])
    out, err = capfd.readouterr()
    assert (code, out.splitlines(), value.reveal() in out + err) == (
        3, [f"a.txt: review: its search failed; {WAY}", "kit: review: 1 file"], False)


def test_a_detector_that_prints_shows_no_value(here, capfd):  # G13, the reviewer's R-02
    value = plant(seeded())
    write(here, "a.txt", f"KITPRINT {value.reveal()}\n")
    code = main(["scan", "a.txt"], detectors=[CANARY, prints])
    out, err = capfd.readouterr()
    assert (code, out.splitlines(), value.reveal() in out + err) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"], False)


def test_the_childs_start_is_not_timed(here, capsys, lowered):  # G14, the reviewer's R-07
    write(here, "a.txt", canary_line(seeded()))
    slow = SlowStart("canary", "KITCANARY-[0-9a-f]{12}")
    assert run(capsys, ["a.txt"], (slow,)) == (1, ["a.txt:1: canary", "kit: blocked: 1 finding"])

