# P8: the report

*Written on 2026-11-30, at P8's close, before its session's checker; no time is typed in it (decision 107's family, the question of this close), the commits holding theirs. P8 ran in two sessions: its first, on 2026-11-29, from the expectation to the tables (`f5cc2fb` to `b22f465`), and its close. Each number cites [notes-outputs.txt](notes-outputs.txt) by its section, or [red.txt](red.txt).*

## Against the expectation, number by number

| What the expectation said | What happened | Source |
|---|---|---|
| step 0: AF2's points and tokens | 6 points of the Max week (33% to 39%), 0 of the Fable week; 313,175,445 tokens raw, 94.11 dollars weighted ([AF2's report](../AF2/report.md), its cost) | notes-outputs, 1 |
| the opening questions | decisions 97 to 103; gitleaks' binary by three sha256, the session checks with its line, a copy with the binary missing and one with its sha256 changed each exit 1 (decision 99) | notes-outputs, 5 to 8 |
| gitleaks' run, fixed before any set | its flags checked against the binary's own `--help`; the canary: `useDefault` keeps gitleaks' default rules on v8.30.1, one finding, `github-pat`, at line 2, the report checked to carry no value | notes-outputs, 9 and 15 |
| D-1 and the ceiling | decisions 104 and 105: the runner by the kit's order and its bracket's types, the residual named; the estimate 605 to 1,226 lines, the ceiling 1,839, the order of a cut written before the red; the planted set has no case of two files in one folder | notes-outputs, 11 to 13 |
| the cases, in the four axes | 59 rows, 62 ids: H 15, E 17, N 14, A 13 rows (A 16 ids) | notes-outputs, 49 |
| the red, before any code | 56 failed, each by `AssertionError`, 70 passed; P8's rows by pytest's id (decision 106), 55: 49 red and 6 with no red, as their rows say (PO6, UL3, UL4, UL6, CO2, GL18), 0 off. Then each case added or changed after it, run on the code before: the fake's 16 test functions, 18 failed (section 4); AD1 to AD3, 3 failed (5); SR1 to SR3, 3 failed (6); the rewritten UL2 to UL6 and CO3, 3 failed, 3 passed as their rows say (7); UL7, passed, as its row says (8); RV11, failed (9) | red.txt, 1 to 9 |
| the green | the whole suite: 1,387 passed and BK7 failed; 1,390 passed and BK7 failed again (decision 108); 1,394 passed; on the acceptance's commit, 1,395; before the tables' commit, 1,396 | notes-outputs, 14, 16, 18, 32 and 42 |
| the None-check | 6 tests a module function giving None would pass (UL2 to UL6, CO3), rewritten, then 0 of 1,394; on `5f4bb63`, 0 of 1,395 | notes-outputs, 19, 24 and 32 |
| P8's mutants by `--reasons` | 34 of 35 at their own case; `url-password-across-spaces` lived at UL6 twice, a case UL6 lacked, not an equivalent mutant; UL7 is that case, the mutant at its assertion, 1 of 1, the tree still; UL6 its own, `url-first-only`; then decision 109's `values-paths-kept`: the expectation's 37 mutants, all in the list, 933 in all | notes-outputs, 20, 25, 28, 29 and 49 |
| `tools/no_red.py` over P8's range | 65 tests new or changed, 10 with no red, 0 with no mutant, each mutant at its own assertion (before decision 109's RV11, which has its red) | notes-outputs, 30 |
| `tools/check_tests.py` over P8's range | exit 0, the changed tests named | notes-outputs, 22 |
| `tools/ci_steps.py` | on `9912e39`, the CI's script failed at its None-check step, 6 still passing; on `5f4bb63`, 1,395 passed, the None-check 0, `tools/ci.sh` passed | notes-outputs, 23, 27 and 32 |
| the size, outside `docs/` | 1,194 lines added at the acceptance; 1,212 at the close (RV11 and decision 109's fix), 46 deleted, in 20 files: within the estimate 605 to 1,226 and the ceiling 1,839 | notes-outputs, 31 and 49 |
| the planted set's table, a set written by whoever wrote the rules (decision 15, its note) | the kit, as expected in both branches: 16 of 16 private keys, 14 of 14 tokens, 12 of 12 password assignments, 10 of 10 URLs with credentials; gitleaks: 16 of 16, 9 of 14, 0 of 12 and 0 of 10, each with 0 elsewhere; both together, every case | notes-outputs, 37 |
| each tool's alarms, and the places gitleaks does not read | gitleaks: the planted set's near misses 0, other rules' cases with a finding 0; the clean set 0 hits and 0 inline allow comments; not read, counted apart: not a file's content 14, its file 0; the kit: the clean set's 26 files, 0 hits in both branches | notes-outputs, 37 |
| the value check (E) | the first real run stopped: the probe's report carried 27 values, all in copies of the paths the harness wrote, none in `Secret` or `Match`, and the measure's own scan 0 in any field (decision 109); after it, 0, and the table read | notes-outputs, 33 to 37 |
| the same kit (F) | one sha256, `3be84f67da477f8d0f379ccf5ed1eb263d99f7ca37a247c7f02d24273c35f082`, printed by the table and by the corpus's second run; P9's freeze compares it (PLAN.md, 3) | notes-outputs, 37, 40 and 41 |
| R's isolation, a rehearsal (the owner's note (7)) | the table under R's sandbox profile, no network and no write under the repository: the same 184 lines, 0 differ | notes-outputs, 38 and 39 |
| the corpus's second run (decision 100) | `measure`: 0 files of 15,734 read, 0.000 per 1,000, the branch without the word; `secrets`, files by class (tests, docs and examples, the rest): `password_assignment` 533 (424, 44, 65), `url_credentials` 106 (67, 9, 30), `private_key` 13 (11, 1, 1), `token` 15 (12, 2, 1), `env_file` 1 (0, 0, 1); `tools/corpus.py`'s sha256 printed beside the kit's | notes-outputs, 40 and 41 |
| the whole list, once, on the final tree (decision 98) | *at the close, below* | |
| the session's checker | *at the close, below* | |

## What the cycle caught

- **The value check** stopped the first real table: gitleaks' report copies the paths it scans, and the probe, whose canary makes gitleaks report every file, carried 27 values in them, a CPF, an e-mail, a term, the `.env` files' names and the clean set's traps; at P9, a reserve's file with a secret and a value in its path would have stopped gitleaks' side in the single run. Decision 109: each exact copy of a written path leaves the report before the search, a value anywhere else still stopping, with RV11, red first, and its mutant.
- **The None-check** named six tests a module function giving None would pass: UL2 to UL6 called the URL rule's method, which the check does not rewrite, and CO3's `is None`; each rewritten and run again on the code before (red.txt, 7). The README describes the check by its reach (PLAN.md, 3, a P10 item).
- **The mutants** found a case UL6 lacked, twice: `url-password-across-spaces` lived because UL6's URLs ended each password at a `/`, then at the next URL's `://`; UL7, a URL with no `@` host before a space and an `@`, kills it at its assertion; a third fix of the class would have gone to the owner, by rule 4.
- **The whole suites** caught AF2's BK7 failing in both of P8's first two, the second alone and plugged in, and passing in seven other runs; a probe of 60 runs did not reproduce it; the race was proved by a red that fails every time and closed by its class, the limit counted from the child's own word that it is ready (decision 108).
- **The kit's own rules** refused, in the tables' commit, the CI steps' output, which kept the identities list's lines, 4 e-mails, left out of the copy ([own-data-refusals.md](../own-data-refusals.md); decision 101); and, at the red, a quoted redaction mark after a key and a private key's armor written whole in a test's text, built at run time since.
- **The owner's checks** gave decisions 106 (the red's rows by pytest's id, after two rows of P6 shared their labels with P8's), 107 (an amendment carries no time), 108 and 109, UL7's form, and the words "a case that was missing", never "equivalent mutant".
- **My slips:** `p8_mutants.py`'s first `--append` rewrote the list's format, caught by its own check and restored from `HEAD`, the writer reproducing the list byte by byte since; the fake gitleaks redacted only a secret's trigger, so the probe's canary left its body in `Match` and the value check stopped the run, the fake redacting the whole word since, its tests run again on the code before (red.txt, 4); the red's rows chosen by the comments' labels (decision 106); the times typed: three amendments' (decision 107) and, at the acceptance's close, the outbox's header written before the clock, a minute ahead, caught before the commit, which reopened decision 107 by its own words (the question of this close); and at the close, a list of outputs for the outbox written through the shell's quotes, its content right, and the step 0 token script's text path, which took the reading's day from the session's first prompt, caught by the owner before it ran in that path.

## What changed from the expectation, and why

Each amendment says its phase and its commit (decision 107): before the red, in `41aa5c2`, E's secret core and the ids, RP, UC and CM being taken by earlier steps' tests; at the green, `env_file`'s bracket, the fake's redaction, section G (decision 107) and section H2 (decision 108); at the acceptance, the None-check's rewrites, UL7 and `url-first-only`; at the real table, RV11 and `values-paths-kept` (decision 109).

## P8's close

*The whole list, the session's checker, the pin, the proof and the two pushes: added at each one's end.*

## What was not done, and why

- Section H, P7's code-review pass's C4, C5 and C8: out of v1.0, by P8's ceiling (decision 105).
- gitleaks on the corpus: cut, the README not promising it (decision 100); an optional item after the freeze.
- Decision 74's pass of the review tool over the whole kit: cut from v1.0 (decision 103).

## The cost

P8's first session, recorded at its close (decision 55, its note of 2026-11-25): 3 points of the Max week, from 39% to 42%, the second reading taken in the close's first minutes, so those minutes are in it (whole-point readings), and 0 of the Fable week; its main transcript 171,115,518 tokens raw (input 730, cache writing 740,075, cache reading 169,941,152, output 433,561), 48.58 dollars weighted by price, no agents; 16.194 dollars a Max point (an estimate); no other main transcript of the account ran between the two readings but the close's own first minutes (notes-outputs, 43). The close's points and tokens are recorded at P9's start.
