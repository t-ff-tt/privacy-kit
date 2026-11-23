# P1c: the check of citations

*The step's report, written on 2026-11-23, at 07:13, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P1c.md](../expectations/P1c.md), written from 06:59, before any code, with its notes of 07:03 (the owner's answer, decision 35) and of 07:12 (the case of a missing field); the red run is [red.txt](red.txt), and the acceptance, [acceptance.txt](acceptance.txt), whose section 9 is the final tree's. Each number below that comes from an output is a citation in [citations.json](citations.json), checked by the step's own tool ([close-checks.txt](close-checks.txt)).*

## Step 0b: K7 at its two sources

P1's expectation gave K7, the base `12ABC34501DE` with the digits `35`, as the Receita's own example, citing the record of the facts, which did not keep the example. Both PDFs were downloaded again into an empty folder: each has the sha256 that the record wrote on 2026-11-21, whole, so neither has a new version. Their text, read through macOS's PDFKit, holds the example: the Receita's questions and answers, in its question 14, on page 6, and Serpro's document, on its pages 3 and 4; the 14 excerpts the record now quotes were each found on their own page by a script, and the frozen generator gives `35` for the base and refuses `36` and `53` ([k7-sources.txt](k7-sources.txt)). Nothing to re-freeze, so nothing stopped the step. The record keeps the example now, with the links, the pages and the excerpts, the base and the digits apart ([facts-before-reserve.md](../facts-before-reserve.md), 1, its note of 06:47), and P1's expectation has a dated note under K7.

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: the new tests fail at their import, with `ModuleNotFoundError`; the 73 of today pass, apart | they fail at their import, with `ImportError: cannot import name 'citations' from 'tools'`, since `tools/` is a folder with no `__init__.py`, where the name is missing rather than the module; exit 2; 73 pass, exit 0 | [red.txt](red.txt) |
| the suite green | 119 passed: the 73 and 46 new | [acceptance.txt](acceptance.txt), 9 |
| no test passes with every imported function returning `None` | 91 functions rewritten, 119 tests run, 0 still passing | [acceptance.txt](acceptance.txt), 9 |
| the proof still passes | PASS | [acceptance.txt](acceptance.txt), 9 |
| 25 new mutants, each killed by its case, and the 79 before | 105 of 105, with the 26th of the note of 07:12; 25 of the 26 fail at an assertion of their own case, and `citations-missing-value-passes` at a `KeyError` of the tool inside its own case, as the note says | [acceptance.txt](acceptance.txt), 9 |
| the freeze holds | "frozen: 5 files; all match", and 5 lines "OK" | [acceptance.txt](acceptance.txt), 9 |
| no test deleted or weakened from `36a2ffb` | 73 tests before, 86 after; none deleted, none changed; exit 0 | [acceptance.txt](acceptance.txt), 9 |
| 371 to 459 lines outside `docs/`, ceiling 688 (decision 35) | 429 added and 1 deleted, in 3 files | [acceptance.txt](acceptance.txt), 9 |
| the tool on this step's own report: every citation `ok` | 23 citations of the four types, every one `ok` | [close-checks.txt](close-checks.txt) |

**The size, piece by piece** (by `git diff --numstat`, lines added): `tools/citations.py` 189, against 160 to 195; `tests/test_citations.py` 187, against 165 to 210; `tools/mutants.json` 53, against 46 to 54. In all, 429, inside the prediction and below its ceiling of 688.

**The cases and the tests:** 44 cases (R1 to R11, P1 to P13, D1 to D8, N1 to N8, E1 to E4), in 13 test functions; the 46 new tests that pytest counts are those cases as it runs them, since E2 is one case that it runs as three tests (E1 is one test that checks two citations).

**The session** (decision 31; [PLAN.md](../../PLAN.md), 3, half a session): P1c, from its expectation at 06:59 to this report at 07:13, by `date`; the session's checks and step 0b came before it, step 0b's record at 06:47.

## What the cycle caught

- **A promise with no case.** The expectation promised that a missing field fails, but its cases had only empty fields and a missing type. The guard for the one field that can hold any type, the record's `value`, was written before the first green run, from a reading of the code, with no case; without it, a record citation with no `value` stops the tool with an error instead of a verdict. Its case is D8 and its mutant `citations-missing-value-passes`, the code before the guard, killed by its own case at the tool's `KeyError` (the note of 07:12).
- **The text after the last tag.** The standard library's HTML parser keeps the text after the last tag until it is closed, so the body would lose its end; the page is closed after it is fed, before the first green run, from a reading of its documentation, with no case of its own, since every page of the tests ends with a tag.
- **The orchestrator's script, not the kit.** The first run of the kill's reasons marked all 25 mutants as not killed at their own assertion: the script took every line ending in `AssertionError`, pytest's summary included, and cut the throwaway copy's path without resolving `/private`. Fixed, it found each of the 25 at an assertion line of its own case ([acceptance.txt](acceptance.txt), 8b). The mutants' list itself had a line holding only a comma after the 26th was appended by script; its format was fixed and the acceptance run again from its start (section 9).
- **Four real pages.** Before the step's own citations, the tool checked four excerpts that the record of the facts quotes from vendors' and Anatel's pages (Anthropic's, Slack's, AWS's and Anatel's Resolution 749): all four are in the body of the page downloaded today. They are in [citations.json](citations.json).

## What changed from the expectation, and why

- **The pages of the tests:** the menu and the footer that must not count sit inside `<main>`, where only the skipping of menus and footers keeps them out (outside it, the rule of `<main>` alone would), and the title sits on the page with no `<main>`, for the same reason; the cases' list is the expectation's.
- **The case D8 and its mutant**, in the note of 07:12, after the first acceptance; with them, 44 cases and 26 mutants.
- **A message:** the tool's time limit says "the tool ran past its limit of 1 s", changed in the expectation before the red run.

## What was not done, and why

Nothing of the expectation was left out. What stays out stays as it said: a PDF fails as a type the tool cannot read, so the K7 sources of step 0b were checked by the orchestrator's PDFKit script, not by the tool; and the CI runs the tool's tests, not the tool, since a page needs the network.

## The cost

No agent ran in the step; the main session wrote the code and the records. The session's checker comes at the close.

## After the session's checker (at 09:44, by `date`)

The checker found 4 points, all taken ([skeptic/session-p1c-checker.md](../skeptic/session-p1c-checker.md)). S-01, the one that blocks: the page's time limit was a limit on each wait for its bytes, not on the whole download, so a page that sends a byte at a time was never cut; fixed at its root, red first ([red-s01.txt](red-s01.txt)), with one limit for the whole download, its case P14 and its mutant `page-no-time`. S-02: the PDFs' pages and the redirect of the address without `www.` had no recorded output; they have one now ([k7-sources.txt](k7-sources.txt), 4). S-03 and S-04: a number of the expectation's acceptance and the times of this report and of STATUS.md, which did not follow the clock: a dated note in the expectation, and this section. This report's first sections were written from 07:13, while the acceptance's section 9 ran (from 07:13:53), with the numbers the first acceptance and the note of 07:12 gave; the step's tool checked each against section 9 at 07:15:56, all `ok`, before the commit of 07:16. The checker's first doubt, the session's start checks with no recorded output, is answered by their run again at the close ([close-checks.txt](close-checks.txt)); its third, the loose wording about E1, is fixed above.

The tool, on the checker's own return, refused one of its four citations: S-01 cited line 96 for an excerpt at line 87. It was the first run of the check on an agent's return, and the finding itself held at line 87.

Then: 120 tests pass; none passes with every function returning `None`; the proof passes; 106 mutants, each killed by its own case (27 new, 26 at an assertion of their case and `citations-missing-value-passes` at the tool's `KeyError`, as the note of 07:12 says); the freeze holds; no test deleted or weakened from `36a2ffb`, 73 functions before and 87 after; 458 lines added outside `docs/`, within the prediction of 371 to 459 and its ceiling of 688 ([acceptance.txt](acceptance.txt), 10). The checker used 96,937 tokens against 87,033 to 91,533 computed, 1.06 times the top: decision 34's criterion closes.
