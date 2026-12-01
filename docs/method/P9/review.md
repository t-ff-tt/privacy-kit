# P9: the review's and the independent pre-mortem's findings, and what is done with each

*Written on 2026-12-01, at P9's close, by the orchestrator ([AGENTS.md](../../../AGENTS.md), 4.3 and 4.5; decisions 116, 117, 121 to 130); no time is typed in it (decision 110). The tables are written by a script from the committed returns alone; each number cites [notes-outputs.txt](notes-outputs.txt) by its section.*

## The review (decision 116)

Three blind reviewers, one an angle (the harness, the cleanup, the isolation), Fable 5.2 at effort high, each in its own worktree on `aabba3a` with the author's patch applied after its sha256 was checked (notes-outputs, 24); their briefs are [p9-reviewer-harness.md](../briefs/p9-reviewer-harness.md), [p9-reviewer-cleanup.md](../briefs/p9-reviewer-cleanup.md) and [p9-reviewer-isolation.md](../briefs/p9-reviewer-isolation.md), their launch [reviewer-launch.txt](reviewer-launch.txt), their returns, word for word, [review-harness.json](review-harness.json), [review-cleanup.json](review-cleanup.json) and [review-isolation.json](review-isolation.json): 14 findings and 6 blocking, 15 and 4, 11 and 2; their 40 citations ok (26). Each past 1.5 times its line's top, 2.22, 1.77 and 2.03 times, 21.22 dollars together (27), which gave decision 125.

The check of each finding against its literal source, Opus 5.5 at effort high ([p9-findings-checker.md](../briefs/p9-findings-checker.md); [checker-launch.txt](checker-launch.txt)): its return, [findings-check.json](findings-check.json), 40 verdicts, 12 blocking, its 59 citations ok, 2.92 dollars (28).

| Findings | Blocking | Real | Answered in |
|---|---|---|---|
| H-01, I-01, I-07, I-08 | H-01, I-01 | yes 4 | decision 121 |
| H-09, I-06 | none | yes 2 | decision 121 |
| H-04, H-05, H-10 | H-04, H-05, H-10 | yes 3 | decision 121 |
| H-02, H-14 | H-02 | yes 2 | decision 121 |
| H-06, I-09 | H-06 | yes 2 | decision 121 |
| I-02, I-03 | I-02 | partly 1, yes 1 | decision 121 |
| H-08, I-11 | none | yes 2 | decision 121 |
| H-11, I-05 | none | yes 2 | decision 121 |
| C-01, C-06, C-07, C-08 | C-01 | yes 4 | decision 121, decision 123 |
| C-02, C-05, C-09 | C-02 | yes 3 | decision 121 |
| C-13, C-14 | none | yes 2 | decision 121 |
| H-03 | H-03 | yes 1 | decision 121 |
| H-07 | none | yes 1 | decision 121 |
| H-12 | none | yes 1 | decision 121 |
| H-13 | none | yes 1 | decision 121 |
| C-03 | none | yes 1 | decision 121 |
| C-04 | C-04 | yes 1 | decision 121 |
| C-10 | none | yes 1 | decision 121 |
| C-11 | none | yes 1 | decision 124 |
| C-12 | none | yes 1 | decision 121 |
| C-15 | none | yes 1 | decision 121 |
| I-04 | none | yes 1 | decision 121 |
| I-10 | none | yes 1 | decision 121 |

The review's 40 findings: 12 blocking, 39 real and 1 in part, each answered in a decision; C-07 by decision 123's forms and C-11 by decision 124's titles.

At the close, each finding's worktree file was compared with its committed return: the three lists equal whole (notes-outputs, 123).

## The review tool (decision 117)

Its pass on P9's patch, by decision 68's path, in the repository apart: five line comments, triaged here in the orchestrator's words alone (decision 68's rule for third-party tools). Three are the reviewers' own: a relative result folder (H-01, I-01), one case's exception failing gitleaks' whole side (H-02), and Git's quoting of a name outside ASCII skipping its lines in decision 110's check (C-02). One joins the list's C-15: decision 110's check needs its base commit in the clone's history, which a clone without it lacks, the step then failing closed (fixed with C-15, the base by its whole id and Git's failure in one line). One is its own: the cases expected to pass and the near misses had no needle on gitleaks' side, so the value check would not see a value gitleaks printed from them; decision 122 counts them by rule, and P10's README says what the value check covers.

## The independent pre-mortem (decision 126)

Before the single run, after the freeze: three read-only agents, one an angle (the frozen harness, the reserve's forms the planted set lacks, the machine and the isolation), Fable 5.2 at effort high, with no access to the reserve ([p9-premortem-harness.md](../briefs/p9-premortem-harness.md), [p9-premortem-forms.md](../briefs/p9-premortem-forms.md), [p9-premortem-machine.md](../briefs/p9-premortem-machine.md); [premortem-launch.txt](premortem-launch.txt)), and a check of each finding, Opus 5.5 at effort high ([p9-premortem-checker.md](../briefs/p9-premortem-checker.md)). Their returns, word for word: [premortem-harness.json](premortem-harness.json), 11 findings; [premortem-forms.json](premortem-forms.json), 9; [premortem-machine.json](premortem-machine.json), 13; the check, [premortem-check.json](premortem-check.json). The agents' 33 citations and the checker's 58 ok; 32.91 dollars, 1.29 times the estimate's top (notes-outputs, 73 to 77).

| Pre-mortem findings | Blocking after the check | Real |
|---|---|---|
| PM-H-01, PM-F-05 | PM-H-01, PM-F-05 | yes 2 |
| PM-H-02, PM-F-03 | none | yes 2 |
| PM-H-09, PM-F-04 | none | yes 2 |
| PM-H-04, PM-H-07, PM-M-04 | none | partly 1, yes 2 |
| PM-H-05, PM-H-06, PM-M-01, PM-M-02, PM-M-03, PM-M-09 | none | yes 6 |
| PM-M-06, PM-M-07, PM-M-08, PM-M-10, PM-M-11, PM-M-12 | none | partly 2, yes 4 |
| PM-F-06, PM-F-07, PM-F-08, PM-F-09 | none | partly 1, yes 3 |
| PM-H-03, PM-H-11 | none | yes 2 |
| PM-H-08 | none | yes 1 |
| PM-H-10 | none | yes 1 |
| PM-F-01 | PM-F-01 | yes 1 |
| PM-F-02 | none | yes 1 |
| PM-M-05 | none | partly 1 |
| PM-M-13 | none | yes 1 |

The pre-mortem's 33 findings: 3 blocking after the check, 28 real and 5 in part, none unreal.

**What was done with them** (decisions 128 to 130 and their notes), root by root of the table: PM-H-01, with PM-F-05 its root, proved with the real binary before any answer (75), fixed in code alone, by reading back what stayed on the disk after a case's files are written for gitleaks' side, so that P8's tables hold (decision 128, its note); PM-F-01 and PM-F-04 accepted in writing, decision 104's residual written as it is and the kit's number for `env_file` a floor in P10's README; PM-F-02 by procedure, a stop by recursion being the harness's, answered by decision 84, (4); the roots of the ids by position, of gitleaks' columns and their criteria, of `time`, of the forms that give no needle, of a finding in a name and of every end of the run, with PM-M-13, in decision 129 and its note, the day script counting its live child by a pattern that cannot match itself, rehearsed (95), with one rule for "ended"; the root of the typed commands (PM-M-06 to PM-M-12) by that day script, one route for the official rehearsals and the run, every check before a launch a stopping one, AC power among them, which also answers PM-M-05 (97, 99 and 114); and decision 130, the freeze pushed before the run (103). PM-H-08, the sentinels exercising neither the push mode nor a terms list, and PM-H-10, the frozen list's check, which the harness's sha256 covers by its closure, are list items named in no decision; they stay as their returns write them. The owner's first answer, three fixes in one round with the runner's placement, was revised before its green after two independent read-only readings of it, by the owner: the runner's change would have reopened decision 102 and passed decision 120's ceiling (decision 128, its note).

At the close, each pre-mortem worktree's findings file was compared with its committed return: the three lists equal whole; the checker's file differed in one field of one verdict of 33, PM-H-01's answer note, 36 characters longer than its last handback, a draft before its final message (notes-outputs, 123).

## The stop

One pass each, as [AGENTS.md](../../../AGENTS.md), 4.3 says: no second review nor second pre-mortem. A finding of the official rehearsals or of the run after the last whole list would have come to the owner as a question, decision 98 allowing no third list; none came.
