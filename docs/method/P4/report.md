# P4: the secrets of 2.2

*The step's report, written on 2026-11-25, from 04:58, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6), and revised from 05:38, after the session's checker, the fix of its first doubt and the owner's class test. The expectation is [expectations/P4.md](../expectations/P4.md), written from 04:21, before any code, and committed before it, with the re-freeze, in the step's start commit (`d5198c6`), with its notes of 05:24 (the checker's first doubt) and of 05:29 (the owner's class test); the decisions taken at the step's start are 53 (the reserve agent's doubts of P4) and 54 (a hash the manual check reads as digits). The red runs are [refreeze.txt](refreeze.txt), with [red-refreeze.txt](red-refreeze.txt), [red.txt](red.txt) and, for the checker's doubt, [red-checker.txt](red-checker.txt); the acceptance is [acceptance.txt](acceptance.txt): its second run, on the final tree, and its third, of its section 11 and the kit on its own repository, are the ones this report cites. Each number below that comes from an output is a citation in [citations.json](citations.json), checked by `tools/citations.py`. P4 has the session's checker, not the blind reviewer ([../skeptic/session-p4-checker.md](../skeptic/session-p4-checker.md)).*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the re-freeze: FZ1, FZ2, FZ5 and FZ6 fail on the generator frozen at P1, FZ3 and FZ4 pass | 4 failed, 2 passed | [red-refreeze.txt](red-refreeze.txt) |
| P1's 185 cases build the same bytes | the same sha256 before and after, of their bytes and of their expected results | [refreeze.txt](refreeze.txt), 2 |
| the red run: the rules end at P0's guard, exit 4; the runner does not exist; the hook prints its "not yet"; `--kit` is unknown; the timing tool names the tests' detectors | 120 failed in `tests/test_rules.py`; `No module named 'evaluation.runner'`; in `tests/test_install.py` 7 failed and 4 passed; 3 failed of CT1, CT2 and T6; the tests of today 333 passed; and the five reasons, each its line | [red.txt](red.txt) |
| PF2, red first (the note of 05:24) | 1 failed; the reason, the file in review after 2 s, exit 3 | [red-checker.txt](red-checker.txt) |
| PF3 (the note of 05:29) on the rules of `fbecb83` | 1 failed, 5 passed: the run of underscores | [red-checker.txt](red-checker.txt), its PF3 section |
| the suite green | 476 passed | the second run, 1 |
| no test passes with every imported function returning `None` | 476 tests run, 0 still passing | 2 |
| the proof still passes | PASS | 3 |
| 78 new mutants, then 80 (the notes), each killed by its case, at an assertion of its own | 343 of 343; the 80 new, each at an assertion of its own case | 4 and 8 |
| the freeze holds, on the re-freeze | "frozen: 5 files; all match" | 5 |
| the new test functions and the 15 changed, none deleted | 235 tests before, 292 after; the 15 changed, the ones the expectation names; none deleted; exit 0 | 6 |
| 778 to 1,105 lines outside `docs/`, and about 10 and 20 more by the notes (estimates); ceiling 1,658 | 928 added, within the range and the ceiling | 7 and 12 |
| the kit on both sets: every planted case of its rules in a content or a path as expected; no finding of its types in the others; no clean hit | by rule and place, 10 of 10, 12 of 12, 16 of 16, 14 of 14 and 10 of 10; 129 others with 0; the clean set, 26 files, 0 hits | 13 |
| the limits, with the kit's rules: every one of the kit's files read clean, the installed hook within 1 s | the second run's commit of 1,000 files blocked (below); the third run: 10 files 0.172 s, 1,000 files 1.588 s, the trap 2.131 s in review, the hook 0.171 s, exit 0; 6 of 6 within | the third run, 11 |
| the kit on its own repository | clean: 206 files | the third run, 15 |
| the tool on this report: every citation `ok` | the tool's verdicts | [citations-check.txt](citations-check.txt) |

**The size, piece by piece** (by `git diff --numstat` against `8623160`, lines added, the second run's 12, summed by a script of the orchestrator's): the code, 281, against 243 to 370: `rules.py` 98 against 110 to 160, its five rules shorter than estimated, the fix changing one line; `cli.py` and `engine.py` 19 against 12 to 25; the re-freeze 29 against 22 to 35; `evaluation/runner.py` 69 against 65 to 95; `tools/counts.py` 54 against 30 to 45, by the report's lines of the misses, the crossings, the clean hits and the clean files in review; `tools/timing.py` 12 against 4 to 10, by its one list of detectors (below); the tests: `tests/test_rules.py` 348 against 260 to 360, with PF2 and PF3, `tests/test_runner.py` 49 against 70 to 110, `tests/test_install.py` 31 against 25 to 45, the other tests 55 against 30 to 50; the mutants' list 164 against 150 to 170. In all, 928, inside 778 to 1,105 and under the ceiling of 1,658; the whole over the code, 3.30.

**The cases and the tests:** the expectation's tables hold 55 new cases, by a script of them, 19 happy, 9 edge, 18 negative and 9 adversarial ([count-tables.txt](count-tables.txt)), and its notes two more, PF2 and PF3, both adversarial; the test functions went from 235 to 292 (the second run, 6) and the suite from 339 to 476 tests; 15 tests changed, each named in the expectation; H1 lost its pre-commit name, which H7 replaces.

**The session:** P4, from its expectation at 04:21 to this report at 04:58, and its revision from 05:38, by `date`; the start checks, the owner's five answers (decision 53), the AWS example's check, the re-freeze and decision 54 came from 03:51.

## The limits, measured

`tools/timing.py --python`, with the kit's rules and the tests' stall for the trap, by a pip-less venv whose `.pth` points at `src/`, the pinned installation's stand-in: a commit of 10 of the kit's files in 0.172 s and of 1,000 in 1.588 s, every file read clean; the trap in review in 2.131 s; the slowest search 0.022 s; and the installed pre-commit hook, which now runs the commit mode, in 0.171 s, exit 0 (the third run, 11). On 1,000 files the rules took 1.588 s, where the tests' detectors took 0.281 s at P3 (one run each), within the limit of 10 s. The pinned installation's own hook is timed after the pin, at the close ([pin.txt](pin.txt)).

## What the cycle caught

- **A rule of the kit's that stalled.** The session's checker, reading the code, doubted that the "your" marker ended on a run of underscores, since a word (`\w+`) and its separator both take one; it could not run it. Run, "your", 250 underscores and a letter did not end within 240 s ([passes-probe.txt](passes-probe.txt)): a password's or a URL's value of that shape would have stalled its search until the engine's limit sent the file to review, which blocks, so nothing passed, but the gate stopped for 2 s on a line. Fixed at its root, red first: the family's words are letters and digits, so a value splits one way, and 250,000 characters take 0.011 s. PF2 proves the case. **The owner closed the class:** PF3 runs every rule, whichever the kit has when it runs, on long hostile lines of six shapes, in every context a rule reads, each within the engine's limit, so that a new rule with the same defect, in P5 or P6, fails at its red; on the rules of `fbecb83` it fails on the run of underscores, and two mutants put the old marker back, one killed by PF2 and one by PF3.
- **The kit, on its own records.** The second acceptance's commit of 1,000 of the kit's files ended blocked: the expectation's note of 05:24, written by the orchestrator, gave PF2's case as a password key with a quoted literal, and in Markdown a quoted value counts (decision 53). The rule was right; the note was reworded, and the kit reads its own 206 files clean (the third run, 15).
- **A hash that the manual check read as a CNPJ.** The provisional hook refused the step's start commit: the re-freeze's new sha256 of `evaluation/planted.py` held a bare run of 14 digits, which the manual check counts as a CNPJ with no check digit; 1.034% of sha256 digests do, by a script. The second time of decision 41's family, put to the owner ([AGENTS.md](../../../AGENTS.md), 1.4): until P6 retires the check, such a hash changes by a wording of its file, each swap recorded, and only a hash that cannot change comes back (decision 54; [hash-swaps.txt](hash-swaps.txt)).
- **A line of the orchestrator's read as a password assignment.** The marker's loss printed "token" followed by a colon and a number of 8 characters; the manual check refused it; the line was reworded.
- **A number from the orchestrator's head.** Decision 53's first text put the token marker's loss at about once in a billion; the script gives at most 1.58 in 10 million, for the hexadecimal bodies ([marker-loss.txt](marker-loss.txt)); the decision was fixed before its commit.
- **Test sources that the kit and the manual check would refuse.** Read against both before the red run: a URL helper whose scheme stood right before its `://`; a host in a subdomain of `example.com`, which the manual check does not take as reserved; and a dictionary whose key and value were both a "your" marker followed by a colon. Each was rebuilt at run time, the scheme written apart.
- **Three of P3's mutants moved, and one more.** The place and the path added to two searches, and the hook's new indentation, left `path-not-scanned`, `path-name-by-name` and `hook-not-yet-blocks` with no excerpt; the fix of the marker moved `password-your-off`; a script that checks every excerpt to occur once found each before the whole list ran, and each was moved, the same mutation on the line as it is now.
- **Kills that would not have been at an assertion.** RN3 to RN6, as first written, expected the runner's error by `pytest.raises`; before any mutant ran, they compare what a helper returns, the result or the error's message.
- **A tool's mutant that could not die.** The timing tool named the kit's rules in its first line but ran its commit measures by a list of its own; the measures and the line now take one list, `DETECTORS`, and `timing-tests-detectors` dies at T6.
- **P0's guard, tested by a process with the kit's own rules.** `tests/test_cli.py`'s no-rule case ran `kit scan` as a process, which, from P4, has rules; it runs in process with an empty list, the same guard.
- **The checker's two findings** ([../skeptic/session-p4-checker.md](../skeptic/session-p4-checker.md)): decision 14's note of 04:26 held facts of 04:32, and STATUS.md cited a CI run with no output of P4 behind it; both taken, the second recorded at its root ([start-checks.txt](start-checks.txt)).

## What changed from the expectation, and why

- **The base of the check of deleted tests and of the size:** `8623160`, the commit before the step's start commit, so that the re-freeze's changed tests and lines show in the counts.
- **RN3 to RN6** compare a helper's return with the runner's result or the error's message, not `pytest.raises`; what they check is what the expectation says.
- **The timing tool** takes one list of detectors for every measure and for its first line.
- **The re-freeze's freeze file** is `b438224729b0effa62db80486bdd942d1759d4033da609df69092e27baac350e`, after decision 54's wording ([refreeze.txt](refreeze.txt)).
- **Decision 54** came after the expectation, at the start commit's refusal; **the "your" family's words** became letters and digits, and **PF2, PF3 and two mutants** came in, by the notes of 05:24 and 05:29.

## What was not done, and why

Nothing of the expectation was left out. What stays out stays as it said: the message, the tag's message and the identities (P6), the push mode (P7), the personal data (P5) and the private terms (P6); the forms that are not an assignment by `=` or `:`; a token outside the six vendors. To the list:

- **the README (P10):** a password written without quotes outside a configuration file or a shell script passes (decision 53, PLAN.md, 6); a comparison, an arrow and a typed annotation are not assignments; an unquoted configuration value of several words counts by its first word; a value read from a shell command, `$(...)`, passes as a read;
- **the pin and the installed hook's timing:** at the close, with the step's final commit (decision 48).

## The cost

The main session wrote the code and the records; no agent ran in the step. The session's checker (Sonnet 5.5, high) used 184,207 tokens, the context at its end, against 126,868 to 131,368 computed before its launch: 1.40 times the top, under the stop rule ([../skeptic/session-p4-checker.md](../skeptic/session-p4-checker.md)).
