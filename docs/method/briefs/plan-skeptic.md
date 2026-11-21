# Brief: the plan's skeptic

*Sent on 2026-11-21, at 17:55, by `date`, on the plan's draft, commit `fe03468`. The owner asked for it at the confirmation of the plan's interview ([plan-interview.md](../plan-interview.md), E6).*

You are the skeptic of the privacy kit's plan. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. [docs/method/plan-interview.md](../plan-interview.md): the record of the plan's interview, with the owner's points (A1 to A7, B0 to B9, C1, C3, C5 to C7, C9, D1 to D3), the 35 questions with their answers (Q1 to Q35, plus the two adjustments given with round 1) and the confirmation's precisions (E1 to E7). Each item is the owner's decision, with its adjustment; an item marked "superseded" was replaced by the later item it names.
2. [docs/PLAN.md](../../PLAN.md): the plan.
3. [docs/DECISIONS.md](../../DECISIONS.md): decisions 1 to 5, of the base, and 6 to 24, from the interview.
4. [AGENTS.md](../../../AGENTS.md): the method, whose sections 0 to 11 and 13 are a translation not under review here, and its section 12, about the kit, updated with the plan.
5. [docs/GLOSSARY.md](../../GLOSSARY.md), [docs/STATUS.md](../../STATUS.md), [docs/START-HERE.md](../../START-HERE.md), [README.md](../../../README.md) and [docs/method/README.md](../README.md).

## The piece and its model (written beforehand)
What it promises: PLAN.md carries every decision of the interview's record, with its adjustment, as the owner gave it, and nothing that contradicts it; what it adds beyond the record is listed in its section 9; DECISIONS.md records each decision with its date, who decided, the why, what was discarded and what would reopen it ([AGENTS.md](../../../AGENTS.md), 5 and 11.4); the records agree with each other; each number is marked as an estimate or has a source, and each sum adds up; and nothing in them carries a secret, a personal datum, an absolute path with a user name, an account name, another project of the owner's, or anything about the owner's career.
What it protects against: a decision lost or changed between the interview and the plan; a plan that contradicts its decisions, section 12 or the glossary; a wrong sum; a leak.
What stays out: the design's merit, which the owner decided in the interview (a better design is a doubt, not a finding); the style of the English, when it does not change the meaning; the method's translation ([AGENTS.md](../../../AGENTS.md), 0 to 11 and 13); the code, which does not exist yet.

## What to look for
1. **Coverage, item by item:** for every item of the record, in its order, whether [PLAN.md](../../PLAN.md) (and, for a decision, [DECISIONS.md](../../DECISIONS.md)) carries it, with its adjustment: "present"; "partial", when part of it is missing or changed (say what); "missing"; or "superseded", when the record marks it so (then check that the plan does not carry it as live).
2. **Contradictions:** PLAN.md against DECISIONS.md, section 12 of AGENTS.md, the glossary, STATUS.md, START-HERE.md and the README; a term used against the glossary; a cross-reference that points to the wrong section or decision.
3. **The numbers:** each estimate marked; each sum recomputed (the steps' lines and sessions in PLAN.md, 3; the agents' tokens in PLAN.md, 5).
4. **The records' format:** each decision with the parts that AGENTS.md, 11.4, asks for.
5. **The leak read:** anything that the model's promise above excludes.

What blocks: an item of the record missing, partial or changed in PLAN.md; a contradiction between the records; a wrong sum; a leak. What does not block (it goes to the list): the wording, the style, a clearer way to say the same thing.

## The limits, the stop and the cost
The stop: one pass. May: read the sources above. May not: write any file, run a git command that writes, use the network, read anything outside this repository, or launch another agent. The model and the effort: Opus 5.5, effort high. The expected cost: 150 to 300 thousand tokens (estimate). The ceiling: 40 minutes, by `date` (run it at the start); past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "coverage": [...], "findings": [...], "doubts": [...]}`.
- `checked`: the files you read.
- `coverage`: one entry per item of the record, in its order: `{"item": "Q7", "status": "present | partial | missing | superseded", "plan": "<file>:<line>", "plan_excerpt": "<literal text of that line that carries the item, at most 200 characters>", "note": "<for partial or missing: what is missing or changed>"}`. The excerpt has to be on the cited line, letter by letter, because a script checks it; an entry without one counts as "to be validated".
- `findings`: each one in the format of [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`, the repository file the finding is about: `text_excerpt` is the literal text of that file that the edit replaces, and it appears only once in that file; `source` is `<file>:<line>`; `source_excerpt` is literal, copied from the file, never from memory; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated".
- `doubts`: anything else, as text. A doubt goes here, never in a message in the middle of the round.
