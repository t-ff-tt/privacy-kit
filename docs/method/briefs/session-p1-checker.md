# Brief: the checker of P1's first session

*Written on 2026-11-22, at 22:35, by `date`, at the close of P1's first session, by the narrow brief of decision 19's note of 19:34 ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6): it lists only the session's diff and the lines that diff cites.*

You are the checker of the small changes of the session that answered the owner's four questions (decisions 29 to 32) and closed P1's step 0. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The session's commits, from `82abdc9` to `HEAD`: `git log 82abdc9..HEAD` and `git diff 82abdc9 HEAD`. This diff is the only thing you read whole.
2. Outside the diff, only a line that the diff cites, and only that line or its paragraph, by `sed -n '<first>,<last>p' <file>`: never a whole file.

## The piece and its model (written beforehand)
What it promises: each change of the session is said the same way by every record it touches (DECISIONS.md, decisions 29 to 32; PLAN.md, sections 2.12, 3 and 7; the glossary; STATUS.md; START-HERE.md; P1's expectation, its step 0; step 0's report); each number of step 0's report matches the output it cites (`docs/method/P1/red-step0.txt`, `acceptance-step0.txt` and `provisional-hook.txt`); what the records say the code does, the code in the diff does (`tools/none_check.py`: which files it rewrites, that it rewrites only module-level functions, and its three ways to exit 1; the mutants' runner: a fresh bytecode folder per run; the three rewritten tests: literal expected values; the CI's new step; each of the eight new mutants' excerpt occurs once in its file and names a case that exists); and nothing in the diff carries a secret, a personal datum, an absolute path with a user name, an account name, anything about the owner's career, or anything of the blind reserve.
What it protects against: a record that contradicts another; a number its output does not support; a record that says the code does what it does not; a leak.
What stays out: the design's merit and the four answers, which the owner decided; the style of the English; the code's correctness beyond what the records claim, which the 37 tests and the 33 mutants cover; the provisional hook's own source, which lives outside the repository (its test's output is in the diff); and what the orchestrator's script already checked before this launch: each number of step 0's report against its three outputs, and the sums of the expectation's size, one of which it found wrong and which the expectation's note of 22:34 corrects. You never read the blind reserve, its copy or any agent's transcript, which nobody reads until P9.

## What to look for
1. The records against each other, inside the diff: decisions 29 to 32, PLAN.md, the glossary, STATUS.md, START-HERE.md, the expectation and the report.
2. Step 0's report against its outputs, for anything the script above did not cover (the wording of each claim).
3. The records' claims about the code, against the code in the diff.
4. The leak read, on the diff.

What blocks: a contradiction between records; a number its output does not support; a claim about the code that the code does not hold; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the diff and the lines it cites, in this repository; run read-only git commands (`git log`, `git show`, `git diff`) and `sed -n`. May not: read a whole file outside the diff; read anything outside this repository (the `.venv` and `.git/hooks` included); write any file; run a git command that writes; run the tests; use the network; launch another agent. The model and the effort: Sonnet 5.5, effort high, passed explicitly at the launch. The expected cost: 88 thousand tokens, computed before the launch from the bytes this brief lists (the diff, about 72 KB with this brief, and up to 15 KB of cited lines), by the line refitted on four checkers, 62 thousand plus 0.30 per byte, which missed each by up to a quarter: 66 to 110 thousand (an estimate; decision 19, its note of 20:04). The ceiling: 20 minutes, by `date`, run at the start; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus a field `file`, the repository file it is about: `text_excerpt` is the literal text of that file that the edit replaces, and appears only once in it; `source` is `<file>:<line>`; `source_excerpt` is literal, copied from the file, never from memory; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
