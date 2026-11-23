# The checker of P1's session, the generators

*The launch's record, written on 2026-11-23, at 04:52, by `date`. The brief is [briefs/session-p1-generators-checker.md](../briefs/session-p1-generators-checker.md); its return, word for word, goes in [session-p1-generators-checker.json](session-p1-generators-checker.json).*

## The launch

- **The agent:** Sonnet 5.5, effort high, passed explicitly; read only; one pass; a ceiling of 25 minutes, by `date`.
- **The estimate, computed before the launch** (decision 19, its note of 19:34), by script: the bytes the brief lists, the session's diff less the four files a script checked (133,956), its log (2,467), the last line of that script's output (about 60) and up to 15,000 of cited lines, 136,483 to 151,483 bytes; by the line refitted on four checkers, 62 thousand tokens plus 0.30 per byte, **102,945 to 107,445 tokens**, or 77,209 to 134,306 with a quarter either way. Past 1.5 times the computed top, 161,167, decision 19's criterion reopens.
- **What a script checked before it:** [P1/close-checks.txt](../P1/close-checks.txt), 0 failures.

## The return (at 05:05, by `date`)

Word for word in [session-p1-generators-checker.json](session-p1-generators-checker.json): 4 findings (1 medium, 3 low) and 6 doubts. **The cost: 165,995 tokens**, 20 tool calls, about 7 minutes: 1.54 times the computed top, 107,445, past the 161,168 of 1.5 times it, so decision 19's criterion of 19:34 reopens and the question goes to the owner (its note of 20:22). Its own account of what it read says why, in part: it recomputed by hand, from the diff, counts that the tests and the counts' script already decide (the 185 cases by rule, place and kind, the 288 traps, the 34 tests, the 44 mutants, the 67 DDDs, the 1,390 lines by piece), since the brief asked it to check the records' claims about the code, and many of those claims are numbers.

**The excerpts, checked by code against `HEAD` before any edit** ([AGENTS.md](../../../AGENTS.md), 4.4): each `text_excerpt` occurs once in its file; each `source_excerpt` exists letter by letter in its file, but three of the four one line above the cited one (C-01 at `evaluation/digits.py:16`, not 17; C-02 at the brief's line 25, not 26; C-03 at `tools/freeze.py:32`, not 33); C-04's is at its line. The claims stand; the citations' lines are the class of error that P1c's check of citations catches by code.

| Finding | What was done |
|---|---|
| C-01, medium: the report says that both generators read the phone words from `digits.py`, and nothing reads `PHONE_WORDS` | taken: the report says it as the code does; `digits.py` is frozen and stays as it is |
| C-02, low: the brief's file and the launched brief differed in their cost sentence | taken: the file carries the launched sentence, with a note |
| C-03, low: the freeze's check has a fourth way to exit 1, a list of other files, with no case and no mutant | taken at the root, not only in the record: the case F6 and the mutant `freeze-ignores-the-list`, which survived today's suite and F6 kills ([P1/red-c03.txt](../P1/red-c03.txt); [P1/acceptance.txt](../P1/acceptance.txt), 10) |
| C-04, low: the expectation's table still names `planted-alnum-numeric`, with no note of its swap | taken: a dated note in the expectation, below its text |

The doubts: (1) "each with its note": the report now says which correction has a note and which has only the report; (2) the freeze's sha256: checked by script before the launch ([P1/close-checks.txt](../P1/close-checks.txt)); (3) the resolutions in `digits.py`'s comment: sourced in [facts-before-reserve.md](../facts-before-reserve.md), lines 26 to 28, and in PLAN.md, line 52; (4) the traps against 2.2: nothing to do; (5) the planted addresses' domains: the report says that they are generated at test time and never stored nor printed; (6) D8's six texts: in the expectation's note.
