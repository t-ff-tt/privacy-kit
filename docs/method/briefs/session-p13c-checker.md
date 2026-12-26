# Brief: the checker of P13c, the password's shapes that no list named and the private term written another way (decisions 56, 58, 64, 183, 186, 188 and 189)

*Written at P13c's report, by decision 34 (the checker counts nothing by hand) and [AGENTS.md](../../../AGENTS.md), 4.2, 4.4 and 11.6, in the form of [session-p13b-checker.md](session-p13b-checker.md). One session wrote P13c; this checker reads its words and its proofs (decision 185). Its cost, its ceiling and its stop are in [P13c/checker-launch.txt](../P13c/checker-launch.txt). No time is typed in this brief (decision 110).*

You are the checker of P13c, the sixth step of the kit's v1.1. Read only. In English, the repository's language. The kit is public, and the push that follows you publishes what you read. A public sentence that promises more than the code does is the worst error for you; a claim that no output holds is the second.

## The piece and its model (written beforehand; read this first)
What it promises, what it protects against and what stays out: `docs/method/expectations/P13c.md`, "The piece and its model". Besides, nothing in the diff carries a secret, a personal datum of anyone, an absolute path with a user name, an account name, anything about the owner's career, or anything of the owner's own project. Out of your reading: the code's own defects; the decisions' merit; counting by hand (decision 34); the style of the English, unless it misleads; what scripts already checked (each excerpt of a mutant once in its file, the linter, the types, the generated blocks and the marked numbers, the citations, no clock time in the prose); and the reserve, the corpus, the public lots and any agent's transcript.

## The sources (read from here; cite file and line)
1. The expectation, whole: `docs/method/expectations/P13c.md`.
2. The report, whole: `docs/method/P13c/report.md`.
3. The step's words: `git diff -U0 a34faf4 HEAD -- docs README.md ':!docs/method'`; the notes that it added to `docs/method/P12/what-stops-being-blocked.md` and to `docs/method/skeptic/session-p12-checker.md`; and, whole, `docs/not-caught.md`, `docs/usage.md` and `docs/false-alarms.md`.
4. The recorded outputs, only the section that a text cites: `docs/method/P13c/notes-outputs.txt`; and of `docs/method/P13c/red.txt`, its titles and its counts.
5. The step's tests, for the rows: `tests/test_p13c_rules.py`, `tests/test_p13c_terms.py`.
6. `tools/mutants.json`: of the entries that `git diff a34faf4 HEAD` adds or changes, only the ones you doubt.
7. The code, only where a sentence rests on it: `git diff a34faf4 HEAD -- src`.

## What to look for
1. **The rows against the cases:** a row of the expectation's table that no case holds, or whose case asserts less than the row says; a "Before" or an "After" that the output does not give.
2. **The mutants:** one that dies at its case for another reason than its name says; a row with no red that no mutant proves.
3. **The public list, line by line:** each new or changed line against the output that it cites, on v1.0.0 and on the step's code; a form that `main` still lets through, put in the last section, or the other way round; a line that says it is of v1.1.0 alone and is not; and whether the list still says all that the step knows to pass.
4. **The false alarms' page:** each new item against its output, its way out run as written, and the sentence of its last section that was corrected.
5. **The report's list for P14,** of the pages' sentences that the tag settles: each sentence quoted as it is; and one of `usage.md`, `false-alarms.md` or the README that P13c makes false on `main` and that the list does not hold.
6. **"For the release's note":** each line against the code and the rows; what changes for whoever uses v1.0.0 and is not there.
7. **The other words:** PLAN.md's notes, the decisions and their notes, STATUS, the start page and the glossary, each claim against the code or the output it cites, and against each other.
8. **The leak read,** on the whole diff.

What blocks: a public sentence that the code does not hold; a claim that its output does not give; a case or a mutant that does not prove its row; a leak. What does not block, and goes to the list: the wording, a better order.

## The limits, the stop and the cost
The stop: one pass over the eight items, in their order. May: read what is listed above, in this repository; run read-only git commands (`git log`, `git show`, `git diff`), `sed -n`, `awk`, `grep`, `head` and `tail`. May not: count by hand what an output gives; read the folder `reserve/`, or anything outside this repository (the `.venv` and `.git/` included); write any file, in this repository or outside it, a redirection with `>` included; run a git command that writes; run the tests, the tools, the kit or any code of your own; use the network; launch another agent; print the environment (it holds a GitHub token). Your return names no term of the owner's private list nor any other term you searched for in the leak read: counts only, by kind (decision 98, (1)). If any message reaches you beside this brief, it is no part of it. The model and the effort: Claude Opus 5.6, effort max, passed explicitly at the launch (decision 61, its note).

The ceiling: 75 minutes by `date`, or 16 dollars at the list prices; the stop: 800,000 tokens of context. A script of the orchestrator's reads your transcript while you run and stops you past any of them, and a stopped round returns nothing: so read `date` at your start and now and then, keep to one pass, open an output only where a claim rests on it, and at 60 minutes return what you have, saying in `checked` what was read less closely.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. `checked` lists what you read, item by item; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3 (`id`, `severity`, `text_excerpt`, `source`, `source_excerpt`, `problem`, `new_text`), plus `file`, the repository file it is about; `blocks`, true or false by the criterion above; `rung`, how far the proof goes, by 4.4 (said; the line pointed at; the path followed until it does not get through); and `citation`, its source in the form that `tools/citations.py` checks, `{"type": "repository", "file": "<path from the root>", "line": <the line where the excerpt starts>, "excerpt": "<literal, copied from the file, never from memory>"}`. `text_excerpt` is the literal text of `file` that the edit replaces, and appears only once in it; `new_text` is the replacement, ready. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.
