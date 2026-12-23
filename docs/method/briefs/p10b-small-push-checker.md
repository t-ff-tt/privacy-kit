# Brief: the checker of P10b's small push, the four texts and the credit line, decision 159

*Written at the small push's acceptance, by [AGENTS.md](../../../AGENTS.md), 4.2, 4.4 and 11.3, and decision 34 (the checker counts nothing by hand). Its cost, its ceiling and its stop are in [P10b/checker-launch.txt](../P10b/checker-launch.txt). No time is typed in this brief (decision 110).*

You are the checker of four short texts and one line. Read only. In English, the repository's language. The kit is public: whoever follows a wrong step of these texts loses a commit, a hook, or the protection they think they have.

## The sources (read from here; cite file and line)
1. The texts: in `docs/usage.md`, the sections "The private terms list", "Beside a hook you already have" and "Taking the kit out", the line after "The exit codes" that links a whole-file exception, and the page's first paragraph; in `docs/false-alarms.md`, the section "A whole file" and what stands before it; in `docs/how-it-was-made.md`, the paragraph that starts "The README's order started from".
2. The code they speak of, v1.0.0's, unchanged since: `src/privacy_kit/terms.py`, `src/privacy_kit/exceptions.py`, `src/privacy_kit/install.py`, whole; `src/privacy_kit/cli.py`, only `load`'s callers, `review_line`, `content_of`, `check`, `pushed`, `history` and `message`, by `grep -n` and `sed -n`.
3. Every step of the texts as it ran: `docs/method/P10b/notes-outputs.txt`, sections 70, 71 and 73, found by `grep -n '^## '`.
4. What was asked: `docs/DECISIONS.md`, decision 159; `docs/method/expectations/P10b.md`, its last section, L; `docs/method/skeptic/p10b-reader.md`, F01, F03, F04 and F15.

## The piece and its model (written beforehand)
What it promises: a newcomer who follows a text to the letter, on macOS or Linux, gets what it says, on v1.0.0; no sentence says more than the code does or than a run shows; and each text answers its finding. What it protects against: a step that fails, that leaves the reader less protected than they believe, or that deletes what is not the kit's; a condition left out. What stays out: the drawing and its code, which scripts and tests hold; any change in `src/`; what v1.1's block still decides (how to update the kit, the oldest Git, entering a repository with a history, the exceptions list that only grows); the style of the English, unless it misleads.

## What to look for
1. Follow each of the four texts from its first line to its last, as someone who has never seen the kit, once on macOS and once on Linux (the owner): what they would type, in which folder, and what they would have at the end. A command that exists on only one of the two, or that behaves otherwise there, and a step that deletes more than it says, are findings.
2. Each sentence against the code or the run that holds it: one with neither, or wider than it, is a finding.
3. Each command, read as a shell reads it: its quotes, its paths, the folder it must run in, what it does when a file is not there, and whether it can delete or replace something that is the reader's.
4. A common case that a text answers wrongly: a linked worktree, a path with a space, a hook that is not a shell script, a `core.hooksPath` set for the whole machine, a home with another name.
5. The texts against each other and against the rest of the two pages, `docs/not-caught.md` and the README.
6. The leak read, over the texts and the sections 71 and 73 of the outputs: a real person's datum, a home path, a private term's shape.

What blocks: a step that does not do what its text says, on macOS or on Linux; a step that deletes more than it says; a sentence the code contradicts; a loss of the reader's file or protection that the text does not say; a leak. What does not block, and goes to the list: the wording, a better order, a missing convenience.

## The limits, the stop and the cost
The stop: one pass over the six items; 30 minutes, or 8 dollars, whichever comes first. May: read what is listed above, in this repository; run read-only git commands, `sed -n`, `awk`, `grep`, `head` and `tail`. May not: run any command of the texts, nor the kit; read `reserve/`, `.git/`, `.venv`, or anything outside this repository, the home folder included; write any file; use the network; launch another agent; name a term searched for in the leak read (decision 98): the category alone. The model and the effort: Claude Opus 5.6, max. The expected cost: 2.5 to 5 dollars and 10 to 20 minutes, an estimate. Near the ceiling, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. `checked` lists what you read, item by item. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3 (`id`, `severity`, `text_excerpt`, `source`, `source_excerpt`, `problem`, `new_text`), plus `file` and `blocks`, true or false by the criterion above. A claim without a literal excerpt goes to `doubts`, "to be validated".
