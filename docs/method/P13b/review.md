# P13b: the blind reviewer's findings, and what is done with each

*Written by the orchestrator, no time typed (decision 110). The reviewer's brief is [briefs/p13b-reviewer.md](../briefs/p13b-reviewer.md), and its launch, with its cost, its ceiling and its stop, [reviewer-launch.txt](reviewer-launch.txt); its return, taken from its transcript by a script, word for word but for one sign, in an invented address and in an invented URL, written `<at>`, since the kit takes the two for true, and for the severity, in the two words of the reviews' records, its own beside them: [review.json](review.json). It ran on Claude Fable 5.2, another model than the one that wrote the code (decision 61, its note), read only, and printed its findings before it opened the report, by its transcript. The checker read the words and the proofs at the same time, and the triage of the two is one: its table is in [skeptic/session-p13b-checker.md](../skeptic/session-p13b-checker.md). Each finding was proved again here before anything changed ([notes-outputs.txt](notes-outputs.txt), 45 to 52).*

**8 findings, one of them blocking; and 9 doubts. Every finding held; of the doubts that asked for a run, none was a defect more.** Two are mended in the code, by the owner's word: R-01, a password printed whole that v1.0.0 hides, and a block of v1.0.0 lost; and R-03, a terms list that v1.0.0 reads and the step's code did not. The others are said, each in its place, and wait for the next version, or for P14 ([decision 188](../../DECISIONS.md)).

| # | Its word | What it found | Proved here | Done |
|---|---|---|---|---|
| R-01 | blocks | a path typed with a doubled slash is searched and shown without it, so a URL with a password, typed where a path goes, is no longer found: the password comes out whole, and with a clean file there the run says clean | yes: v1.0.0 stops and hides it (49) | mended in the code by the owner's word (decision 188), after [the expectation's second amendment](../expectations/P13b.md) |
| R-02 | list | in a folder that Git's own variables alone trust, the kit sends to a `git status` that finds nothing wrong | yes, by `kit commit` typed and by `kit repository`, which v1.0.0 refuses too; a real commit's hook passes (50) | by decision 188, said in [the report](report.md), "What it does not see", and left to the next version |
| R-03 | list | with a `HOME` that names no folder, the list where v1.0.0 looks is no longer read, so what it stops passes | yes, by the place that each looks at (49) | mended in the code by the owner's word (decision 188), after the same amendment |
| R-04 | list | the exception of a whole file, typed or written with `./`, has no case and no mutant | yes: that rule taken out, no case fell | a case in two forms and its mutants, with the code's commit |
| R-05 | list | with the standard error closed, the sha256's line goes to the standard output, after the summary | yes (49) | by decision 188, said in [the report](report.md), "What it does not see", and left to the next version |
| R-06 | list | after big files past the bytes read for it, a small one gets the command and not its sha256 | yes (49) | by decision 188, said in [the report](report.md), "What it does not see", and left to the next version |
| R-07 | list | the bracket of an address stops at a letter outside ASCII in its domain | yes, as in v1.0.0 (49) | by decision 188, a line of [the public list](../../not-caught.md), and left to the next version |
| R-08 | list | the public corpus's tool gives a PDF and a pointer no search, where the kit finds what is in clear in one | yes, by its code | P14's, which measures with it: an item in [STATUS.md](../../STATUS.md) |

**Its doubts:**

| The doubt | What came out | Done |
|---|---|---|
| Git LFS's reader may take an oid of other letters, or with more after it | no: at its source, 64 hexadecimal digits, small, from end to end, as the kit's rule (52) | nothing |
| R-02 through an installed hook | it passes: Git gives the hook its folder (50) | said with R-02 |
| R-01's other face, a file shown without the `./` it was typed with | yes (49) | with R-01 |
| A7 reads less than its row | yes, the checker's C-14 | asked whole |
| a Ctrl-C in the middle of `kit install` says "nothing passed", and one or two hooks may be written | yes, by the code; as in v1.0.0, which showed a traceback | said in the report |
| a field whose search does not end counts no review of its own | yes: nothing of it is printed, and the list is read at its commit | nothing |
| on a disk that folds case, a kit inside, reached by a path in another case | refused in each of 14 forms, a repository nested in the other among them (51) | nothing |
| `kit status` under a relative `core.hooksPath` that every worktree finds | the safe side, and rare | nothing |
| what Git does with a path in conflict, and what Python does at its end | the cases hold the first two; and a Ctrl-C at 24 drawn moments leaves nothing in the temporary folder (51) | nothing |
