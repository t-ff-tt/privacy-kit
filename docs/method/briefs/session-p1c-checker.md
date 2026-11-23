# Brief: the checker of P1c's session, the check of citations

*Written on 2026-11-23, at 09:08, by `date`, at P1c's close, by decision 34 (the checker counts nothing by hand) and the narrow brief of decision 19's note of 19:34 ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6): it lists only the session's diff, less what a script already checked, the recorded outputs whose numbers the records cite, and the lines the diff cites.*

You are the checker of the small changes of the session that wrote P1c, the check of citations by type, and its step 0b, the K7 example at its two sources. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The session's commits, from `36a2ffb` to `HEAD`: `git log 36a2ffb..HEAD` and `git diff 36a2ffb HEAD -- . ':!docs/method/P1c/acceptance.txt' ':!docs/method/P1c/close-checks.txt' ':!docs/method/P1c/citations.json' ':!docs/method/P1c/red.txt' ':!docs/method/P1c/k7-sources.txt' ':!tools/mutants.json'`. This diff is the only thing you read whole.
2. The recorded outputs, which hold every number the records write about the code: `docs/method/P1c/red.txt` and `docs/method/P1c/k7-sources.txt`, whole; the final tree's acceptance, only its section 9, by `awk '/^# 9\./{p=1} p' docs/method/P1c/acceptance.txt`; and `docs/method/P1c/close-checks.txt`, whole, which holds the step's own tool run on the report's 23 citations (each number of the report against the line of the output it cites, all `ok`), the tests and the mutants counted step by step, and the mechanical checks of the changed records (each relative link, each decision cited, the expectation's mutants against the list). Do not redo what that file checked.
3. Outside the diff, only a line that the diff cites, and only that line or its paragraph, by `sed -n '<first>,<last>p' <file>`: never a whole file.

## The piece and its model (written beforehand)
What it promises: each number written in the session's records (the report, the expectation and its notes, decision 35, PLAN.md's note in section 3, STATUS.md, START-HERE.md, the facts' note of 06:47, the glossary's two terms) is the number that a recorded output gave; each record says the same thing as the others; what the records say `tools/citations.py` does, its code in the diff does (the four types and their rules; what it prints and never prints; the confinement to the repository; http and https only; the size and time limits; a PDF failing); and nothing in the diff carries a secret, a personal datum, an absolute path with a user name, an account name, anything about the owner's career, or anything of the blind reserve. The base `12ABC34501DE` and its digits `35` are written apart on purpose, never whole: they are the public example of the Receita and of Serpro.
What it protects against: a number in a record that no output gave; a record that contradicts another; a record that says the code does what it does not; a leak.
What stays out: counting anything by hand (the tests, the cases, the mutants, the lines, the citations: the outputs above give them, decision 34); the design's merit, which the plan and the owner decided; the style of the English; the code's correctness beyond what the records claim, which the 119 tests and the 105 mutants cover; what the close's checks above checked; and the blind reserve, its copy and any agent's transcript, which nobody reads until P9.

## What to look for
1. Each number in the session's records, against the recorded output that gives it; a number that no output gives is a finding.
2. The records against each other, inside the diff.
3. The records' claims about `tools/citations.py`, against its code in the diff.
4. The leak read, on the diff.

What blocks: a number with no output behind it, or another than the output's; a contradiction between records; a claim about the code that the code does not hold; a leak. What does not block (it goes to the list): the wording.

## The limits, the stop and the cost
The stop: one pass. May: read the diff, the outputs and the lines listed above, in this repository; run read-only git commands (`git log`, `git show`, `git diff`), `sed -n`, `awk` and `tail`. May not: count by hand what an output gives; read a whole file outside the diff and the outputs above; read anything outside this repository (the `.venv` and `.git/hooks` included); write any file; run a git command that writes; run the tests, the tools or the generators; use the network; launch another agent. The model and the effort: Sonnet 5.5, effort high, passed explicitly at the launch. The expected cost: the number computed before the launch from the bytes this brief lists, in the launch's record. The ceiling: 25 minutes, by `date`, run at the start; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus two fields: `file`, the repository file it is about; and `citation`, its source in the form that `tools/citations.py` checks, `{"type": "repository", "file": "<path from the root>", "line": <the line where the excerpt starts>, "excerpt": "<literal, copied from the file, never from memory>"}`. `text_excerpt` is the literal text of `file` that the edit replaces, and appears only once in it; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
