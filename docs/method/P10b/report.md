# P10b: the report

*Written at P10b's close and completed after its checker and its first-time reader returned, no time typed in it (decision 110), the commits holding theirs. P10b, the first step of v1.1, ran in one session on 2026-12-23, from its opening's records (`a7abc7c`) to this report's last commit. The acceptance's numbers are those of `06ace51`, the last commit that changed a test, a tool or a page before this report's. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named.*

## The result

**The README says only what v1.0.0 does and what a record holds, and says on its first screen what passes with no alarm; it has 1,300 visible words, where it had 5,636, and every line that left it is on the page it links.**

- **What passes in silence, said:** 52 forms, each group beside a control that blocks, run on v1.0.0 before a line was written (9), and four more that the owner's second audit found, run again (17, 18 and 21). The list of limits goes from 33 items to 49, its line on a PDF corrected at the source, and stands under five headings, the passwords first; the known false alarms, from 2 to 7, each with its rate or its bound and a way out that was run (13, 19, 22 and 38).
- **Nothing lost in the move:** of the earlier README's 285 lines with text, 0 not found, whole, on the page the expectation gives each, and in order but in the list of limits (39, and 52 with the two agents' records joined), by a script that shares no code with the one that moved them and that fails on seven kinds of planted loss (53).
- **No number typed:** 19 generated blocks and 29 marked numbers over 5 pages (50), each computed from its record and compared by the suite; a digit typed in the README's prose, a decimal too, or a decision that does not exist, is refused with its line's number, and a page's number left unmarked by its name.
- **The architecture, drawn from the source:** the hooks, their modes, the rules' count, the time limit, the exit codes and the pieces, read by the syntax tree; a module or an exit code with no words, or words for one that is gone, is refused. Mermaid's own parser takes the drawing and refuses two broken copies of it (42); it was looked at in a browser, light and dark. How GitHub shows it is to be validated after the push.
- **The install pastes:** the 13 commands of the README ran from this checkout in a throwaway home, each exit 0, a planted token refused, `kit status` 0 (43).
- **Nothing in `src/`, the runner nor the reader:** `git diff v1.0.0` over them is empty, and the harness's and the measured kit's sha256 are the ones P10 recorded, so every published number stays v1.0.0's (46).

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| each line of the README of `a7abc7c` in its page | 285 of 285: 274 there, 19 of them changed by the exceptions it lists; 6 of a list's heading or marks, now its page's title; 5 rewritten as decision 156 says (52) |
| the forms, each as said | 77 of 77 forms and controls (9); the ways out, 8 of 8, 3 of 3 and 3 of 3, and a partial clone's step (13, 22 and 38) |
| the visible words | 1,199 at the first green (16), 1,267 after the audit's corrections (25), 1,270 at the two agents' launch (35), 1,300 after their returns (41), the most the owner's rule allows |
| the red, by reason | 33, then SB1, then 5, then RD1, then 7: each an `AssertionError` ([red.txt](red.txt), 1 to 5) |
| the mutants, each at its case | of the three tools the step touches, 66 of 66, each at an assertion of its own case (47); the list goes from 1,071 to 1,099: 30 new, 2 rewritten, 2 out with their code (50) |
| the tests with no red | 39 tests new or changed; 2 with no red, each with a mutant that dies at its own assertion (48) |
| the older tests | 0 deleted; 8 changed, those the expectation lists and no other, each with the assertions it had (49) |
| the suite | 1,617 of 1,617 (44) |
| the None-check | 0 tests passing with every function returning None (45) |
| the size | 884 lines added outside `docs/` (50), against 473 to 676 foreseen and a ceiling of 1,014 |

## What the cycle caught

- **The red's reasons:** two cases first fell by a `TypeError`, since the code before takes no page: rewritten so that each falls at its assertion.
- **A mutant that fell by the wrong reason:** `pages-web-turned` also turned an anchor and died by a `ValueError`; rewritten to turn an address on the web alone.
- **The README's first draft from outside, against the code:** its clone placeholder still broke the paste in `tools/clean_clone.py`, which looks for the old one: the README, the tool and the test changed together (decision 137, its note).
- **The owner's second audit** (decision 157): four checkers and a skeptic, on copies, 43 findings and the skeptic's 2. The skeptic kept them all, 11 with less weight. Three were already fixed in the green; 21 entered here, each proved again first; 13 go to P11, 7 to the rules, 1 to the architecture's page ([STATUS](../../STATUS.md), its open items). What they changed most: the README gave one hook's time as a commit's; its list of what passes read as closed; and nothing said that no planted password could reach the entropy gitleaks asks for, nor that the cause of its zero on the reserve was never recorded.
- **The proofs of those findings widened one:** the audit found a second password glued by a comma; the run found that a semicolon and an `&` hide it too (21).
- **The checker** ([its record](../skeptic/session-p10b-checker.md)): 34 findings, none high, 9 medium and 25 low, each proved again and each answered here. What they changed most: a decimal typed in the README's prose passed the very check written against it; a claim about GitHub stood on the first screen with no page behind it; and the page of use left out that `git commit -v` puts the diff before the commit-msg hook.
- **The first-time reader** ([its record](../skeptic/p10b-reader.md)): 23 findings, 3 high, 13 medium and 7 low; 16 answered whole, 3 in part. What they changed most: the list of who may commit now says what it protects against; the page of use, which promised how each command is used and named none, has a line for each; and the 49 limits stand under headings.

## What changed from the expectation, and why

- **The README's size:** 1,200 visible words became a ruler and not a lock, up to about 1,300, by the owner, who also asked for three passages that a draft had cut to fit (decision 154, its note).
- **The audit's amendment**, written before its red: 5 cases, 3 mutants, nine dated notes, and one more exception to the move.
- **The first-time reader,** the owner's second agent beside the checker, whose brief is a role of its own in the briefs' count: one case more, RD1. It was not as fresh as planned: the tool that launched it gave it four messages the owner had written to the orchestrator, and its return says so.
- **The amendment after the two returns** (decision 158), written before its red: 4 cases new and 3 changed, 5 mutants, and two more exceptions to the move, one of them the order of the limits.
- **The sentence table** covers the README and the four pages it links, 209 units and 484 citations (50), where the expectation asked for the README's.

## What was not done, and why

- **No rule changed:** every form said to pass still passes; which ones the kit will stop is v1.1's block of questions, after P11 (decision 153).
- **The blind reserve was not measured again** to learn why gitleaks caught none of its passwords (decision 157).
- **What the audit left for P11 and for the rules**, each in [STATUS](../../STATUS.md)'s open items.
- **What the first-time reader looked for and the owner had left for v1.1's block:** how to write a whole-file exception and the private terms list, what to do beside a hook that is already there, and how to take the kit out; the four came in the small push, below. And what it asked that is the owner's to change: where the paragraphs on size and on the trade stand, and three words of the agents' section.
- **The rest of the architecture's page:** v1.1's block.
- **The About** is the owner's to change on GitHub, after the push: `tools/readme.py --about` prints it, 347 characters.

## The cost

By the transcripts of this session alone, at the list prices, up to this report (51): the main session, on Claude Opus 5.6, 196,162,156 tokens and 72.32 dollars; the audit's six rounds, 42.73 dollars; the checker, 8.02, and the first-time reader, 4.14; in all, 274,161,963 tokens, most of them read again from the cache, and 127.22 dollars. The owner's audit is counted here, since it ran in this session; its agents' briefs are the owner's, and are not among this repository's.

The two were expected to cost 8 to 14 dollars together, and to stay under the owner's 20: what each was expected to cost, its ceiling, its stop and its return are in [checker-launch.txt](checker-launch.txt).

## After its push

Pushed (`2869e26..f7f8a8d`) with the owner's ok, by `push_close.sh` of decision 97's sha256, through the kit's own pre-push alone: 13 commits and 137 files, clean (58). On its last commit, before it: the suite, 1,617 of 1,617 (56); the tests with no red, 2, each with its mutant (57); the two checks before publishing, each zero beside its planted one (54); and the dry run (55). After it: the CI green, four jobs of four, 7 of 7 steps each (59); the remote's refs as expected, the tag unmoved (60); the logs of the 36 runs scanned, clean but for the classes decision 148 accepts (61), and the runs counted against the scanned, the same (62). The owner set the About, and it equals the tool's, character by character, 347. GitHub draws the architecture, and its own zoom buttons cover the end of the last box: a small push before P11 changes the drawing ([decision 159](../../DECISIONS.md)).

## The small push before P11

[Decision 159](../../DECISIONS.md)'s, in P10b's second session, by the last amendment of [its expectation](../expectations/P10b.md). Nothing in `src/`, the runner nor the reader; the README's prose as it was.

- **The four texts** that the first-time reader looked for: how a whole file gets through, how the private terms list is written, what to do beside a hook that is already there, and how the kit is taken out. They were written three times. The first texts ran, every step of them (70, 71 and 73); then [their checker](../skeptic/p10b-small-push-checker.md) followed them as a newcomer would, 18 findings, one of them high: a line added at the end of a reader's own hook let a check of theirs fail and the commit go on. Now one block runs the reader's hook whole beside the kit, whatever its language, and another takes the kit's hooks out and no other. Every step ran on v1.0.0 as the pages wrote it, 105 of 105 (82). Then a proof from outside, the owner's, found what the trial had approved without looking at it: the block, run a second time, stopped every commit. Proved again, it had neighbours, and one was worse: the pre-commit framework's own install, run again after the block, wrote the kit's file over a hook that it kept for the reader (85). The trial now compares the whole folder of hooks, says who stops each commit, and runs each block a second time. Every step runs again as the pages write it, with each case the checker raised, 139 of 139 (87), and each condition of the fixes, taken out of a copy, fails at the step named for it (86); on macOS alone, the two blocks by dash too. The list of limits has one more, 50.
- **The credit line:** the README's order started from the owner's reading of two sources, and no longer follows it whole.
- **The drawing:** the exit codes' box stands in a row of its own, under the lanes. Drawn by GitHub's own code in GitHub's own frame of 838 pixels, no line of text is under GitHub's buttons, where the drawing published has 4, and its letters have 13.1 pixels, where they had 10.9 (74). Its limit: in a window of 390 pixels one line is covered, and none in one of 430.
- **Against the expectation:** AR8, red by its `AssertionError` ([red.txt](red.txt), 6), and its mutant; the move's proof again, 285 lines with text, 0 not found (83), and its rehearsal, 8 rounds, 0 wrong (76); the README's 1,300 visible words (84); 894 lines added outside `docs/` since the step's base, 10 of them here, within 1,014. No older test changed.
- **Pushed** (`f7f8a8d..1809626`) with the owner's ok, by `push_close.sh` of decision 97's sha256, through the kit's own pre-push alone: 8 commits and 62 files, clean (94). On its last commit, before it: the suite, with nothing beside it, 1,618 of 1,618 (90); the None-check, 0 of 1,618 (91); the tests with no red, 2, each with its mutant (92); the drawing's 7 mutants, each at its own case (93); the checks before publishing, each zero beside its planted one (88); and the dry run (89). After it: the CI green, four jobs of four, 7 of 7 steps each (95); the remote's refs as expected, the tag unmoved (96); the 37 runs' logs scanned, clean but for the classes decision 148 accepts (97), and the runs listed the same as the scanned (98); and secret scanning's alerts, counted by the owner, 0 open and 0 closed.
- **The drawing on GitHub's own page,** in real time: 36 lines of text, none under the buttons, in the frame of 838 pixels (99); none in a window of 430 (100), and one in a window of 390 (101), as measured before the push.
