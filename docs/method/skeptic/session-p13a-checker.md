# The checker of P13a

*Written by the orchestrator, no time typed (decision 110). The checker's brief is [briefs/session-p13a-checker.md](../briefs/session-p13a-checker.md), and its launch, with its cost, its ceiling and its stop, [P13a/checker-launch.txt](../P13a/checker-launch.txt); its return, taken from its transcript by a script, word for word but for one sign, a decorator's, written `<at>`, since after a written break the kit takes it for an address, and for one phrase of its leak read, written "a subject of the owner's private life", as decision 151 does: [session-p13a-checker.json](session-p13a-checker.json). Each excerpt it quotes was found once in its file, and each citation on its line, by a script. Each finding was then proved again, on v1.0.0 and on the code that landed, before anything changed ([P13a/notes-outputs.txt](../P13a/notes-outputs.txt), 45 and 46).*

**16 findings, 0 high, 7 medium, 9 low, 12 of them blocking by its brief; and 9 doubts. No commit leaves unread. Every finding held, and three of the doubts are defects too, one of them new.** What is of text alone is mended in the commit of this record. What asked for a change of `src/`, or of a decision's text, waited for the owner, who approved it whole; it went in after [the expectation's amendment](../expectations/P13a.md), and with it the tests and the mutants, whose mends follow that code.

| # | Severity | What it found | Proved here | Done |
|---|---|---|---|---|
| S-01 | medium | past 1,000 commits, an object of someone else's branch that is damaged here refuses the push of a new branch, which v1.0.0 lets through | yes: exit 4, and exit 0 in v1.0.0 (45) | mended, with its case and its mutant, by the owner's word |
| S-02 | medium | a `ps` that may not run leaves the wait for a mute remote with no end | yes (45); and macOS refuses its own `ps` inside a sandbox, one that allows everything else too | mended, with its case and its mutant, by the owner's word; and again, by another design, once the first push's CI showed that the mend leaned on one version of Git ([the second amendment](../expectations/P13a.md)) |
| S-03 | medium | two branches that this clone follows, moved to one commit, hide each other: `git fetch` goes unsaid | yes (45) | mended, with its case and its mutant, by the owner's word |
| S-04 | medium | seven new mutants stop the kit and declare nothing, so the acceptance's instrument takes them for errors | yes, by that instrument (46) | declared |
| S-05 | medium | `ls-remote-by-name` declares its stop at the function that no longer makes it | yes (46) | declared where it is |
| S-06 | medium | `ask-origin-always` dies at AR7 by the line on the missing answer alone, and not by what its name says | yes: nothing was asked, since the name reads as a rewritten address | it asks the fetch side by its address, and falls by 0 commits read |
| S-07 | medium | in AR12 and AR13 a short limit races the start of the false ssh, which decision 108 closed | yes, by the code; neither fell in the step's suites | that decision's helper |
| S-08 | low | the same race in AR14 | yes, by the code | the same |
| S-09 | low | AR6 drops the count that its row gives | yes | asked whole |
| S-10 | low | the public list promises more of the line on `git fetch` than the code does | yes: in the random worlds, 25 times a fetch would have helped and nothing said so (24) | the sentence says when it comes, here |
| S-11 | low | the lines for the release's note leave out the push that a slow remote refuses, past 1,000 commits | yes (decision 182) | said, here |
| S-12 | low | the report's first sentence joins two pushes: the one of 49.0 s was not refused | yes (10) | parted, here |
| S-13 | low | decision 182 reopens for a push that v1.0.0 lets through and the new code refuses, as the approved cases of a signed tag do on purpose | yes (ST1, ST3 and ST4) | a dated note under it, by the owner's word |
| S-14 | low | a note of decision 69 says that Git reads no trailer where Git, with that setting, does | yes, by `git log` (45) | the note corrected, here |
| S-15 | low | the line on the missing answer is not true in two cases: when only a part is read again, and when an object of this clone is what failed | yes, by the code | another wording, by the owner's word |
| S-16 | low | where `GIT_SSH_COMMAND` is set, the cases by ssh run another ssh, and fall | yes: three of three (45) | a fixture takes it out |

**Its doubts:**

| The doubt | What came out | Done |
|---|---|---|
| whether a sandbox refuses `ps`, and whether the wait then has no limit | both, yes (45) | with S-02 |
| the quick judge's output is the copy's alone | yes, and it does not read what stops the kit | that instrument's own run, over every mutant of the step but the four of the times' tool: 75 of 75 (49); those four at the acceptance |
| three rows whose case asks less than they say: AR2b, PC2 and GF2 | yes | each asks for its whole row |
| the proof, SR1, reads the walk's own list, so it would not see a commit listed and never searched | yes | said in the report; the rules' own cases search what the walk lists |
| a clone with no trees and a sparse index | it does not happen: the commit passes in both (45) | nothing |
| a partial clone with two promisor remotes, each with a part | yes: `kit repository` ends in exit 4, where v1.0.0 reads all (45) | mended, with its case and its mutant, by the owner's word |
| what Git brings by itself when a branch has moved | its whole history of commits and folders, and not only what is new: 9,004 objects for one commit over 3,001; v1.0.0 does the same past 1,000 commits (45) | said in the report |
| a push typed with the address and not the remote's name says nothing of `git fetch` | yes: Git gives the hook no name, so there is no branch to compare | left so; said in the report |
| a destination given as a relative path, with the work tree apart | not made; the same as in v1.0.0 past 1,000 commits | left |
