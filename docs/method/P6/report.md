# P6: the identity check, the private terms and the message mode: the step's code, its blind reviewer and its fixes, before its swap

*The step's report, written on 2026-11-26, from 02:22, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P6.md](../expectations/P6.md), written from 00:06 and committed in `eaa199c` before any code, then revised after the owner's two checks of it, in `64fbe32` and `75cc3a1`, before any code was committed; the red run's test drafts, written before the owner asked to wait for the first check, were never run nor committed before `75cc3a1`, and followed it (the session notes). The decisions taken at the step's start are 61 to 67; the start's record is [start-checks.txt](start-checks.txt). The red run is [red.txt](red.txt); the acceptance, in three parts, [acceptance.txt](acceptance.txt); the new mutants, [mutants-new.txt](mutants-new.txt) and [mutants-new-reasons.txt](mutants-new-reasons.txt). Each number below that comes from an output is a citation in [citations.json](citations.json), checked by `tools/citations.py`. This report covers the step's code, committed under P5's pinned installation and the provisional hook; the blind reviewer (Fable 5.2, high: decision 61), its fixes, the dry run and the swap, from (1a) to (7), come at the next session, opened with a clean context, by the owner's call at about 01:53 (the 5-hour window at 11%).*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: the new and changed tests fail for the right reason; the tests of today pass | 110 failed, 767 passed; by reason, 69 `SystemExit: 2` (the flags `--terms` and `--no-private-terms` did not exist), 37 `AssertionError`, 3 `ImportError` and 1 `AttributeError` (modules and functions that did not exist); the tests of today and the changed fixtures of `test_commit.py`, `test_exceptions.py` and `test_personal.py` passed | [red.txt](red.txt) |
| the suite green | 877 passed, on the final tree | the acceptance, B5 |
| no test passes with every imported function returning None | 0 still passing, after HM1 and HM4 were tied to the kit's code (below); 2 at the first part | B1; A2 |
| the proof still passes | PASS | A3 |
| 56 new mutants, each killed at an assertion of its own case | 56 of 56 killed by their case; 56 of 56 at an assertion of their own case, after the identity tests' `run()` stopped letting an exception escape (below) | [mutants-new.txt](mutants-new.txt); [mutants-new-reasons.txt](mutants-new-reasons.txt) |
| the whole list, each in a copy of its own (decision 51) | 541 of 541 killed by their case; the ten moved ones and the two whose case changed, each at an assertion of its own case | B3; B4 |
| the freeze holds, with no re-freeze | "frozen: 5 files; all match" | A4 |
| the test functions grow, the changed ones named, none deleted | 403 before, 481 after; 15 changed, each named below with its item; none deleted | C2 |
| 1,165 to 1,983 lines outside `docs/`; ceiling 2,974 | 1,559 lines added: the code 507, the tests and the mutants' list 1,052; the whole over the code, 3.07 | C1; C3 |
| `tools/counts.py --kit`: every planted case of the places content, path, message, trailer, author and committer as expected, in both branches; the tag's places apart; 0 on the clean set | every line "n of n as expected", in each branch, the identity's trailer cases and the terms' message cases among them; the tag's places, 4, with no finding of the kit's types; the planted set's other cases, 5, the review's; the clean set, 26 files, 0 hits | A7 |
| the limits, with the terms' rule and a fake list of 25 terms | 7 measures, 7 within: a commit of 10 files in 0.334 s, of 1,000 in 4.516 s, the trap in review in 2.168 s, the installed hook in 0.326 s | A11 |
| the kit on its own repository, with `--no-private-terms` | clean: 250 files | A8 |
| the kit's e-mail rule alone on every tracked file | 0 hits | A9 |

**The cases and the tests:** the expectation's tables hold 91 cases, 21 happy, 34 edge, 30 negative and 6 adversarial (its own count line, by script); the test functions went from 403 to 481, the suite from 766 tests at P5's close to 877. **The 15 changed tests, each with its item:** `test_before_the_first_commit` (C5), `test_the_list_itself_is_searched` (X13), `test_the_commit_mode_reads_the_list_from_the_index` (X14) and `test_commit_reads_the_whole_csv` (HD10), by L, the identities list in the tests' repositories (decision 67, its first precision); `test_counts_with_the_kit` (CT1), by J, the new places, the review's five as the other cases and the tag's line; `test_timing_runs_the_kits_rules` (T6), by H, the detectors' line naming the terms; and nine of `tests/test_install.py`, by E, the commit-msg's mark out (decision 50) and the terms' off line on every hook's run: I9, I10, I11, I12, H1 (the pre-push only), H2, H3 and H5 (the pre-push's mark), and H7.

## What the cycle caught

- **The red run's first try stopped at the collection:** `tests/test_terms.py` imported the terms module at its top, so its one error hid every case; the import moved into PT25, the only test that needs it, and the second run gave each test its own reason.
- **A test of mine that could not fail its own way:** MS4 drew its value with a new generator for each character, all seeded alike, so the value was one character twelve times, a marker that passes as a read; one generator now, and MS4's quoted half blocks.
- **The runner's added list matched a path shown whole:** the runner adds the reader's default identities list to a case that brings none, and a `.env` file at a case's root is shown whole as `[env_file]`, which matched both files; the first run of `tools/counts.py --kit` stopped on it, by the runner's own refusal. A shown path is now matched among the case's own files alone, so a finding in the added list would stop the run, in view.
- **A slip of mine in the mutants' list:** the script that added the 56 wrote the whole list again in another layout, 3,787 lines of diff; the committed text was restored and the 56 appended in its own layout.
- **Two tests that passed with every function returning None:** HM1 and HM4 checked only the conftest's own work; each now also checks the kit's: the default list's path under the test's home, and no configuration read by the scan mode in the test's folder. Their mutants, `suite-home-kept` and `suite-cwd-kept`, still die at their assertions.
- **Three mutants that died by an exception, not at an assertion:** `git-error-traceback`, `git-missing-traceback` and `git-var-traceback` let a Git error escape the kit, which made the case fail as an error; the identity tests' `run()` now returns the escaping exception's class, so the three die at their cases' assertions.
- **Ten mutants that P6's code moved:** ten of P3 to P5 (in `cli.py`, `evaluation/runner.py`, `tools/counts.py`, `tools/timing.py` and `tools/mutants.py`), eight whose excerpt no longer occurred and two whose excerpt now occurs twice, found by the acceptance's check that every excerpt occurs once; each moved, the same mutation on the code as it is now, and each killed at an assertion of its own case.
- **PT9 could not kill its mutant:** a list's line of spaces and `#` read as a term would not be found in a file that did not hold it; PT9's file now holds the commented line's text, so `terms-comment-strict` dies.

## What changed from the expectation, and why

- **TP5** is P5's PW15 (GitHub Actions' expression), unchanged: no new test.
- **The runner's new tests** are named "RN1" and "RN2 of P6's expectation" in their comments, beside P4's RN1 to RN7 in the same file; RN3 is in `tests/test_counts.py`.
- **The lines the expectation left open:** the configuration's three errors (`not TOML`, `a key other than private_terms`, `private_terms can only be "required"`); a `--terms FILE` that is missing goes to review as "missing" (the expectation named only the required list's case); a message that is binary or whose search fails goes to review with a line of its own.
- **`tools/counts.py`** prints the tag's places' line only when a tag's case exists, so P5's CT2 and CT3 keep their lines.
- **The order of the commit mode's lines:** the files' findings, then the author's and the committer's.
- **The message mode** searches the message with the place `message`, which no rule counts as a configuration file, so an unquoted value never counts there (MS4).
- **HM1 and HM4** each gained an assertion on the kit's own code (above).
- **PLAN.md** gained, in this commit: the template's expression among 2.2's reads (decision 58); 2.9's line on P3's I10 set to what it proves, with EE1 to EE3; section 6's line for IX10's space before the `]` (decision 64, the owner's call); and section 8's line on `--author` and `--amend`, validated.

## The blind reviewer, the review tool and their fixes

*Written on 2026-11-26, from 19:58, by `date`. The review, its triage and what is done with each finding: [review.md](review.md); the owner's answers: decision 69; the fixes' cases, limits and mutants, written before their red and committed in `d3cc06d`: the expectation's note "The fixes". The red run: [red-fixes.txt](red-fixes.txt); the acceptance, in two parts: [acceptance-fixes.txt](acceptance-fixes.txt); the new and moved mutants: [mutants-fixes.txt](mutants-fixes.txt) and [mutants-fixes-reasons.txt](mutants-fixes-reasons.txt).*

| What the note said | What happened | The source |
|---|---|---|
| the red run: the new cases fail for the right reason; the class tests and the pins pass | 36 failed, 20 passed, each failure at its case's final assertion; the passing ones are PT27, RN5, RD4, the exceptions list with a byte order mark, three of the four files with CRLF and 13 of TB1's 18 shapes; PF7 took 9.92 s at 4n, a growth of 13.4, and PF8 grew 12.7 | [red-fixes.txt](red-fixes.txt) |
| the suite green | 934 passed, on the first part's tree and on the final one | A1; C2 |
| no test passes with every imported function returning None | 0 still passing, of 934 | A2 |
| the proof and the freeze hold | PASS; "frozen: 5 files; all match" | A3; A4 |
| 21 new mutants, each killed at an assertion of its own case | 29 of 30 at the first run, the 21 new and the 9 moved; `reader-crlf-kept` survived (below); after RD5, the 30 each at an assertion of its own case | [mutants-fixes.txt](mutants-fixes.txt); [mutants-fixes-reasons.txt](mutants-fixes-reasons.txt) |
| the whole list, each in a copy of its own | 560 of 562 killed by their case; two findings, below, fixed, then each killed at an assertion of its own case, with the four other mutants of the masked value's proof | B1; C1 |
| no test deleted | none: from `8fd557f`, 481 test functions to 505, none changed; from `f25cbc8`, 403 to 505, the 15 changed ones of the step's first commit; the masked value's proof's crash test, run apart and not by the suite, changed (below) | A5; C4 |
| the fixes, 490 to 730 lines (estimate); the step within its ceiling of 2,974 | the fixes, 698 lines added outside `docs/`; the step, 2,212, past its expectation's top of 1,983 by the reviewers' findings, within its ceiling | C5 |
| `tools/counts.py --kit` | every planted place as expected in both branches; the clean set, 0 hits | A7 |
| the kit on its own repository, with `--no-private-terms`; the e-mail rule alone | clean: 266 files; 0 hits | A8; A9 |
| the limits, with the terms' rule and a fake list of 25 terms | 7 of 7: a commit of 10 files in 0.379 s, of 1,000 in 4.653 s, the trap in review in 2.176 s, the installed hook in 0.351 s | A11 |
| PF7 and PF8 after the fix | PF7 0.41 s at 4n, a growth of 3.1; PF8 0.14 s, a growth of 2.1 (the session notes' probe, numbers only) | the session notes |

**What the whole list caught,** the known trap of [AGENTS.md](../../../AGENTS.md), 3.4: a new rule, the root handler, masked an old mutant's case. `pytest-long-tracebacks` survived: the masked value's proof made the kit crash through `main()`, with the content as a frame's argument, and the root handler now ends that crash with its fixed line and no traceback, so the door that `--tb=short` guards no longer opened there. The door still opens wherever a test or a tool calls a kit function outside `main()`; the proof's crash test now calls the kit's grouping directly, and the mutant dies again, with the other five mutants of the proof. And `identity-malformed-skipped`, whose excerpt still occurred once, as the start of the line the fix lengthened, no longer compiled; it moved to the whole line. Each of the two is killed at an assertion of its own case.

**What changed from the note:**
- **`reader-crlf-kept` survived its class test, RD2,** since every reader of today tolerates CRLF by its own rule: the terms list strips a term's spaces, `identities.identity()` drops a line's trailing carriage return, which the identities' exception needs on a content's text, outside the reader, and TOML and JSON by their grammars. The reader's conversion stays, by the owner's precision, for the next reader; RD5, the reader's own contract, a case added after the mutants' first run, now kills it at its assertion; and the terms list splits at the line feed alone, after the reader, so that the line ends have one rule.
- **`scan-lists-outside-try` became `scan-list-unnamed`:** the scan mode's reads name their own file, in `list_on_disk`; the mutant puts back the unnamed error, which the root handler then ends with its fixed line, so TB3 kills it.
- **Nine mutants of P2 to P6 moved,** each the same mutation on the code as it is now: `exception-any-path`, `exception-any-type`, `exception-any-excerpt` and `exception-content-only` (the exceptions' index), `terms-case-off` and `terms-literal-regex` (the search from every start), `identity-comments-strict` (the one function of the identities' lines), `identity-trailers-off` (the trailers and the unplaced count) and `config-after-search` (the exceptions' index in the check); each killed at an assertion of its own case.
- **The report's row of 877 passing,** above, cites the acceptance's tree; the step's commit differs from it in PLAN.md and in CF7's renamed variable, and the blind reviewer's own run of the step's tree gave 877 passed (its precision, not a finding).

## What was not done, and why

By the owner's call at about 01:53, the rest of P6 goes to the next session, opened with a clean context: the blind reviewer (Fable 5.2, high; its brief lists `src/privacy_kit/rules.py` and `tests/test_rules.py` whole and declares each file it read whole), its fixes, red first, and the step's commit (1) with them; the way back made ready, `pin.sh`'s `--wheel` and `--back` with their rehearsal; the dry run; the owner's ok; the swap from (2) to (7); the push's check's wrapper; and the close, with the new session's checks. Until then, every commit of this repository still goes through P5's pinned installation and the provisional hook, which this step's code does not change.

*At the fixes' commit (1), on 2026-11-26, in P6's second session:* the blind reviewer, the review tool's pass, the triage and the fixes are done (above). Still to come, in this session, by the expectation's order: the dry run (1a), the way back made ready (1b), the owner's ok (1c), the swap from (2) to (7), the push's check's wrapper and P6's close; this report is completed with them.

## The cost

The step ran no agent. The main session's tokens, by type, raw and weighted by price, are recorded at this session's close.

**After the acceptance, before the commit:** the provisional hook refused the step's first commit on one line of `tests/test_terms.py`, CF7's local variable named `token`, followed by `=` and a call, which the manual check reads as an assignment with a value; the kit's own rule counts no unquoted value in code, but the manual check is never bypassed: the variable was renamed `value`, and CF7, run again, passes (the session notes). No other line of the step's files matches that check's pattern, by a search with it.
