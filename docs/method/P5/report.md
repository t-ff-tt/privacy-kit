# P5: the personal data of 2.2, and the corpus measure

*The step's report, written on 2026-11-25, from 17:00, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P5.md](../expectations/P5.md), written from 15:29, before any code, and committed before it in the step's start commit (`02a06ea`), with its notes of 16:18 (the owner's five points, from an outside evaluation of the kit) and of 16:30 (the None-check's defect); the decisions taken at the step's start are 55 (the week's limit at 75 points) and 56 (the reserve agent's doubts of P5 and the corpus measure's unit), and during it 57 (the ruler "if it promises X, it delivers X") and 58 (a template's expression passes as a read, P6's first item). The red runs are [red.txt](red.txt), [red-note.txt](red-note.txt) and [red-nc1.txt](red-nc1.txt); the acceptance is [acceptance.txt](acceptance.txt), its first part's second run and its second part. Each number below that comes from an output is a citation in [citations.json](citations.json), checked by `tools/citations.py`. P5 has the blind reviewer, launched at the next session's start with the session's checker, after the owner's `/usage` (the owner, at 16:52: with the window near 75% after the commit, a reviewer and its fixes would likely pass 90%).*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: the cases that must block fail on clean output; the branch's, the check digits' and BR1 at the missing module; PF4 at `rules.build`; DN1 past its limit; RN7, CT1 to CT3 and T1 to T7 fail; the measure's cases at `invalid choice`; the tests of today pass | in `tests/test_personal.py`, 112 failed, 86 passed; by reason, 107 `AssertionError`, 47 `No module named 'privacy_kit.personal'`, 12 `has no attribute 'build'`, 1 `unexpected keyword argument 'word_required'`; DN1 failed in 6.40 s; the measure's 9 cases refused as `invalid choice: 'measure'`; the tests of today, 468 passed | [red.txt](red.txt) |
| the note of 16:18's red | 7 failed, 27 passed: SC1, PK9, PK10, two forms of PW15, SB1 and SB2; PF5 passes, as a guard | [red-note.txt](red-note.txt) |
| NC1, red first (the note of 16:30) | 1 failed | [red-nc1.txt](red-nc1.txt) |
| the suite green | 737 passed | the acceptance, 1 |
| no test passes with every imported function returning None | 188 functions rewritten; 731 tests run; 0 still passing | 2 |
| the proof still passes | PASS | 3 |
| 124 new mutants, then 8 by the note of 16:18, each killed by its case | 134 new (124, 8 and the two of the acceptance's fixes), 477 in all: 477 killed by their case; the 134 new, each at an assertion of its own case | 4 and 8 |
| the freeze holds, with no re-freeze | "frozen: 5 files; all match" | 5 |
| the test functions grow, the changed ones named, none deleted | 292 tests before, 397 after; 8 changed; none deleted; exit 0 | 6 |
| 1,218 to 1,734 lines outside `docs/`, and 1,368 to 1,964 with the note of 16:18 (estimates); ceiling 2,601 | 1,742 added, within the note's range and the ceiling | 7 and 12 |
| the kit on both sets, in both branches: every planted case of its rules in a content or a path as expected; no finding of its types in the others; no clean hit | every line "n of n as expected", in each branch; the planted set's other cases, 43, with 0; the clean set, 26 files, 0 hits, in each branch | 13 |
| the limits, with P5's rules and the dense file | 7 measures, 7 within | 11 |
| the kit on its own repository | clean: 219 files | 15 |
| the kit's e-mail rule alone, on every file the repository tracks | 0 hits | 16 |
| the corpus measure, once, its branch | the branch without the word | [corpus-measure.txt](corpus-measure.txt) |
| the tool on this report: every citation `ok` | the tool's verdicts | [citations-check.txt](citations-check.txt) |

**The size, piece by piece** (by `git diff --cached --numstat` against `02a06ea`, lines added, the acceptance's first part, 12): the code, 513, against 328 to 494: `personal.py` 263 against 190 to 260; `rules.py` 38 against 3 to 8, by the private key's block and the Actions' read of the note of 16:18; `cli.py` 10 against 0 to 4, by the scan's relative path; `findings.py` 8 against 4 to 8; `evaluation/runner.py` 8 against 6 to 14; `tools/counts.py` 28 against 25 to 45; `tools/corpus.py` 134 against 80 to 120, by the secrets' baseline and the walk the two actions share; `tools/timing.py` 24 against 20 to 35; the tests: `tests/test_personal.py` 659 against 520 to 720, `tests/test_rules.py` and `tests/test_cli.py` 86 against 20 to 35, by PF5, PW15, PW16, PK9, PK10, SC1 and DN1, `tests/test_corpus.py` 139 against 90 to 140, `tests/test_counts.py` 26, `tests/test_timing.py` 22, `tests/test_runner.py` 6; outside the pieces, NC1's 9 lines in `tests/test_tools.py` and the None-check's 2; the mutants' list 280 against 220 to 260. In all, 1,742, past the expectation's first top, 1,734, by 8, within its note's 1,368 to 1,964 and under the ceiling of 2,601; the whole over the code, 3.40.

**The cases and the tests:** the expectation's tables hold 94 new cases, by a script of them, 32 happy, 33 edge, 23 negative and 6 adversarial ([count-tables.txt](count-tables.txt)); its note of 16:18 adds nine (SC1, PF5, PW15, PW16, PK9, PK10, SB1, SB2 and CM10), its note of 16:30 one (NC1), and the acceptance one more (CM11, below); the test functions went from 292 to 397 (the acceptance, 6), the suite from 476 tests to 737; 8 tests changed: the 7 the expectation names (CT1, T1 to T6) and CT2, which it did not name, whose lines now name their branch; none deleted.

## The corpus measure, once

The run that counts is the first and the only one with a verdict: `tools/corpus.py measure`, on the real corpus, from 15:56 by `date` ([corpus-measure.txt](corpus-measure.txt)). Before it, the measure ran only on stand-in corpora: the tests' (1,000 files) and one probe of the orchestrator's on a stand-in in a temporary folder (999 files read). That probe, first written with no `__main__` guard, made the engine's spawned child import the probe again, child after child, until it was stopped; it read only its stand-in, nothing was left running, and its two temporary folders were removed by their exact paths (the session notes).

- 15,734 files read, 534 in review (49 over 1 MiB, 485 binary); **0 files with a bare-digit finding**, so **the branch without the word**; the branch with the word would give 0; the forms with `55` glued, 0, so no stop. Beside it: a formatted CPF in 1 file (2 findings), an e-mail in 162 files (519), a home path in 78 files (333).
- `personal.WORD_REQUIRED` stays `False`, and BR1 ties the kit's shipped rules to that verdict line.
- The secrets' baseline, once, from 16:26 ([corpus-secrets.txt](corpus-secrets.txt)), with no limit and no verdict, since a limit decided from a number seen would tune the rule to it: the password assignment in 540 files (2,015 findings), a URL with credentials in 106 (223), a token in 15 (43), a private key in 13 (17), a `.env` file in 1. How to look at those alarms without biasing the next measure is the owner's question, before it (PLAN.md, 3).

## The limits, measured

`tools/timing.py --python`, with the kit's rules, P5's included, by a pip-less venv whose `.pth` points at `src/`, the pinned installation's stand-in: a commit of 10 of the kit's files in 0.238 s and of 1,000 in 3.243 s, every file read clean; the trap in review in 2.136 s; the slowest search 0.052 s; the dense file, just under 1 MiB, blocked with 17,000 findings in 0.566 s, not in review; and the installed pre-commit hook in 0.233 s, exit 0 (the acceptance, 11). On 1,000 files the rules took 3.243 s, where P4's took 1.588 s (one run each), within the limit of 10 s. The pinned installation's own hook is timed after the pin, at the close.

## What the cycle caught

- **The None-check passed with nothing checked.** With every function returning None, `rules.build()` returns None, so `tools/timing.py`, which builds `(*RULES, STALL)` at its import, fails at the collection, and pytest stopped the whole run there; the tool counted that one error as a test run and exited 0. Fixed at its root, red first (NC1, [red-nc1.txt](red-nc1.txt)): the run goes on past a collection error, which counts as an error, never a pass; its mutant takes the flag out. Run again, it named two tests of P5's that passed with every function returning None, KA4 and BR1, which compared a constant with a written value ([none-check-first-fixed-run.txt](none-check-first-fixed-run.txt)); both now go through the code (the phone rule over the 100 two-digit numbers; the kit's shipped rules). Since P5, `tests/test_timing.py`'s 7 tests are an error under the rewrite, not checked one by one ([none-check-coverage.txt](none-check-coverage.txt)); a line of PLAN.md, 3 sends the fix to P6.
- **Four new mutants that lived.** The first run of the new mutants gave 122 of 126 ([mutants-first-run.txt](mutants-first-run.txt)): HD2 and HD3 put the word in a cell that the wrong split kept whole; PH2's E.164 form was also taken by the rule of `55` glued, and its `+55 (DD)` form by `(DD)` alone. Each case was sharpened so that only the rule it names takes it, and the four die.
- **Guards that hid each other.** CA3's lowercase letter kept the check digits of its capital, so a rule that allowed lowercase still refused it by arithmetic; EM4's `localhost` passes both as a reserved top-level and as a dotless domain; the CNPJ's shape was checked twice, by the pattern and by the check digits' function. The cases were sharpened (the digits computed over the lowercase letter; a dotless domain that is not reserved), and the second shape check left.
- **Two quadratic trims of mine.** The private key's block, with no footer, first ended by a `+$` pattern over its body's trailing breaks, quadratic on a long run of spaces, then by a loop that copied the body at each trailing `\n` escape; it is now one walk back, in linear time, and PF5 holds a key's header among its contexts, at the engine's size.
- **Mutants the code's changes broke unseen.** Twelve excerpts no longer occurred once: three since P5's first edits (the grouping by line, the counts' lines) and nine from the later changes; each moved, the same mutation on the code as it is now, all killed by their cases ([mutants-moved.txt](mutants-moved.txt)). The acceptance checks every excerpt once.
- **A refusal with no test.** The measure's refusal of a folder by the blind reserve (decision 39) came with the tool's refactor and had no case: CM11, with a home of the test's own, and its mutant.
- **The kit, on its own records.** At the step's start the manual check refused four lines of the orchestrator's: home folders written with a placeholder in lowercase, in capitals and with a doubled backslash, and a URL's user and password written out; each was reworded by script before the start commit.
- **The kit's own pre-commit, on this step's records.** The step's first commit was refused by the pinned installation, still P4's rules, which do not know GitHub Actions' expression: PW15's row in the expectation's note and two test ids in [red-note.txt](red-note.txt) wrote a password key before the expression between quotes. The row was reworded, the two ids masked in the recorded run, with a line saying so, and PW15's forms given ids of their own.
- **A test's name, refused by the manual check.** Before the step's commit, the manual check read SB2's local variable `secret`, followed by `=` and a call, as an assignment with a value; the kit's own rule counts no unquoted value in code, but the manual check is never bypassed: the variable was renamed after the acceptance, and SB1 and SB2, run again, pass (the session notes).

## What changed from the expectation, and why

- **DN1** times the grouping function alone, against 1 s, not `kit scan` against 3 s: an end-to-end time would be tight on a slower CI, and the defect lives in that function.
- **EM8** names the address as a folder (`d/[email]/x.txt`): an address followed by `.txt` takes it as one more label of its domain.
- **HD7 and HD9** were built so that their mutants die: a tie of separators whose wrong split puts the value under a cell without the word; a cell that holds the word 46 characters before the value.
- **`alnum-value-int`** became `alnum-value-base36`, since a mutant must fail at an assertion, not raise; **`bare-two-findings`** became `bare-one-label`, since two spans on one line are one finding anyway.
- **PF4** fails at its red by `rules.build`, which did not exist, not "passes"; PF3 is the class test on P4's rules alone.
- **`secrets-path-off`** became `secrets-rule-dropped`, since the path's search is shared with the measure, whose `measure-path-off` already takes it; **`measure-by-the-reserve`** and **`none-check-stops-at-collection`** came in with CM11 and NC1.
- **The tool's refactor:** `measure` and `secrets` share one walk of the corpus's files; the recorded measure ran on the code before it, and its cases, CM1 to CM11, give the same lines after it.

## What was not done, and why

Nothing of the expectation was left out. What stays out stays as it said: the message, the tag's message and the identities (P6), the push mode (P7). The reviewer and the close: the next session, by the owner's call at 16:52. To the list:

- **P6:** a template's expression (decision 58), first; `tools/timing.py`'s detectors built in a function; the outside evaluation's items of P6 (PLAN.md, 3);
- **the README (P10):** a value glued to a letter or to `_`; a word in the plural; a CSV cell with a line break inside; a phone with dots or a trunk prefix; the 12-digit form with no `9` after the DDD; the 14 bare digits of a date and time with no `cnpj` near; a CPF in a partial format; the claims about third parties, checked (decision 56, its note of 2026-11-25).

## The cost

The main session wrote the code and the records; no agent ran in the step. The blind reviewer and the session's checker run at the next session's start, each estimated before its launch.
