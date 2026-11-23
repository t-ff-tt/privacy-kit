# P1: the check digits, the two generators, the freeze and the counts

*The step's report, written on 2026-11-23, at 04:48, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P1.md](../expectations/P1.md), its section "P1", written from 04:20, before any code, with its note of 04:30, before the red run; the red run is [red.txt](red.txt), and the acceptance, [acceptance.txt](acceptance.txt). Step 0 has its own report, [report-step0.md](report-step0.md).*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: every new test fails, at its import or at the missing tool; the 38 of P0 and step 0 pass | the 5 of the freeze fail with `FileNotFoundError` and the 4 other files do not import (`cannot import name`); 38 pass, and 38 pass apart | [red.txt](red.txt) |
| the suite green | 72 passed: the 38 and the 34 new | [acceptance.txt](acceptance.txt), 1 |
| no test passes with every imported function returning `None` | 83 functions rewritten, 72 tests run, 0 still passing | [acceptance.txt](acceptance.txt), 2 |
| the proof still passes | PASS | [acceptance.txt](acceptance.txt), 3 |
| 44 new mutants, each killed by its case, and the 34 before | 78 of 78; each of the 44 new fails at an assertion of its own case, with `AssertionError` | [acceptance.txt](acceptance.txt), 4 and 9 |
| the freeze, written by a command, holds, and `shasum -a 256 -c` reads it | "frozen: 5 files; all match", and 5 lines "OK"; the sha256 of `evaluation/frozen.sha256` is `c1020f1786f37a51af82c6c8e5ac3865bf87442b1b36472f08d11435ddaf8557` | [acceptance.txt](acceptance.txt), 5 and 6 |
| 185 planted cases, 7 near misses, by the table's rules, places and kinds; 26 clean files and 288 traps, by the table's traps | the same, line by line | [acceptance.txt](acceptance.txt), 6 |
| no test deleted or weakened from `271e820` | 38 tests before, 72 after; none deleted, none changed; exit 0 | [acceptance.txt](acceptance.txt), 7 |
| 1,116 to 1,496 lines outside `docs/` (estimate); the plan's 977 to 1,394, ceiling 2,091 | 1,390 added and 2 deleted, in 14 files | [acceptance.txt](acceptance.txt), 8 |

**The size, piece by piece** (summed by script, lines added): `evaluation/planted.py` 325, against 240 to 310; `tools/counts.py` 68, against 40 to 60; `tests/test_planted.py` 221, against 160 to 210; `tests/test_freeze.py` 62 and `tests/test_counts.py` 54, each a few lines past their tops; `tests/test_digits.py` 58, `tests/test_clean.py` 95 and the mutants' 89, under their floors; the others within. In all, 1,390, inside the prediction and, by 4 lines, inside the plan's range.

**The session** (decision 33): P1, from its expectation at 04:20 to this report at 04:48, by `date`, within its 1 session.

## What the cycle caught

- **A mutant killed by another case.** At the whole list's first run, `planted-datetime-cnpj` was "killed by another case": the mutant forced a base with the date-and-time shape but left the generator's own check of that shape on, so the generator drew again until the shape was gone, and only the freeze's test failed. The expectation's mutant switches the check off and forces the shape; written so, it fails its own case, P7, at the assertion of doubt 4 ([acceptance.txt](acceptance.txt), 9).
- **A marker that the gate would read as a phone.** The leak check refused `evaluation/clean.py` at its line of the equal digits: the mobile of nines and the phone of twos were literals. They are built at run time now, like every other value of the generators.
- **An edge of doubt 3 in the clean set.** A clean id of 14 capitals and digits had a base with no run of 10 digits, but its two check digits could make 11 digits in a row, touching a letter, which is the edge that doubt 3 leaves open. The whole value is now drawn until it has no run of 10 digits, and C3 asserts it.
- **A test narrower than its expectation.** P7 refused a bare value at the start of a CSV row, whose left neighbour is a line break, though the expectation lists "the start or the end of a line": the test was fixed before the green run, not the generator.
- **The kill's reason, by code.** A script applied each new mutant in a throwaway copy and ran its case with `--tb=line`: each of the 44 fails at an assertion line of its own case. One, `planted-bare-glued`, fails first at the assertion of the token's neighbours, since the tokens of `.md` come first; with that assertion switched off, in a throwaway copy, it fails at the bare value's own, so its rule kills it too ([acceptance.txt](acceptance.txt), 9).
- **Two numbers written from memory, against the owner's rule** (every sum by script, every time by `date`): the note of the expectation said "04:47", where `date` said 04:30, and it and the red run's header said 39 new tests, where a script's count gives 34. Both were corrected in place: the count with a note in the expectation and in the red run's header; the time with none there, so this paragraph is its record.

## What changed from the expectation, and why

- **N4,** the check in two processes with two hash seeds, moved out of P3 and C2 into a case of its own, in the note of 04:30, before the red run.
- **The mutant `planted-alnum-numeric` became `planted-alnum-lowercase`.** A base of digits only never meets the generator's own rule for an alphanumeric CNPJ (a letter, and no run of 10 digits), so the draw would never end: the mutant would hang its case, not fail it. The lowercase mutant breaks the same promise, a CNPJ of capitals and digits, and P5 kills it.
- **The password keys live in `evaluation/digits.py`,** with the other facts of 2.2, so the two generators read them from one place; the phone words are defined there too, as `PHONE_WORDS`, but nothing reads them yet: the planted table writes its context words as literals, and the tests keep their own list (the session's checker, C-01). `evaluation/clean.py` takes `draw` and `number` from `evaluation/planted.py`. Both files are frozen.

## What was not done, and why

Nothing of the expectation was left out. The planted addresses use syllable domains outside the reserved ones, since an address that must block cannot be in one; such a domain may exist by chance, but the values are generated at test time and never stored nor printed, so no real domain enters the repository. Two things wait, as it says: the private key written over several lines comes in at P4's expectation, before its detector, once doubt 9 is answered, as a recorded re-freeze; and the counts' script prints the positions of a hit on a clean trap from P4 on, when there is a detector to hit one.

## The cost

No agent ran in the step; the main session wrote the code and the records. The session's checker comes at the close.

## After the session's checker (at 05:05, by `date`)

The checker found 4 points, all taken ([skeptic/session-p1-generators-checker.md](../skeptic/session-p1-generators-checker.md)): the phone words, which this report said both generators read, and nothing reads (C-01); the brief's file and the launched brief, which differed in their cost sentence (C-02); the freeze's check, whose fourth way to exit 1, a list of other files, had no case and no mutant (C-03); and the expectation's table, which still named the replaced mutant with no note (C-04). C-03 was fixed at its root, red first: the mutant `freeze-ignores-the-list` survived today's suite ([red-c03.txt](red-c03.txt)), and the new case F6 kills it. Then: 73 tests pass; none passes with every function returning `None`; the proof passes; 79 mutants, each killed by its own case; the freeze holds; no test deleted or weakened from `271e820`; 1,401 lines added outside `docs/`, past the plan's 1,394 by 7, within its ceiling of 2,091 and within this step's prediction ([acceptance.txt](acceptance.txt), 10). The checker used 165,995 tokens against 102,945 to 107,445 computed, past 1.5 times the top, so the checkers' estimate goes back to the owner (decision 19).
