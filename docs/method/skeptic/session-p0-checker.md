# The checker of P0's session

*One pass, read only, on 2026-11-22, launched at 19:58, by `date`; Sonnet 5.5, at effort high; the first narrow brief of decision 19's note of 19:34: [session-p0-checker.md](../briefs/session-p0-checker.md), on the session's diff, `6f88ea1..ef9304d`, 122,119 bytes. The cost: 123,777 tokens, 20 tool calls and about 3 minutes, by the launch's own count, against 86 to 91 thousand computed before the launch from the bytes its brief listed: 1.36 times the top, within the stop rule of 1.5 times. The raw return is [session-p0-checker.json](session-p0-checker.json), with three changes, by script, and nothing else: its leak read named the owner's own project, whose name stays out of every repository, and that word is replaced; its fifth doubt's words named what the owner keeps out of every repository, and it is paraphrased, marked as such; and it is printed one field per line, so that the leak check can point at a line.*

*Before this record's first commit, the manual leak check found a private term in that fifth doubt, by file and line only. The command piped the check's output and so lost its exit code, and the commit went in anyway, on this machine only: it was amended, with the doubt paraphrased, before any push, and every later commit of the session keeps the check's exit code as its gate.*

*Each finding was checked before use, by the type of its citation ([AGENTS.md](../../../AGENTS.md), 4.7): the seven texts it replaces each occur once in their files, and the seven source excerpts are each at their cited lines, by script; C-03's two trees, by Git: `2defed0`'s tree is `8a84d96b`, and it differs from `1a8b72ea` only in `acceptance.txt` and `report.md`. The fixes went in by script, in one pass, at 20:04, by `date`.*

| Id | Severity | What was wrong | What was done |
|---|---|---|---|
| C-01 | medium | P0's report said the suite ran three times in a row, which no kept output shows | fixed: 31 passed, in 2.72 s, as the acceptance shows |
| C-02 | medium | the mutants' 7 s, in no kept output | fixed: the time left out |
| C-03 | low | "the exact tree of P0's commit", while the acceptance ran on the staged tree, without the two files the commit adds after it | fixed, with the two trees named |
| C-04 | medium | PLAN.md, 2.10, gave the CI's command without `--tb=short` | fixed |
| C-05 | medium | decision 9 had no note for `--tb=short`, a change to its promise | fixed: a dated note, with what would reopen it |
| C-06 | low | PLAN.md, 2.4, said one `[<type>]` per hit, while the code merges overlapping hits into one `[<types>]` | fixed |
| C-07 | low | the expectation said the script runs each named case unmutated; the code runs the whole suite | taken in part: the expectation, written before the code, stays as it was, and P0's report says how the code differs and why that holds |

**The doubts:** taken, the time of decision 19's first note, now "in P0's session, before its expectation" (3); a document of the owner's outside the repository, no longer named in STATUS.md (5); and the bytecode fix's "three runs", now the acceptance's run (6). Not taken: the U+2028 in the test, which it confirmed (1); the two actions' shas and the two packages' dates, which it could not check without the network and which this session read by command, from GitHub's API and from PyPI, as P0's expectation says (2); and P0's row in PLAN.md, 3, which keeps the plan's estimate, with the owner's rise in the note below the table (4).

**The cost, against its estimate:** the line fitted on the three checkers before it predicted 86 thousand for this diff, and it used 124 thousand. Refitted on the four (about 62 thousand tokens plus 0.30 per byte; it misses each of the four by up to a quarter, so it stays an estimate), a session's checker on 80 to 130 KB costs 87 to 102 thousand, and the agents' sum becomes 2.79 to 3.71 million (estimate): past the ceiling of 3.6 million at its top, by 0.11 ([PLAN.md](../../PLAN.md), 5).
