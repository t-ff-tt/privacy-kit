# P9: the report

*Written on 2026-12-01, at P9's close, before its session's checker; no time is typed in it (decision 110), the commits holding theirs. P9 ran in two sessions: its first, on 2026-11-30, from the opening block to the review's fixes (`f0bc44a` to `5aca5c9`); its second, on 2026-12-01, from the hostile rehearsal's preview to the single run and this close (`4602089` to `40cbbfb` and the close's commit). Each number cites [notes-outputs.txt](notes-outputs.txt) by its section, or [red.txt](red.txt).*

## The result

What was measured: the code of `40cbbfb`, the measured kit's sha256 `3be84f67da477f8d0f379ccf5ed1eb263d99f7ca37a247c7f02d24273c35f082` (P8's tables' own) and the harness's `6e15165bbeefd0bd11d956e77660848cde0d020742a08c8a660805ce8d48f658`, the freeze's two (93); `40cbbfb` changed `tests/` and `docs/` alone after the freeze, neither sha256 reading them (114).

**The frozen reserve's 372 cases, measured once, blind, on this Mac, at `40cbbfb`: 372 measured, 372 as expected, 0 divergences, 0 not measured, at the read or at the run; PLAN.md, 4.4's contract, a case that both blocks and goes to review, 0** (114 and 115). By type, from the run's counts alone (125):

| Type | Measured of total | As expected | Must block | Must pass | Near miss | Review | Divergences | Not measured |
|---|---|---|---|---|---|---|---|---|
| `bare_11_digits` | 28 of 28 | 28 | 15 of 15 | 5 of 5 | 8 of 8 |  | 0 | 0 |
| `cnpj_alphanumeric` | 26 of 26 | 26 | 15 of 15 | 5 of 5 | 6 of 6 |  | 0 | 0 |
| `cnpj_numeric` | 28 of 28 | 28 | 15 of 15 | 5 of 5 | 8 of 8 |  | 0 | 0 |
| `cpf` | 25 of 25 | 25 | 13 of 13 | 5 of 5 | 7 of 7 |  | 0 | 0 |
| `email` | 26 of 26 | 26 | 13 of 13 | 6 of 6 | 7 of 7 |  | 0 | 0 |
| `env_file` | 23 of 23 | 23 | 11 of 11 | 5 of 5 | 7 of 7 |  | 0 | 0 |
| `home_path` | 24 of 24 | 24 | 12 of 12 | 5 of 5 | 7 of 7 |  | 0 | 0 |
| `identity` | 23 of 23 | 23 | 11 of 11 | 5 of 5 | 7 of 7 |  | 0 | 0 |
| `password_assignment` | 30 of 30 | 30 | 13 of 13 | 6 of 6 | 11 of 11 |  | 0 | 0 |
| `phone` | 26 of 26 | 26 | 12 of 12 | 5 of 5 | 9 of 9 |  | 0 | 0 |
| `private_key` | 23 of 23 | 23 | 11 of 11 | 6 of 6 | 6 of 6 |  | 0 | 0 |
| `private_term` | 23 of 23 | 23 | 12 of 12 | 5 of 5 | 6 of 6 |  | 0 | 0 |
| `review` | 9 of 9 | 9 |  |  | 3 of 3 | 6 of 6 | 0 | 0 |
| `token` | 34 of 34 | 34 | 16 of 16 | 5 of 5 | 13 of 13 |  | 0 | 0 |
| `url_credentials` | 24 of 24 | 24 | 12 of 12 | 5 of 5 | 7 of 7 |  | 0 | 0 |
| all | 372 of 372 | 372 |  |  |  |  | 0 | 0 |

| The secrets' must-block cases gitleaks read | Read | The kit | gitleaks | Both together |
|---|---|---|---|---|
| `password_assignment` | 11 | 11 | 0 | 11 |
| `private_key` | 9 | 9 | 9 | 9 |
| `token` | 14 | 14 | 11 | 14 |
| `url_credentials` | 10 | 10 | 0 | 10 |

The count works in both directions: after the result, apart from it and not as a rehearsal, three fabricated cases, two of them with their expected result swapped on purpose, ran through a copy of the day script with the proof's target alone added, on the frozen harness, the reserve untouched and the run's own result folder untouched by its sha256: a clean file expected to block came out `block -> pass` in the must-block row, a token expected to pass came out `pass -> block` in the must-pass row, and the third as expected (116 to 120). So the 0 is not a count that cannot see a divergence. The run's own `counts.json` holds the reserve generator's seed as an integer; it stays outside the repository with the run's folder, and the records give its form alone (115).

What stays out of this number: cases outside the reserve's families (PLAN.md, 4.1: each type of 2.2, the identity check and the private terms, at least 10 cases that must block, 5 that must pass and 5 near misses each, and the review cases); the whole-repository mode, which the reserve does not hold (PLAN.md, 4.1); and another disk or another system in the blind measure: the reserve ran on this Mac's disk alone, and the CI's Linux ran the tests, never the reserve. gitleaks' side is a comparison on the secrets' content rules, not a score of gitleaks: on these cases its default rules caught none of the password assignments nor of the URLs' credentials it read.

## Against the expectation, number by number

| What the expectation said | What happened | Source |
|---|---|---|
| step 0, both sessions | the session checks, the credential (the login counted in the text, 0), the CI's last run green, Claude Code 2.1.332 and then 2.1.333, its entry read | notes-outputs, 1 to 4 and 46 to 49 |
| decision 78, (b)'s listing | 67 tests of P0 to P5 with no proved red and no mutant (the gate 41, the measure 10, the tools 16); 2.00 lines and 3.13 s a mutant; decision 113: named, no mutant before v1.0 | notes-outputs, 5 and 6 |
| the size, an estimate before any code | 1,109 to 1,751 lines and 34 mutants, then 1,111 to 1,753 with the 35th; the ceiling 2,626 (decision 120) | notes-outputs, 8 to 10 |
| C, a change with no red, pinned | the six mutants 6 of 6 at their own case before and after; 15 swaps in 5 files | notes-outputs, 11 to 13 |
| the red, before any code | on `08b86ce`: 79 failed, 6 passed; VL10 first by an `AttributeError`, run again alone by an `AssertionError`; VL6's key built at run time after the kit's own pre-commit refused its literal; then each test changed at the green and the acceptance, red again on the code before, each by an `AssertionError` | red.txt, 1 to 6 |
| the green | the whole suite 1,473 passed and AX1 failed (its count by glob), then 1,474; the None-check 348 functions, 0 of 1,474 still passing | notes-outputs, 14, 15 and 22 |
| the acceptance | `tools/no_red.py` first stopped (EX4 and IS1 failing in the observed copy), then 47 tests new or changed, 4 with no red, 0 with no mutant; P9's 37 new and 5 rewritten mutants 40 of 42 at their case, then BL5 and BL6's two 2 of 2; `tools/check_tests.py` 864 to 906, BK8 and UB3 renamed as C records; the size 1,572 lines, 30 files; `tools/ci_steps.py` on `3b2a069` | notes-outputs, 16 to 22 |
| the review (decisions 116 and 117) | three blind reviewers, 40 findings, 12 blocking; their 40 citations ok; 689,379 tokens, 21.22 dollars, 1.99 times their line; the check of each finding, 40 verdicts, 12 blocks, 59 of 59 citations, 2.92 dollars; the review tool's five; the answers in [review.md](review.md) | notes-outputs, 23 to 30 |
| the review's fixes (decision 121) | their red against the table: 47 rows, 40 written red; GS11 and LA14, written red, passed on the code before, their rows' red wrong, each a test with no red proved by its mutant; 41 test functions failed, pytest's 49 failures by parametrization (notes-outputs, 138), 3 outside the red rows (red.txt, 7 to 12); 53 new mutants and 7 rewrites; 1,023 excerpts each once; the size 1,065 lines, P9 at 2,504, 122 left; 1,532 passed; the None-check 0 of 1,532; `tools/no_red.py` 91, 8, 0; the 60 mutants 60 of 60 at their case; `tools/check_tests.py` and the CI's steps on `ef568e5` | notes-outputs, 31 to 43 |
| the hostile rehearsal's preview (decision 126) | 15 cases against the table written before its launch: 0 findings; 4 not measured at the read, every measured case as expected, the contract 1; then decision 127 | notes-outputs, 50 to 54 |
| C-14 before the whole list | its four cases and the excerpts the same before and after | notes-outputs, 55 and 56 |
| the freeze's checks | `tools/check_tests.py` in 13 chained pairs: 8 deleted, 0 weakened, 0 new skips, 86 changed; the one deletion its step's records do not name, P1b's, replaced at AF by AP4b, one assertion each; the 19 doubts of 4.4 answered; no "nothing checked yet"; decision 119's search | notes-outputs, 57 to 61 |
| the whole list, once, on the final tree (decision 98) | on `b003e32`, 1,022 of 1,023 killed by their case and 1 error, `reserve-side-writes-unreadable`, moved by the review's fix of R4; rewritten on today's code, 1 of 1 at its case alone (decision 112's precedent); 51.5 minutes | notes-outputs, 62 to 65 |
| the two sha256 at the freeze | the kit's `3be84f67...`, so P8's tables hold; the harness's `199fdf5a...` | notes-outputs, 66 |
| the independent pre-mortem (decision 126) | three read-only agents on Fable 5.2 and a checker on Opus 5.5: 33 findings, 3 blocking after the check; the agents' 33 citations and the checker's 58, each ok; 32.91 dollars, 1.29 times the estimate's top; PM-H-01 proved with the real binary | notes-outputs, 67 to 77 |
| decision 128, the owner's revision | H-01 alone in code, by a read-back in `reserve_measured`; its red (red.txt, 13 and 14); the mutants on changed lines, 2, each at its case alone; 1,535 passed; the None-check 0; `tools/no_red.py` 93, 8, 0; `tools/check_tests.py` 950 to 952 | notes-outputs, 84 to 90 |
| decision 98's last whole list | on `bf389ae`, 1,025 of 1,025 killed by their case, 51.9 minutes; the harness's sha256 `6e15165b...` by the read-back, the kit's unchanged | notes-outputs, 91 to 93 |
| the rehearsals (decision 126) | diagnostic, before the fixes: planted 0 findings once its "no needle" line was read against the planted table, hostile 0; official, on `548e8f5`, by the day script: gitleaks' canary and decision 114's proof, the planted set 0 findings in 78 s, the hostile 0 findings in 7 s; the live count rehearsed, 0, 1, 0 | notes-outputs, 72, 78 to 83 and 94 to 100 |
| the push before the run (decision 130) | the CI's steps in a clone, 1,535 passed; the dry run and the push, `aabba3a..548e8f5`, 27 commits | notes-outputs, 101 to 103 |
| the CI of `548e8f5` | red: GS12 in both orders and GS13 failed on Linux, 3 failed and 1,532 passed in each job; the tests measure the disk since (decision 98, its note); `40cbbfb`'s CI green, 1,535 passed in each job | notes-outputs, 104 to 113 |
| the single run (decision 84) | above; 143 s; the reserve's 27 sha256 before the probes, after them and after the run; the tree still | notes-outputs, 114 and 115 |
| the size at the close | P9 whole, 2,566 lines added outside `docs/`, 32 files, within decision 120's ceiling of 2,626, 60 left; no cut | notes-outputs, 121 |

## What the cycle caught

- **The review** (decision 121): 12 findings that blocked by their piece's model, in nine roots, among them a relative result folder that would spend the single run's try with no result (H-01, I-01) and gitleaks' side failing whole on one case's exception (H-02); each fixed red first, with its mutant, before the freeze. Its findings and answers: [review.md](review.md).
- **The whole list** found one mutant the review's fix had moved, its excerpt still occurring once, so decision 112's check could not see it; the owner's root since: before every whole list, each mutant whose excerpt falls on a line changed since its last verdict runs alone by `--reasons` (decision 98, its note).
- **The independent pre-mortem** found PM-H-01: on a disk that ignores case or Unicode's normalization, two folders of one case are written into one, with no error, and gitleaks' whole side then failed; proved with the real binary before any answer (75); fixed by reading back what stayed on the disk (decision 128).
  - **Note of 2026-12-02, no time typed (P10's outside reading, its second round):** the real binary proved the case form alone, two folders that differ only in case (75); the normalization form was proved by the tests' fake gitleaks, GS13 (`tests/test_p9_gitleaks.py`; decision 128). The same holds for this report's table row on the independent pre-mortem, "PM-H-01 proved with the real binary"; decision 127 carries the same note.
- **The CI on Linux** caught two tests that supposed this Mac's disk: GS12 and GS13 expected the merge that APFS makes and ext4 does not (104). The code was right on both disks; the tests measure the disk at the test since, and their Linux branch ran first on a case-sensitive APFS image on this Mac, then on the CI (107, 112 and 113). **The lesson** (the owner): the acceptance's clone of the CI runs on this Mac's APFS and does not replace GitHub's CI, which runs on Linux; a test that depends on the disk measures the disk at the test, instead of supposing it.
- **The divergence proof** showed that the run's 0 divergences is a count that sees a divergence in both directions (116 to 120).
- **My slips:** the day script's first `pgrep` rehearsal proved nothing, its child having replaced itself (94); the dry run's output named by a relative path landed in the repository's root for about a minute, the push script changing folder first, and moved out; the CI's wait script, run outside a repository, read `gh`'s failure as "no run yet" and waited its whole limit for a run that had ended green, fixed so that the failure stops it; the divergence proof's first checker read one of the token rule's two rows and said NO where the counts were as expected, fixed with the same expected and nothing loosened (118 to 120); and, at the session checker's block, I read C-15's problem alone and took the review tool's T1 for new, where C-15's case and fix already held it, as the owner read them (decision 121, its note).

## What changed from the expectation, and why

Each amendment of [P9's expectation](../expectations/P9.md) says its phase, with no time typed (decision 107): at the green and the acceptance, the one criterion and one cleaning of gitleaks' side, B's five rewrites and the observed copy's roots; at the review, the fixes' cases and mutants before their red; at P9's second session, the hostile preview's table before its launch, the pre-mortem's fixes and the owner's revision (H-01 alone; PF1 to PF4 deleted, their red kept), the freeze again, and the disk-aware GS12 and GS13 after the CI of `548e8f5`.

## P9's close

Nothing of the close changes the measured bytes: it touches `docs/` alone (the owner's precision). The size, P9 whole, 2,566 lines added outside `docs/`, within decision 120's ceiling, so no cut (notes-outputs, 121). The eight agents' worktrees, counted before their removal: their 45 untracked files copied to the session notes first; the three reviewers' and the three pre-mortem agents' findings lists equal whole to their committed returns; the pre-mortem checker's file one field of one verdict longer, a draft before its final message; then removed, the main worktree alone left (122 to 124). The outbox brought, its sections before the second session's unchanged, and the run's own result folder kept out: only the outputs the notes' mask passed come in. C-13's line of the glossary reworded (decision 121). The projection of P10 with P9 measured: 1.0 to 4.5 sessions, 1 of its 4 readings past 2026-12-05 (126). The mechanical checks: the changed records' links and cited decisions, each new mutant named, each case defined, 0 problems; the phrase detector's 11 sentences read, one citation added; no clock time typed; no amendment with a time (127 to 131). The kit's pre-commit refused the close's first commit: the identities list's lines, put whole into three copies of the CI's steps of the second session, 12 e-mails, left out of the copies ([own-data-refusals.md](../own-data-refusals.md)); the family's fourth time, so its root, by the owner: the session notes' copy into the outbox leaves those lines out and writes every other e-mail as a mark by itself, rehearsed on a fabricated output, the kit's gate still the last (133).

The session's checker, on decision 34's narrow brief over both of P9's sessions, its return naming no term (decision 98): Sonnet 5.5 at effort high, read only, at `4f2267b`, 281,618 tokens, 0.99 times its estimate's top, 2.23 dollars, its 40 minutes a stop by a command that woke the session and its tokens an alert read after it (decision 125; notes-outputs, 134 and 135). Three findings and eight doubts, each checked against its source: two counts of decision 121's why and two of decisions 123 and 124's with no output behind them, made again by script (136 and 137), each answered by a dated note; decision 114's needle, a note; and three lines of this report and one of STATUS ([skeptic/session-p9-checker.md](../skeptic/session-p9-checker.md)).

The pin, the proof and the push, after the close's commit, `bfd5de2`: the wheel of the pin before, `8b8aeb1`, kept; `bfd5de2` pinned, P9 having changed no `src/` (notes-outputs, 141 and 142). The timing through the pinned Python, plugged in: 8 measures within their limits, the history of 1,000 commits 41.631 s against 60 s (143). The proof in a throwaway clone: 28 attempts, 28 as expected (144). The session checks with the new pin: all pass (145). The dry run by `push_close.sh`, its sha256 decision 97's, checked before it ran, through the kit's pre-push alone: clean, 2 commits, 12 distinct files, all in `docs/` (146); the push, with the owner's ok, `40cbbfb..bfd5de2`, "push exit 0" (147); and the CI on `bfd5de2`, followed from the repository's folder: both jobs, 3.13 and 3.15, 7 of 7 steps each (148). These records went into a second commit of `docs/` alone, whose push and CI P10's opening records.

## What was not done, and why

- PM-F-01 and PM-F-04, accepted in writing: decision 104's residual as it is, a bracket with no shape fitting across folders, the kit's number for `env_file` a floor; P10's README says both (decision 128, its note; decision 104, its note).
- The runner's fixes for the pre-mortem (PF1 to PF4): left, by the owner's revision, so that P8's tables hold and decision 120's ceiling stays (decision 128, its note).
- C-13, the glossary's line on the unmutated run: at this close, in `docs/` (decision 121).

## The cost

P9's first session, recorded at the second's opening (decision 63): 8 points of the week for all models and 8 of the Fable week; its main transcript 228,946,118 tokens raw, 68.82 dollars weighted; its four agents 24.14 dollars; together 92.96 dollars (notes-outputs, 44 and 45). P9's second session: the independent pre-mortem's four agents 32.91 dollars (77); the session's own transcript is measured at P10's opening, as decision 63 asks. *At P10's opening:* its points, opening to opening (decision 55), the week turning inside it and the half hour before the turn unmeasured, 13 of the week for all models and 11 of the Fable week, the readings being the portfolio's account's, every session of it on any machine; its main transcript, both parts of its context's summary, 348,365,565 tokens raw, 104.07 dollars weighted; its five agents, the pre-mortem's four and the session checker, 35.14 dollars, not measured again; together 139.21 dollars (152). Its records' second push, `bfd5de2..76a75d1`, "push exit 0", and the CI on `76a75d1`, both jobs, 7 of 7 steps each (149 to 151).
