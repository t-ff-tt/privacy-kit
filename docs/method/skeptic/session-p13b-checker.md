# The checker of P13b

*Written by the orchestrator, no time typed (decision 110). The checker's brief is [briefs/session-p13b-checker.md](../briefs/session-p13b-checker.md), and its launch, with its cost, its ceiling and its stop, [P13b/checker-launch.txt](../P13b/checker-launch.txt); its return, taken from its transcript by a script, word for word but for one phrase of its leak read, written "a subject of the owner's private life", as decision 151 does: [session-p13b-checker.json](session-p13b-checker.json). Each excerpt it quotes was found once in its file, and each citation on its line, by a script. The blind reviewer read the code at the same time, and the triage of the two is one: the reviewer's table is in [P13b/review.md](../P13b/review.md). Each finding was proved again here before anything changed ([P13b/notes-outputs.txt](../P13b/notes-outputs.txt), 45 to 52).*

**19 findings, 0 high, 9 medium, 10 low, 17 of them blocking by its brief; and 9 doubts. No leak. Every finding held.** All are of text, of a test or of a mutant, and are mended in the commit of this record, but for one docstring, which goes with the code's.

| # | Severity | What it found | Proved here | Done |
|---|---|---|---|---|
| C-01 | medium | the public list says that `main` stops an empty `HOME`, which it does not: it reads the account's own list | yes, by the code and the row D10 | the line says what `main` does |
| C-02 | medium | the public list says that v1.0.0 leaves "a letter or two" beside a bracket; it leaves more | yes, by section 10's own lines | the line says what is left, and cites 10 too |
| C-03 | low | the public list leaves out a relative `HOME` and the folder above the home, and calls a list in UTF-16 missing | yes, on v1.0.0 itself, on Python 3.13 and on 3.15 (45) | the three said |
| C-04 | medium | the report says that the cases were read from the code that lands, byte by byte; they were read from two copies | yes: `tools/mutants.json` differs by two entries | the row says where each was read, and what holds them on the code that lands |
| C-05 | medium | a sentence of `usage.md` that P13b makes false on `main` is not in the list for P14 | yes, by the row A3 | in the list |
| C-06 | medium | the lines for the release's note leave out rows that stop now: a relative `HOME` (D10), the exceptions as a dead link (D8), a folder with no permission (D3); and a PDF with a NUL byte stopped already | yes, row by row; the owner had brought D3 | every row of the two tables that changes what a person sees is in the note, asked by a script: 19 were not, and none is left |
| C-07 | medium | the same lines leave out C3, C4, B2, B3 and E1, and promise more than the code in two | yes, by the same script and by the code | the same |
| C-08 | low | the report says that the kit says "the cause that Git gives"; it sends to `git status` | yes, by the code | said so |
| C-09 | medium | the None-check, `tools/no_red.py` and `tools/broad_except.py` on each commit are said with no output | yes: they were in the session's notes alone | brought, with `tools/check_tests.py` run again over each commit (46) |
| C-10 | low | the report reads as if Git LFS's own reader had judged the drawn texts | yes | "written again in Python" |
| C-11 | medium | `nothing-is-ever-missing` stops the run at the exceptions list, so D5's first three forms have no mutant of theirs | yes, by its declared stop | one mutant more, `missing-terms-list-as-unreadable`, at D5's own answer (48) |
| C-12 | low | B1b throws the exit away; C2b and C2c do not read the review's cause | yes | the three ask for all that their rows say (48) |
| C-13 | low | B1 drops the finding's own line | yes | asked whole |
| C-14 | low | A7 does not read the second review's cause | yes | asked whole |
| C-15 | low | STATUS's heading still says that the code is to come | yes | redone |
| C-16 | low | PLAN.md says that a Ctrl-C shows no traceback in the command, with no exception; as it loads, it does | yes, by the expectation's own line | said there and in the report |
| C-17 | low | PLAN.md's criterion leaves one exception where the public list has three | yes | the three said |
| C-18 | low | the rule of "missing" reads as if a folder that is there denied it | yes | reworded in PLAN.md and in the expectation; in the code's docstring, with the code's commit |
| C-19 | low | one test fell in its part on D's commit, and passed alone; the report says that all passed | yes (34) | said |

**Its doubts:**

| The doubt | What came out | Done |
|---|---|---|
| what else reached it: the owner's message to the session, with the owner's point on D3 and the news of a reviewer | yes, in both transcripts: the session's program hands that message to each agent launched in its turn | said in each launch's record; C-06's part on D3 is not counted as a finding of its own; the next launches come after such a message, never with it |
| v1.0.0 on Python 3.15 is said by inference | run now, on both: clean in 8 and in 12 of 15, the folder above the home among them (45) | the report cites it |
| the exit 120 with an image in review whose reader has left has no output | yes, 120, on v1.0.0 and on the new code (45) | cited |
| the rule of a pointer takes 10,735 texts that the reader refuses | yes (26): they go to review | said in the report |
| a term of one word, with an accent that a link escapes | it passes, on v1.0.0 and on `main` (45) | in the public list, and a form more for P13c |
| what the public list says of Firefox's reader has no output | read again at its source: 1,024 bytes (47) | brought |
| the list's line on a file lifted whole is not so for a PDF or a pointer; the last section's opening says that `main` stops each | yes | the first in the list for P14; the second reworded |
| red.txt's groups add to one more than its lines; STATUS's "unchanged" | two selections share a test; the version is P13a's own | nothing |
| its own calls | within its brief, by the watcher: no call outside it | nothing |
