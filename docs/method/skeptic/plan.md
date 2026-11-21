# The plan's skeptic

*One pass, read only, on 2026-11-21, launched at 17:55, by `date`; Opus 5.5, at effort high. The brief: [plan-skeptic.md](../briefs/plan-skeptic.md), on the plan's draft, commit `fe03468`. The cost: 153 thousand tokens and about 8 minutes (it ran `date` at 17:55:41 and ended at about 18:02), against an estimate of 150 to 300 thousand tokens and a ceiling of 40 minutes. Its raw return is [plan.json](plan.json).*

*Each excerpt was checked by code before use ([AGENTS.md](../../../AGENTS.md), 4.4 and 4.7): the coverage's 70 entries, the record's 68 items and its 2 adjustments, each given once, with each excerpt on its cited line; and the 13 findings, each text it replaces occurring once in its file, and each source's excerpt at its cited line. All passed. Its one citation outside the brief's sources, the base skeptic's cost in [base.md](base.md), line 3, was checked by code too. The fixes went in by script, each against its file's sha256, at 18:06, by `date`; the draft stays in commit `fe03468`.*

**The coverage:** 64 items present, 3 partial (Q7, Q15 and Q28, fixed by S-05, S-06 and S-01 to S-04), 3 superseded (A6, B1 and C1, which the plan does not carry as live), and none missing.

| Id | Severity | Where | What was wrong | What was done |
|---|---|---|---|---|
| S-01 | medium | DECISIONS.md, 19 | the decision did not carry Q28's numbers, nor its rule for the pre-flight and P9's pre-mortem, while PLAN.md, 3, cited its 10 to 14 sessions | fixed |
| S-02 | medium | PLAN.md, 5 | Q28's general pre-flight rule and P9's pre-mortem were missing | fixed, with R's pre-flight named beside it |
| S-03 | low | PLAN.md, 5 | the reviewer's "read only, in a worktree of its own, applying the patch by its sha256" was missing | fixed |
| S-04 | low | PLAN.md, 5 | the leak skeptic's "read only" was missing | fixed |
| S-05 | medium | PLAN.md, 2.3 | the 2 s and the 1 MiB were not marked as estimates, nor as measured in P2 on the kit's repository | fixed |
| S-06 | low | PLAN.md, 1 | Q15's "measured on the kit's repository" was missing | fixed |
| S-07 | medium | PLAN.md, 9 | fifteen additions of the plan beyond the interview's record were not listed | in part: they are listed now, with their source where they had one (the earlier promise, 2A; the projects' decision, 4.1). Two were in the interview after all: `kit status` and the unreadable file in review were in Q1 as it was sent, which the record had given in short, so the record's Q1 was completed. The main session at max comes from E7 and the owner's own setting, so it is not listed. |
| S-08 | low | DECISIONS.md, 14 | the planted generator's own check digits were given as the owner's decision, while PLAN.md, 9, lists them as an addition | fixed |
| S-09 | low | DECISIONS.md, 21 | the why and what was discarded were missing | fixed, in the orchestrator's wording |
| S-10 | low | DECISIONS.md, 22 | what was discarded was missing | fixed |
| S-11 | low | DECISIONS.md, 23 | what was discarded was missing | fixed: no alternative was put to the owner |
| S-12 | low | DECISIONS.md, 24 | what was discarded was missing | fixed |
| S-13 | low | PLAN.md, its header | "its skeptic checked it" was not yet true on the draft | fixed by making it true: the header now links to this record |

**The doubts, and what was done with them:**
- The leak read found nothing to remove. The references to "the flagship" and to "the metrics project's database" are to the portfolio's own projects, and not to the owner's own project, which no record names: kept.
- The $12 that GitHub Free includes had no source in the plan: it now cites GitHub's page on the billing of Actions, checked on 2026-11-21.
- The base skeptic's cost, cited from [base.md](base.md): checked by code, on its line 3; 211 against 150 is 41% more.
- The sums were all right, except the alternative's checkers: 6 to 8, against the 5 to 6 sessions without a reviewer. Fixed to 5 to 6, with its sum; and the plan's skeptic now counts at the 153 thousand it used.
- Q8's measure of the false alarm on the clean set, which Q22's corpus replaced for the context word: read as consistent, as the skeptic did; no change.
- "False alarm" used for a hit in a real repository: the glossary's definition now covers both places.
- "The orchestrator never searches the machine folder", against P5 and P8, which work inside it: narrowed to `reserve/` and to the folder as a whole.
- The reserve's agent would read, through this repository, the quotes of the attempt of 2026-11-17: what it reads is now only the promise (PLAN.md, 4.1), and PLAN.md, 9, lists this for the owner's approval.
- The Portuguese excerpts in PLAN.md, 4.3: the owner's decision B0, with an English translation beside them; kept.
- "The reader is written before the freeze", read as the code freeze: right; no change.
- Q29's "redone at the end of the plan": the title of PLAN.md, 6, now says that it is the list as the plan leaves it, checked against the code in P10.
