# P10b: the report

*Written at P10b's close, before its checker and its first-time reader, no time typed in it (decision 110), the commits holding theirs. P10b, the first step of v1.1, ran in one session on 2026-12-23, from its opening's records (`a7abc7c`) to this report's last commit. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named.*

## The result

**The README says only what v1.0.0 does and what a record holds, and says on its first screen what passes with no alarm; it has 1,270 visible words, where it had 5,636, and every line that left it is on the page it links.**

- **What passes in silence, said:** 52 forms, each beside a control that blocks, run on v1.0.0 before a line was written (9), and four more that the owner's second audit found, run again (17, 18 and 21). The list of limits goes from 33 items to 49, its line on a PDF corrected at the source; the known false alarms, from 2 to 7, each with its rate or its bound and a way out that was run (13, 19 and 22).
- **Nothing lost in the move:** of the earlier README's 285 lines with text, 0 not found, whole and in order, on the page the expectation gives each (23), by a script that shares no code with the one that moved them and that fails on six kinds of planted loss (24).
- **No number typed:** 19 generated blocks and 29 marked numbers over 5 pages, each computed from its record and compared by the suite; a digit typed in the README's prose, or a decision that does not exist, is refused with its line's number.
- **The architecture, drawn from the source:** the hooks, their modes, the rules' count, the time limit, the exit codes and the pieces, read by the syntax tree; a module with no words, or words for one that is gone, is refused. Mermaid's own parser takes the drawing and refuses two broken copies of it (26); it was looked at in a browser. How GitHub shows it is to be validated after the push.
- **The install pastes:** the 13 commands of the README ran from this checkout in a throwaway home, each exit 0, a planted token refused, `kit status` 0 (27).
- **Nothing in `src/`, the runner nor the reader:** `git diff v1.0.0` over them is empty, and the harness's and the measured kit's sha256 are the ones P10 recorded, so every published number stays v1.0.0's (30).

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| each line of the README of `a7abc7c` in its page | 285 of 285: 280 there, 5 rewritten as decision 156 says; 14 of the 280 changed by the exceptions it lists (23) |
| the forms, each as said | 77 of 77 forms and controls (9); the ways out, 9 of 9 and 3 of 3 (13 and 22) |
| the visible words | 1,199 at the first green (16), 1,267 after the audit's corrections (25), 1,270 at this report (35), within the owner's about 1,300 |
| the red, by reason | 33, then SB1, then 5, then RD1: each an `AssertionError` ([red.txt](red.txt), 1 to 4) |
| the mutants, each at its case | of the three tools the step touches, 61 of 61, each at an assertion of its own case (31); the list goes from 1,071 to 1,094: 25 new, 2 rewritten, 2 out with their code |
| the tests with no red | 34 tests new or changed; 2 with no red, each with a mutant that dies at its own assertion (32) |
| the older tests | 0 deleted; 8 changed, those the expectation lists and no other, each with the assertions it had (33) |
| the suite | 1,612 of 1,612 (28) |
| the None-check | 0 tests passing with every function returning None (29) |
| the size | 820 lines added outside `docs/`, against 473 to 676 foreseen and a ceiling of 1,014 |

## What the cycle caught

- **The red's reasons:** two cases first fell by a `TypeError`, since the code before takes no page: rewritten so that each falls at its assertion.
- **A mutant that fell by the wrong reason:** `pages-web-turned` also turned an anchor and died by a `ValueError`; rewritten to turn an address on the web alone.
- **The README's first draft from outside, against the code:** its clone placeholder still broke the paste in `tools/clean_clone.py`, which looks for the old one: the README, the tool and the test changed together (decision 137, its note).
- **The owner's second audit** (decision 157): four checkers and a skeptic, on copies, 43 findings and the skeptic's 2. The skeptic kept them all, 11 with less weight. Three were already fixed in the green; 21 entered here, each proved again first; 13 go to P11, 7 to the rules, 1 to the architecture's page ([STATUS](../../STATUS.md), its open items). What they changed most: the README gave one hook's time as a commit's; its list of what passes read as closed; and nothing said that no planted password could reach the entropy gitleaks asks for, nor that the cause of its zero on the reserve was never recorded.
- **The proofs of those findings widened one:** the audit found a second password glued by a comma; the run found that a semicolon and an `&` hide it too (21).

## What changed from the expectation, and why

- **The README's size:** 1,200 visible words became a ruler and not a lock, up to about 1,300, by the owner, who also asked for three passages that a draft had cut to fit (decision 154, its note).
- **The audit's amendment**, written before its red: 5 cases, 3 mutants, nine dated notes, and one more exception to the move.
- **The first-time reader,** the owner's second agent beside the checker, whose brief is a role of its own in the briefs' count: one case more, RD1.
- **The sentence table** covers the README and the four pages it links, 190 units and 435 citations, where the expectation asked for the README's.

## What was not done, and why

- **No rule changed:** every form said to pass still passes; which ones the kit will stop is v1.1's block of questions, after P11 (decision 153).
- **The blind reserve was not measured again** to learn why gitleaks caught none of its passwords (decision 157).
- **What the audit left for P11 and for the rules**, each in [STATUS](../../STATUS.md)'s open items.
- **The rest of the architecture's page**, and how to remove, update and live beside another hook manager: v1.1's block.
- **The About** is the owner's to change on GitHub, after the push: `tools/readme.py --about` prints it, 347 characters.

## The cost

By the transcripts of this session alone, at the list prices, up to this report (34): the main session, on Claude Opus 5.6, 125,180,847 tokens and 47.65 dollars; the audit's six rounds, 42.73 dollars; in all, 189,475,283 tokens, most of them read again from the cache, and 90.38 dollars. The owner's audit is counted here, since it ran in this session; its agents' briefs are the owner's, and are not among this repository's.

The checker and the first-time reader were launched together after this report: their expected cost, their ceiling and their stop are in [checker-launch.txt](checker-launch.txt).
