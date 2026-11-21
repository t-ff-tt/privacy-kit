# Brief: the checker of the session's small changes

*Sent on 2026-11-21, at the close of the session that wrote the plan, on commit `176f00e` ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6). A second part of the same launch, about the three notes of 2026-11-21 in the projects' decision, a planning document outside the repository, in Portuguese, stays outside it, with its findings.*

You are the checker of the small changes of the session that wrote the kit's plan. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The commit `176f00e` (`git show 176f00e`): the changes made after the plan's skeptic, at the owner's approval.
2. The owner's approval, as the orchestrator recorded it in [DECISIONS.md](../../DECISIONS.md): decision 25, and the dated notes below decisions 10 (two notes), 12, 15, 16 and 19.
3. [docs/method/facts-before-reserve.md](../facts-before-reserve.md): the facts checked before the blind reserve, with their sources.
4. [docs/PLAN.md](../../PLAN.md), [docs/GLOSSARY.md](../../GLOSSARY.md), [docs/STATUS.md](../../STATUS.md) and [docs/START-HERE.md](../../START-HERE.md).

## The piece and its model (written beforehand)
What it promises: each change of the owner's approval (decision 25 and its notes) is carried by PLAN.md where it applies, and nothing in the records contradicts it; the plan's rules for the phone, the alphanumeric CNPJ and the tokens say what the facts' record says; each number is marked as an estimate or has a source, and each sum adds up; and nothing carries a secret, a personal datum, an absolute path with a user name, an account name, another project of the owner's, or anything about the owner's career.
What it protects against: an adjustment lost or changed between the approval and the plan; a rule that differs from its source; a wrong sum; a leak.
What stays out: the design's merit, which the owner decided; the style of the English; what the plan's skeptic already checked, unless the commit changed it.

## What to look for
1. Each note's change, in PLAN.md: present, partial or missing.
2. The rules against the facts' record: the phone's digits, the CNPJ's weights and letters, the token prefixes and what stays out of the reserve's cases.
3. The numbers: the cost's sums in PLAN.md, 5, recomputed, with the two researchers.
4. Contradictions between PLAN.md, DECISIONS.md, the glossary, STATUS.md and START-HERE.md.
5. The leak read.

What blocks: an adjustment missing or changed; a rule that differs from its source; a wrong sum; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the sources above, and run read-only git commands. May not: write any file, run a git command that writes, use the network, or launch another agent. The model and the effort: Sonnet 5.5, effort high. The expected cost: 30 to 60 thousand tokens (estimate). The ceiling: 20 minutes, by `date`; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`, with each finding in the format of [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`; `text_excerpt` appears only once in its file, and `source_excerpt` is literal, at the cited `<file>:<line>`. A claim without a literal excerpt goes in as "to be validated".
