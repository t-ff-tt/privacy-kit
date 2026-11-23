# Brief: the checker of P1's session, the generators

*Written on 2026-11-23, at 04:51, by `date`, at P1's close, by the narrow brief of decision 19's note of 19:34 ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6): it lists only the session's diff, less what a script already checked, and the lines that diff cites.*

You are the checker of the small changes of the session that wrote and closed P1: the check digits, the planted and the clean generators, their freeze and the counts' script. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The session's commits, from `271e820` to `HEAD`: `git log 271e820..HEAD` and `git diff 271e820 HEAD -- . ':!docs/method/P1/acceptance.txt' ':!docs/method/P1/red.txt' ':!docs/method/P1/close-checks.txt' ':!tools/mutants.json'`. This diff is the only thing you read whole.
2. Outside the diff, only a line that the diff cites, and only that line or its paragraph, by `sed -n '<first>,<last>p' <file>`: never a whole file.
3. The four files left out of the diff were checked by a script of the orchestrator's before this launch, and its output is `docs/method/P1/close-checks.txt`: each number of P1's report against the output it cites (the red run, the acceptance), each new mutant's excerpt once in its file with its case defined, each link of the changed records, each decision cited by number, and the expectation's known answers K1 to K7, their sums recomputed apart from `evaluation/digits.py`. Read only the last line of that file, by `tail -1`, and do not redo those checks.

## The piece and its model (written beforehand)
What it promises: each change of the session is said the same way by every record it touches (P1's part of `docs/method/expectations/P1.md`, with its notes; `docs/method/P1/report.md`; PLAN.md's notes in 2.12 and in section 3; decision 14's note; the glossary's two new terms; STATUS.md; START-HERE.md); what the records say the code does, the code in the diff does: the planted set in the blind reserve's interface, with every field that can hold a value masked and the expected result naming files by index; the edges of PLAN.md 4.4 that the expectation lists, kept away from, for a sample of them that you choose and name; the clean set's traps, each passing by a line of PLAN.md 2.2 as the expectation says; the freeze over the five files, written by a command, and its check's three ways to exit 1; the counts' script printing only counts and digests; and nothing in the diff carries a secret, a personal datum, an absolute path with a user name, an account name, anything about the owner's career, or anything of the blind reserve.
What it protects against: a record that contradicts another; a record that says the code does what it does not; a leak.
What stays out: the design's merit, which the plan and the owner decided; the style of the English; the code's correctness beyond what the records claim, which the 72 tests and the 78 mutants cover; what the script above checked; and the blind reserve, its copy and any agent's transcript, which nobody reads until P9.

## What to look for
1. The records against each other, inside the diff.
2. The records' claims about the code, against the code in the diff.
3. The leak read, on the diff.

What blocks: a contradiction between records; a claim about the code that the code does not hold; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the diff and the lines it cites, in this repository; run read-only git commands (`git log`, `git show`, `git diff`), `sed -n` and `tail -1`. May not: read a whole file outside the diff; read anything outside this repository (the `.venv` and `.git/hooks` included); write any file; run a git command that writes; run the tests or the generators; use the network; launch another agent. The model and the effort: Sonnet 5.5, effort high, passed explicitly at the launch. The expected cost: 102,945 to 107,445 tokens, computed before the launch from the bytes this brief lists. *(Note of 05:01, by `date`, the session's checker, C-02: the launched brief carried this sentence; this file had said that the number was in the launch's record, which holds its derivation, by the line refitted on four checkers, 62 thousand plus 0.30 per byte.)* The ceiling: 25 minutes, by `date`, run at the start; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`, the repository file it is about: `text_excerpt` is the literal text of that file that the edit replaces, and appears only once in it; `source` is `<file>:<line>`; `source_excerpt` is literal, copied from the file, never from memory; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
