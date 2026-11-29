# AF2: the report

*Written on 2026-11-29, at 05:29, by `date`, at AF2's close, before its session's checker; AF2 ran in one session, from 2026-11-28 at 22:28 (its transcript's first timestamp). Each number cites [notes-outputs.txt](notes-outputs.txt) by its section, or [red.txt](red.txt).*

## Against the expectation, number by number

| What the expectation said | What happened | Source |
|---|---|---|
| step 0: AF's points and tokens | 7 points of the Max week (26% to 33%), 0 of the Fable week; 337,268,295 tokens raw, 102.52 dollars weighted (AF's report, its cost) | notes-outputs, 2 |
| step 0: the lost words of STATUS's line 31 | `git push`, brought back with its cause; of AF's 596 shell commands, the one with a live backtick (847 blocks with the transcript's copies) | notes-outputs, 5 |
| the opening questions | decisions 93 (the eight errors) and 94 (item 18's case, the owner's measure checked on the kit's pytest) | notes-outputs, 6 and 7 |
| the size, made again with every item but 10 (decision 92) | 908 to 1,831 lines (estimate), the ceiling 2,746; measured: 1,662 lines added outside `docs/` since `107b46d`, 149 deleted | notes-outputs, 8 and 41 |
| the cases, in the four axes | 84 rows: 46 red, 27 with no red, 11 unchanged; each with no red named by a mutant (the 72 of AF2's start, AU1 and AU2 of decision 95, and section N's ten) | notes-outputs, 42 |
| decision 86's 53 tests | ten in section G; of the other 43, three left at P7 with their replacements and ID16 became AI1 to AI3; 39 designed by one agent, each checked on the tree, 0 problems | notes-outputs, 11 to 13 |
| the red, before any code | 81 failed, each by `AssertionError`; the rows against the run: 36 red and 33 with no red as expected; then runs 2 to 8, each a case changed after the red, run again on the code before | red.txt, 1 to 4 |
| the green | the whole suite, 1,318 passed; at the acceptance, 1,320; after the block, 1,330 | notes-outputs, 14, 27 and 37 |
| the None-check | 3 tests a function giving None would pass (CU4, KG1, KG3), rewritten, then 0; after the block, 1 (BK7), rewritten, then 0 of 1,330 | notes-outputs, 15, 16, 34 and 37 |
| AF2's new and changed mutants by `--reasons` | a preview first, the tree having changed during it (135 of 141, six answered at their cause); then 143 of 143 at their own assertion or declared fall, the tree still | notes-outputs, 17 and 18 |
| decision 86's rule over AF2's range and AF's, and its one-time check over P7's and P6's | AF2 28 tests with no red, 37 mutants; AF 44 and 77; P7 70 and 77; P6 124 and 129, four tests with no mutant, all gone since; the union 306, 94 judged already, 212 run: 211, and `load-repeat-stops` rewritten, at its own assertion | notes-outputs, 19 to 21 |
| `tools/no_red.py` over AF2's range, on the final tree, after the block | 78 tests new or changed since `107b46d`, 28 with no red, 0 with no mutant; their 37 mutants, each at an assertion of its own case; the tree still | notes-outputs, 45 |
| `tools/counts.py --kit` | AF's close's lines: every planted case as expected and measured, the clean set 26 files with 0 hits in both branches | notes-outputs, 22 |
| `tools/check_tests.py` | 733 tests before; 795 after at the acceptance, 805 after the block; ID16 deleted, its replacement AI1 to AI3; five changed, each recorded | notes-outputs, 28 and 38 |
| `tools/ci_steps.py` | on `3f485a5` and on `70cc6a0`, with the runner's switches: 1,320 and 1,330 passed, `tools/ci.sh` passed | notes-outputs, 29 and 39 |
| the whole list, its "N of N" (decision 87) | the first, before the block: 886 of 886; the last, after it, on the final tree: 896 of 896, each killed by its case, the tree still | notes-outputs, 30 and 43 |

## What the cycle caught

- **The red caught three of my values,** each in a `no red:` or a `red:` row: AV11's date form (Git 2.54.0 writes a UTC date as `Z`, so the test reads Unix time), AM1's summary (`1 file`), and DB1, whose stand-in never reached the case of item 17 (`python -I` puts no script's folder on the path), rewritten on the generator child's own shape.
- **The green moved 18 older mutants and the block 9 more (notes-outputs, 46, by git),** each excerpt checked over the whole list by script and each rewritten to the same mutation; one more, `load-repeat-stops`, kept its excerpt and built `Invalid`'s old form, which the range's run found (its class then checked over the list: no other).
- **The `--reasons` preview** showed six mutants not at their case, each at its cause: AR1's two commits were one object; AI5b's commit mode listed a second identity the stripped name matched; the install cases had no configured identity, so `git var` failed where the leak needs it to fall back; G13's printing detector did not flush; and two mutants' texts.
- **The None-check** found three tests and, after the block, one more that a function giving None would pass, each rewritten (decision 28's class).
- **The owner's precisions** became decision 95 (one field of the author dropped by the hook, the very leak the kit blocks, gets its case) and shaped decision 96: BK6 and BK7 by the call's result, with no time's ceiling, the holder of the pipe ended in their own `finally`.
- **The kit's own pre-commit** refused the block's first commit: an output kept the identities' lines, and another a throwaway worktree's path with the account's user name, once more the kit caught the owner's data in this repository's records before a commit; the outbox copies were fixed, counts only printed.
- **My slips:** two times typed before the clock (`23:3x`, `00:13`), corrected by `date`; a sum typed before its script (`254 to 521`, the script's 316 to 633); a stray `$=0` in a shell line, which ran a shell that waited on input (nothing written); a record's header once through `printf`'s quotes (the same bytes rewritten by a quoted heredoc); a relative output path lost in a worktree; `push_close.sh`'s push mode, which `/bin/bash` 3.2 would have stopped before `git push` with an exit of 0, caught by the owner before the push, the same family as P7's dry run's unbound flag; a loop on `path`, which in zsh is the `PATH`, in a read-only comparison, run again in Python; and, in AF2's records, "baseline" for the unmutated run, a word the glossary keeps for gitleaks, found at the close and changed in the records, with the glossary's new term (the code's names to the cleanup before P9's freeze).

## What changed from the expectation, and why

Each amendment is in the expectation, with its time: four mutants of section G renamed or remade, each because its first form could not die at its case (the amendment of 00:42; decision 95); four cases changed after the red, each run again on the code before (00:42, 01:03); the 39's table and NR2's mutant made again on the green's code (`red-record-one-line`); the instrument's design (00:42: the door is the `except` whose `try` calls the observed function); and section N (decision 96), with BK6's and BK7's final form (04:04).

## AF2's close: the code-review pass and the block (decision 96)

The pass, once, at effort high, on AF2's code, the target the owner set (`src/`, `tests/`, `tools/` without its list, and `evaluation/`): one agent, Opus 5.5, 1.91 dollars, its context at its end 145,264 tokens, against 153,046 estimated for one agent (notes-outputs, 24 to 26); seven points, each checked against the code, all taken in one block with the two worktrees. Its red: 10 of 10 by `AssertionError` on `3f485a5`'s code (red.txt, 5); its green and, between it and the last whole list (decision 96, (3)), with the tree still: the whole suite, the None-check, the block's ten mutants and the nine it moved by `--reasons`, `tools/check_tests.py` and `tools/ci_steps.py` (notes-outputs, 31 to 39). The worktrees (decision 96, (2)): this session's designer's, clean, removed; P7's reviewer's refused, compared (its 38 staged files are `226dde6`'s blobs, its loose file P7's review's findings), then removed with `--force` on the owner's yes (notes-outputs, 40).

## AF2's close: the session's checker

*Added on 2026-11-29, at 16:50, by `date`.* One agent, Sonnet 5.5, effort high, read only in the repository, on the narrow brief of decision 34 ([briefs/session-af2-checker.md](../briefs/session-af2-checker.md)): one finding, low, and seven doubts ([skeptic/session-af2-checker.md](../skeptic/session-af2-checker.md)). S-01, that the expectation's amendment of 00:42 held text written after its time, checked by git and answered in the owner's wording; the first doubt, numbers of this report with no output behind them, the owner's `/usage` readings and a count of the prompt's, cut by the owner's answer (decision 80); the third, decision 86's designer's five commands with a sign of a write, answered by a script, 0 writes (notes-outputs, 51); the fifth, section N's skipped BK2, a line in section N. It wrote three files of its own reads in the session's scratch folder, against its brief, none in the repository (notes-outputs, 53).

## AF2's close: the pin, the proof and the push

*Added on 2026-11-29, at 17:19, by `date`.* The wheel of the pin before, `1233c9e`, kept; `3e9efdf`, the close's records' commit, pinned (notes-outputs, 56 and 57). The timing through the pinned Python: 8 measures within their limits, the history of 1,000 commits 38.422 s against 60 s, the machine on its battery, at 99% (notes-outputs, 58 and 59). The proof in a throwaway clone: 28 attempts, 28 as expected (60). The session checks with the new pin: all pass (61). The dry run through the kit's pre-push: clean, 7 commits, 73 files (62). Before the push, the owner caught that `push_close.sh`'s push mode would break on the Mac's `/bin/bash` 3.2: under `set -u`, its empty array of flags is an unbound variable, so `git push` would not run and the script would still exit 0, which its dry run, with one flag, could not show; the owner's three edits, tested on a copy against a fake `git`, give the script the owner's sha256, checked (63); the dry run again, clean (64); the push of 17:03, `107b46d..3e9efdf`, through the kit's pre-push alone, clean (65); and the CI on `3e9efdf`: both jobs, 3.13 and 3.15, 7 of 7 steps each, success (66).

## What was not done, and why

- `tools/no_red.py` was run over the four ranges by its own functions and one `--reasons` over their union (notes-outputs, 19), not four times whole: the same rule, one first check in place of four.

## The cost

The session's points and tokens are recorded at the next session's start (decision 55, its note of 2026-11-25). Its agents: the designer of decision 86's 39 mutants, Opus 5.5, high, 4.94 dollars against 2.39 to 2.46 estimated, its task's notice 305,452 tokens, 1.64 times its estimate's top, past its stop of 279,051, recorded with its why ([mutants-launch.txt](mutants-launch.txt)); the code-review pass, 1.91 dollars; the session's checker, Sonnet 5.5, high, 1.32 dollars against 1.42 to 1.46 estimated, its task's notice 202,207 tokens, 1.02 times its estimate's top ([checker-launch.txt](checker-launch.txt); notes-outputs, 49 and 53).
