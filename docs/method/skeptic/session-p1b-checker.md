# The checker of P1b's session

*Written on 2026-11-23, at 11:59, by `date`, by the orchestrator. The brief is [briefs/session-p1b-checker.md](../briefs/session-p1b-checker.md); the return, word for word, is [session-p1b-checker.json](session-p1b-checker.json). The checker (Sonnet 5.5, effort high, read only) ran from 11:53, by its own `date`, for 278 seconds and 25 tool calls, and used 150,966 tokens, by the launch's own count, against 119,549 to 124,049 computed from the 191,829 bytes its brief lists: 1.22 times the top, within decision 19's stop rule of 1.5 times. The seven citations of its findings were each checked by `tools/citations.py`, all `ok`.*

## Its findings, and what was done

| # | Severity | What it found | Taken? | What was done |
|---|---|---|---|---|
| S-01 | medium | STATUS.md cites the close's checks for the CI's run on `5a39613`, which they did not hold | yes, at its root | the CI's runs recorded in [P1b/close-checks.txt](../P1b/close-checks.txt), 5; STATUS.md cites it |
| S-02 | medium | decision 41's 4.52% and 0.057%, of 200,000 hashes, had no recorded output | yes, at its root | the script's output recorded, the same numbers ([P1b/close-checks.txt](../P1b/close-checks.txt), 6); decision 41's note of 11:59 |
| S-03 | medium | no recorded case ran a formatted CPF, which decision 41 says stays blocked | yes, at its root | the hook's test case 11, a formatted CPF with a wrong check digit, refused; the test run again, eleven cases as expected ([P1b/provisional-hook.txt](../P1b/provisional-hook.txt)) |
| S-04 | medium | the none check's 9 tests had no recorded output | yes, at its root | the run reproduced at the close, the rewrite undone in a throwaway copy: 9 ([P1b/close-checks.txt](../P1b/close-checks.txt), 9) |
| S-05 | low | the report's time did not say it was revised after 11:32 | yes | the header says when it was revised |
| S-06 | low | STATUS.md said all 182 mutants killed at an assertion; the acceptance checks that for the 78 new or moved | yes | the new wording |
| S-07 | low | the expectation's safe path still named five rules, the code three | yes, in part | a pointer to the note of 10:53, which narrowed it; the text written before the code stays |

## Its doubts, and what was done

- The API's 66 calls and the download's 16 seconds: the calls, by a script on the choice's record, recorded ([P1b/close-checks.txt](../P1b/close-checks.txt), 8); the 16 seconds had no recorded output, and went out of the report.
- Decision 40's worked-backwards figures: the script's output recorded ([P1b/close-checks.txt](../P1b/close-checks.txt), 7), the same numbers.
- The report's "four cases" that would die at an error: they were six tests, now named (K4, K5, K6, K10, L6 and K9).
- Case 10's seed: 41, in its script, whose sha256 is recorded; decision 41's note says it.
- The machine folder in `tools/corpus.py`: it is PLAN.md, 7's.
- `validate` raising a `TypeError` on an unhashable rule or place: an open item in STATUS.md, for a cleanup; it fails loud either way.
