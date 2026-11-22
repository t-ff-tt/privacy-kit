# Brief: the checker of P0's session

*Written on 2026-11-22, at 19:58, by `date`, at the close of P0's session, by the narrow brief of decision 19's note of 19:34 ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6): it lists only the session's diff and the lines that diff cites.*

You are the checker of the small changes of the session that wrote the kit's P0, the skeleton. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The session's commits, from `6f88ea1` to `HEAD`: `git log 6f88ea1..HEAD` and `git diff 6f88ea1 HEAD`. This diff is the only thing you read whole.
2. Outside the diff, only a line that the diff cites, and only that line or its paragraph, by `sed -n '<first>,<last>p' <file>`: never a whole file.

## The piece and its model (written beforehand)
What it promises: each change of the session is said the same way by every record it touches (DECISIONS.md, PLAN.md, the glossary, STATUS.md, START-HERE.md, P0's expectation and P0's report); each number of P0's report matches the output it cites (`docs/method/P0/red.txt` and `acceptance.txt`); what the records say the code does, the code in the diff does (the exit codes 0 to 4; a finding wins over review; one finding per line of one place, with the set of its types; lines split at `\n` only; the two review reasons; no rule, exit 4; the two pytest flags in the `pyproject` and in the CI); and nothing in the diff carries a secret, a personal datum, an absolute path with a user name, an account name, anything about the owner's career, or anything of the blind reserve beyond what its brief and its return already hold.
What it protects against: a record that contradicts another; a number its output does not support; a record that says the code does what it does not; a leak.
What stays out: the design's merit, which the owner decided; the style of the English; the code's correctness beyond what the records claim, which the 31 tests and the 25 mutants cover; and what the orchestrator's script already checked before this launch: the line citations into `docs/method/briefs/reserve.md` and into pytest's own files, the two doubts quoted word for word, the expectation's 31 cases and 25 mutants against the suite and the list, the size by piece, and the cost's sums. You never read the blind reserve, its copy or any agent's transcript, which nobody reads until P9.

## What to look for
1. The records against each other, inside the diff: decision 9's note, decision 16's note, decision 19's three notes, PLAN.md (2.4, 3, 4.1, 4.4 and 5), the glossary, STATUS.md, START-HERE.md, the expectation and the report.
2. P0's report against `red.txt` and `acceptance.txt`: each count, each exit code, each verdict.
3. The records' claims about the code, against the code in the diff.
4. The leak read, on the diff.

What blocks: a contradiction between records; a number its output does not support; a claim about the code that the code does not hold; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the diff and the lines it cites, in this repository; run read-only git commands (`git log`, `git show`, `git diff`) and `sed -n`. May not: read a whole file outside the diff; read anything outside this repository (the `.venv` included); write any file; run a git command that writes; run the tests; use the network; launch another agent. The model and the effort: Sonnet 5.5, effort high, passed explicitly at the launch. The expected cost: 86 to 91 thousand tokens, computed before the launch from the bytes this brief lists (the diff, 117 KB, this brief and up to 15 KB of cited lines), by the line fitted on the three checkers so far (an estimate; decision 19, its note of 19:34). The ceiling: 20 minutes, by `date`, run at the start; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`, the repository file it is about: `text_excerpt` is the literal text of that file that the edit replaces, and appears only once in it; `source` is `<file>:<line>`; `source_excerpt` is literal, copied from the file, never from memory; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
