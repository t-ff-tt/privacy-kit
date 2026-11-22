# Brief: the checker of the small changes of R's session

*Sent on 2026-11-21, at 22:49, by `date`, at the close of the session of the blind reserve, on commit `d4e3c2d` ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6).*

You are the checker of the small changes of the session that wrote the kit's blind reserve. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The session's five commits, `85df30c..d4e3c2d` (`git log` and `git diff` over that range): the iCloud copy and decision 26; the copy's own folder and upload check; the two briefs; the pre-flight's findings with the owner's answers; and the reserve, frozen.
2. [docs/DECISIONS.md](../../DECISIONS.md): decision 16, with its notes of 20:37, 20:56, 21:42, 21:58 and 22:45; decision 19, its note of 22:45; decisions 26 and 27.
3. [docs/PLAN.md](../../PLAN.md): 2.2, 2.3, 4.1, 4.3, 4.4, 5 and 7, and its header.
4. The step's records: [docs/method/R/report.md](../R/report.md), [checks.txt](../R/checks.txt) and [return.json](../R/return.json); the pre-flight's, [docs/method/skeptic/reserve-preflight.md](../skeptic/reserve-preflight.md) and its `.json`; the two briefs, [reserve.md](reserve.md) and [reserve-preflight.md](reserve-preflight.md); [docs/method/facts-before-reserve.md](../facts-before-reserve.md), 4.
5. [docs/STATUS.md](../../STATUS.md), [docs/START-HERE.md](../../START-HERE.md) and [docs/GLOSSARY.md](../../GLOSSARY.md).

## The piece and its model (written beforehand)
What it promises: each change of the session is carried the same way by every record (PLAN.md, DECISIONS.md, STATUS.md, START-HERE.md, R's report and the pre-flight's record); each number has a source or is marked as an estimate, and each sum and each account adds up; each claim of R's report and of the pre-flight's record matches the output it cites (`checks.txt`, `return.json`, the commits); and nothing carries a secret, a personal datum, an absolute path with a user name, an account name, anything about the owner's career, or anything of the reserve beyond its files' names and sha256.
What it protects against: a record that contradicts another; a wrong number or sum; a claim without its source; a leak.
What stays out: the design's merit, which the owner decided; the style of the English; the pre-flight's findings themselves, whose excerpts were checked by code; and the reserve: you never read its folder, its copy in iCloud Drive or the agents' transcripts, which nobody reads until P9.

## What to look for
1. The records against each other: decision 16's notes, PLAN.md (4.1, 4.3, 4.4, 7), STATUS.md, START-HERE.md and R's report.
2. The numbers: PLAN.md, 5, the sum after R, recomputed from its table; decision 19's note of 22:45, its account of the 4 weeks, recomputed; R's report against `checks.txt` and `return.json` (the files, the cases, the times, the tokens).
3. PLAN.md, 4.4, against `return.json`: each of the 19 doubts present, shortened without a change of meaning, with a step that implements its rule.
4. The CPF's rule in PLAN.md, 2.2, against the facts' record, 4; the brief's line numbers against PLAN.md as it was at `bb6d2bd` (`git show bb6d2bd:docs/PLAN.md`), the version the brief was generated against.
5. The leak read.

What blocks: a contradiction between records; a wrong number or sum; a claim its cited output does not support; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the files of this repository and run read-only git commands (`git log`, `git show`, `git diff`). May not: read anything outside this repository (the machine folder, iCloud Drive, the owner's configuration and the agents' transcripts included); write any file; run a git command that writes; use the network; launch another agent. The model and the effort: Sonnet 5.5, effort high, passed explicitly at the launch. The expected cost: 30 to 60 thousand tokens (an estimate; the last checker used 108 thousand). The ceiling: 20 minutes, by `date`, run at the start; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`, with each finding in the format of [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`, the repository file the finding is about: `text_excerpt` is the literal text that the edit replaces, and appears only once in that file; `source` is `<file>:<line>`; `source_excerpt` is literal, copied from the file, never from memory; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
