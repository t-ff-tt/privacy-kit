# AF: the report

*Written on 2026-11-28, from 10:25, by `date`, at AF's acceptance and before its close: the code-review pass, the session's checker, the pin, the push, and the two checks that compare or clone a commit (`tools/check_tests.py`, `tools/ci_steps.py`) wait for the owner, since they need an agent's launch or the step's commit. Every number below is in [red.txt](red.txt), by its section, or in [notes-outputs.txt](notes-outputs.txt), the section named in the last column. The expectation is [expectations/AF.md](../expectations/AF.md); AF2's is [expectations/AF2.md](../expectations/AF2.md) (decision 87).*

## Against the expectation, number by number

| What the expectation said | What happened | Source |
|---|---|---|
| the cases, written before the code | 73 rows, A to K, every `no red:` row named by a mutant | notes-outputs, 22 |
| the red: each `red:` row fails at its assertion on the code before | the first run: 65 failed and 25 passed, 59 by `AssertionError` and 6 by `AttributeError`; run again with the one helper of decision 88, on the code before AF: 68 failed and 26 passed, the rows whose red was an exception made a value turned to `no red:`, each with its mutant; decision 88's own tests: 10 failed and 2 passed, then AO13, AO14 and AO15 each red at its assertion | red.txt, 1 to 6 |
| the suite green | 1,168 passed, in 7 min 43 s | notes-outputs, 34 |
| the None-check, 0 | first 2 of 1,168 still passing (AI9 and AP9b, rewritten); then 0 of 1,168, 285 functions rewritten | notes-outputs, 28 and 29 |
| the whole list on the final tree by the new instrument, every other mutant it marks named for AF2 | 745 mutants: 737 killed by their case, 24 of them by the death they declare (18 of the old list, 6 of AF's), 8 errors, none past its limit, from 09:37:10 to 10:01:46; the 2 mutants added after it proved by `tools/no_red.py` | notes-outputs, 23, 30 and 35 |
| the reasons of AF's new and changed mutants | 78: 76 at their own assertion, 2 my defects, fixed; then 266 whose case decision 88 touched: 234 fine, 32 worked through; then 105 after the instrument's fixes: 103 fine (96 at their own assertion, 7 at their declared fall), 2 declarations corrected, checked by the whole list | notes-outputs, 24, 25 and 27 |
| `tools/no_red.py` over AF's range | 91 tests new or changed since `5593e98`, 33 with no red, each with its mutant; 62 mutants, each fine | notes-outputs, 30 |
| `tools/counts.py --kit` | every planted type as expected in both branches; the clean set, 26 files, 0 hits | notes-outputs, 33 |
| decision 87, (3), before P8 | the planted set (191 cases, 44 list lines) and the clean set (26 files): 0 where the keys' separators find otherwise, 0 identities Git would record otherwise; the script's two self-checks find their fabricated cases | notes-outputs, 31 |
| the size, 1,073 to 1,858 (decision 87), 1,634 to 1,839 with decision 88's part, ceiling 2,787 | 1,793 lines added outside `docs/` (834 in tracked files, 959 in 6 new files), 272 deleted | notes-outputs, 32 |
| `tools/check_tests.py` and `tools/ci_steps.py` | after the step's commit, the owner's | — |

## The whole list's own findings, AF2's items (decision 87, (2))

No count of "N of N" until AF2's close. Eight mutants of code AF did not change end as errors by the new instrument: `kit-entry-point-wrong` (the case fell by `TypeError` at `tests/test_cli.py`), `citations-missing-value-passes` (`KeyError` at `tools/citations.py`, the triage's 3.1), `engine-no-restart` and `engine-start-timed` (a failed search), `install-folder-local` (`NotADirectoryError`), `status-python-unchecked` (`FileNotFoundError`), `commit-needs-head` (`GitError`) and `message-read-as-a-list` (`UnicodeDecodeError`). Each declares its death, when the fall is its purpose, or is rewritten to its intent, in AF2.

## What the cycle caught

- **Decision 88, the owner's:** the family's third time in the instrument (a mutant counted killed by something its test does not check): the tests' helpers turned any exception into a value, and a test that fails by the clock could kill a mutant on a slow machine. The form is now forbidden by a test of the suite (`tools/broad_except.py`, 0 of 11 left in 10 files), one helper names its types, and a death at a clock's test counts only when its unmutated case passes right after.
- **Three defects of the instrument, each found by one of its own mutants, each closed as a class with a fabricated case, red first:** a warning's summary line and a case's captured output read as failure lines (`observer-always-error` survived by it; AO14); an exception of a module read as the module's first word (`subprocess.CalledProcessError` as `subprocess`; AO15); and `--reasons` taking neither pytest's `Failed` nor a declared fall (AO13).
- **The sweep caught a mutant of mine:** `load-stops-on-invalid`'s new text read `error`, which it no longer bound.
- **The read-back met the old reader's mutants:** a mutant of `reader.commit` now ends in a refusal the read-back raises; the tests' helpers keep it in a value, so that it fails at the test's assertion; two old mutants left with their reasons (`reader-default-cleanup`, replaced by `build-commit-cleanup`; `reader-autocrlf`, equivalent under `--no-filters`), and K9 now signs a tag, since `commit-tree` signs nothing.
- **AP9's first red could not tell the kill:** the stand-in's child held the runner's pipe, so the code before waited for it; the child off the pipe, the red ran again.
- **The None-check caught AI9 and AP9b** (a value the None-check gives for free; a constant read directly), rewritten; **`tools/no_red.py` caught two changed tests with no mutant** (WR21, changed by the clock's mark alone; `test_validate_accepts_each_place`, by the helper), each given one.
- **My slips:** "86 rows" typed from memory (the script said 76); decision 86's count of P7's split wrong in my question, and its total of 23 (the tool's own `touched()` says 16); a time typed as "08:5x", corrected by the clock; an `&` inside a background command, twice, and the zsh's one word for a list of ids, once, each caught before any result was read; and, caught by the owner's reading at 15:05, the 24 mutants that declare their death written "old", when 6 are AF's, and how many of the 737 they are left unsaid (notes-outputs, 35).

## What changed from the expectation, and why

- The rows the red decided: AB5, AB5b and AB6 red; AB8 split into AB8 and AB8b; AP8 by a stand-in on both sides, since the trap file stalls only the tests' own detector; AP7b by a tag's message holding a NUL; AP15's red an assertion's; AO10's red line an assertion's, its row still no red (the expectation's amendment of 08:16).
- Decision 88's re-run of the red: the rows whose red was an exception made a value turned to `no red:`, each with its mutant; AP16 and AP4b's ids split by rule 15; decision 88's cases (K) and mutants added (the amendment of 09:02).
- At the green, for the mutants: AB1 to AB4 and AB10 keep a refusal in a value; AW3's stand-in names a name; K9 signs; the tests' helpers never raise; of the table's mutants, three left, one merged and two renamed, each with its reason (the amendment of 09:02); L4's `[raises]` and L5, P1b's, left for AP17 and AP4b, decision 84's note having changed their promise.
- The list: 668 to 747: 16 moved to the new code with the same mutation, 3 rewritten, 2 left, 59 of AF, 16 of decision 88, 4 of the instrument's fixes and 2 that `tools/no_red.py` asked for; 24 mutants declare their death (a refusal, an escaping error, a failed search), 18 of the old list and 6 of AF's, each from one trial of its own, 8 of them as a fall, `<class> at <path>` (notes-outputs, 26 and 35).

## What was not done, and why

- The close, by the owner's word while away: the code-review pass and the session's checker need an agent; the pin, the commit and the push wait for the owner; `tools/check_tests.py` and `tools/ci_steps.py` compare or clone a commit, so they run after the step's commit.

## The cost

The session's points and tokens are recorded at the next session's start (decision 55, its note of 2026-11-25); the owner's `/usage` at 08:46 gave the 5-hour window at 22% and the week at 28%.
