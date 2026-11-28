# P7: the blind reviewer's and the review tool's findings, and what is done with each

*Written on 2026-11-27, from 19:26, by `date`, by the orchestrator ([AGENTS.md](../../../AGENTS.md), 4.3; decisions 68 and 74). The blind reviewer's brief is [briefs/p7-reviewer.md](../briefs/p7-reviewer.md), and its launch, with the patch's sha256, the cost computed before it and the checks of its return, [reviewer-launch.txt](reviewer-launch.txt); its return, word for word, is [review.json](review.json), and its seventeen citations, each `ok` by `tools/citations.py` on the tree it read, are [review-citations.json](review-citations.json). The review tool's pass ran only in a private repository apart, on the same patch (decisions 68 and 74); this record holds only its triage, in the orchestrator's own words. The owner's answers are decision 79, with notes under decisions 69, 73, 76 and 78.*

## The blind reviewer

Fable 5.2, at effort high (decision 61), read only but its own worktree and the tests' temporary folders. It started at 18:14:49, by its own `date`, checked the patch's sha256, which matched, applied the patch at `4c927eb` (the tree it read is `226dde6`'s, `ca9e34de`), and read the twelve files of its brief whole, each declared with its number of lines, equal to the brief's. It wrote its findings at 18:34:12 and read the author's report after them, at 18:34:18; one call before them, at 18:14:53, named the launch's record in the owner's repository, outside its worktree, which the permission system refused, and it said so in its doubts. It ran 17 probes of its own, each in a test's temporary folder, and eight mutants' reasons, the tree still. By the task's notice: 336,878 tokens, 1.12 times the line's top (300,886), the stop (451,329) not reached; 10.03 dollars at Fable 5.2's list prices; 53 tool calls, 1,357.7 s. It found 17 points: R-01 to R-03 block, R-04 to R-17 go to the list, by its reading.

## The review tool

Its deepest tier, asked for by a comment, on the same patch; it answered about 18 minutes after the request, with nine findings: six are the reviewer's own (T1 = R-01, T3 = R-03, T4 = R-14, T6 = R-09, T7 = R-13, T9 = R-15), and three are its alone (T2, T5, T8).

## The findings, and what is done with each

The orchestrator reproduced T1, T2, T3 and T7 with the step's code, a fake home and a fake terms list, and probed each Git command the two history modes run for the levers that change what it shows (the session notes). R is the blind reviewer's; G, the review tool's, numbered in its order.

| # | What | The owner's answer (decision 79) |
|---|---|---|
| T2, T3 = R-03 | the kit read Git's view, which the repository and a push's own `git -c` can change (replace refs, a `.gitmodules` hiding a gitlink, a grafts file, the trailers' configuration), while a push sends the objects as they are | one class, its root: one way to run Git, the reading commands' environment by an allowlist, `GIT_NO_REPLACE_OBJECTS=1`, every gitlink listed, a grafts file refused, the trailers read with no configuration at all (decision 69, its note), a case per lever, and a guard |
| T1 = R-01 | past 1,000 commits, `ls-remote` asked the remote by its name, whose fetch address may not be where the push goes, so commits the fetch side held left unread | decision 76's family, its second time: the push's own destination answers, checked by `ls-remote --get-url`, never printed, by Git's error nor by a traceback (decision 76, its note) |
| R-02 | an address once on the identities list and taken off it stayed exempt in the file's old versions, in the history modes | the family of P6's R-01 and R-02, its second time: every exception of the history modes by the lists of now (the index's), one function, a case per type; run on the kit's own history first: nothing |
| T5, T8, R-07, R-08 | the acceptance did not run what Actions runs: the workflow read from the working tree, a shell without `-e`, a list of steps at its key's indent skipped, a `.yaml` workflow left out, keys that change a command not refused | decision 73, (b)'s family, its second time: the CI inverted, one script that the workflow and the acceptance both run, the workflow compared whole and alone in its folder (decision 73, its note) |
| T4 = R-14 | on a pull request, the CI's history step would read GitHub's merge commit, whose committer is off the list | the trigger on `push` alone, PLAN.md, 2.10's and decision 73's words |
| T6 = R-09, R-10 | `tools/no_red.py` does not see a test changed through a helper, a fixture or `tests/repos.py`; a red record with no failure passed beside another | decision 78's closure failing, its family's fourth time: the limit said in decision 78, the whole list of mutants as what covers the rest, the gap measured (P7 0, P6 45, to P9); R-10 fixed (decision 78, its note) |
| T7 = R-13, R-12 | a ref's name with U+2028 split Git's output; a pre-push line with a typed local side stopped the push, its line saying to run it again | they fail closed; the family of the kit cutting Git's text where Git does not (P6's trailers first), its second time: Git's output cut at LF and NUL alone, in the one way to run Git; the pre-push's line read from the right |
| R-11 | no case pinned that a tag's own lines show its name masked | a case and a mutant |
| R-06 | the expectation's HR7 said a missing blob; the test removes a tree, and a missing blob, in review, had no case | a case, and the expectation's note |
| R-16 | the timing's history measure compared the commits' count alone | it compares the whole summary (scaffolding, first in the cut order) |
| R-04, R-05 | a stash's older entries and another worktree's detached `HEAD` are not read by the whole-repository mode | PLAN.md, 6: neither leaves at a push |
| R-15 = T9 | the history's blobs are held in memory at once; it fails closed | PLAN.md, 6; a cleanup reads them in bounded batches |
| R-17, and the three points after the report | the expectation not amended for decisions 77 and 78's pieces; a test citing a note the expectation does not hold; the report's "27 lines past the top", which no output gives; the ledger of the tests taken before decisions 77 and 78; decision 78's "six", of its moment | the orchestrator's records, fixed at the close (decision 78, its note, for the last) |

**The reviewer's doubts:** R-03's severity (it blocks: a commit leaves unread within the promise's words, and the class closes in one place); R-02's reading of WR10 (the owner's: fixed); R-01's word of the expectation (the owner's: the destination) and a relative location (a probe: Git resolves it from the repository's root and runs the hook there, as `git -C <root> ls-remote` does); R-14's claim, to be validated, moot with the trigger on `push` alone; Python 3.15 and the actions' pins, which the CI measures; its call outside its worktree, refused; long lines read cut at 1,500 to 2,600 characters in decisions 66 and 69.

**The stop** (the owner, decision 79): the red cases and the mutants, and the close's checker; no new pass of the reviewer nor of the review tool.

## The code-review pass on the fixes

*Added on 2026-11-27, at 22:14, by `date` (decision 79, its notes of 19:58 and 21:04).* Once, at effort high, on the fixes' diff alone, their code and their tests (the working tree against `28e3eea`, 15 files; decision 79's note of 19:58 planned `bb1d670`, and the mutants' list was committed ahead, in `28e3eea`, at the owner's word, so that the pass read the fixes' code and tests alone), after the whole list of mutants, the None-check and `tools/no_red.py`, with no automatic fix; one agent, its context 128,632 tokens at its end, 1.49 dollars ([notes-outputs.txt](notes-outputs.txt), 7). Its eight points, in the orchestrator's words (C, numbered in its order):

| # | What | The owner's answer (decision 79, its note of 21:04) |
|---|---|---|
| C1 | a commit's own `git -c user.email=...` sets the committer Git records, and Git gives a pre-commit hook the author alone; the commit mode, reading `git var` with no `git -c`, passed an off-list committer (reproduced with real hooks) | fixed, red first: `git var` inherits the environment whole (CR1) |
| C2 | a git dir apart from its work tree, which Git names to the hook by `GIT_DIR` and `GIT_WORK_TREE`, ended in exit 4, or in another repository (reproduced) | fixed, red first: the criterion, what locates the repository, its objects and its configuration, and who commits, enters; what changes what is read stays out (CR2, VW16) |
| C3 | a `safe.directory` set in `GIT_CONFIG_GLOBAL` or `XDG_CONFIG_HOME` went unseen; it fails closed | fixed with C2, by the criterion |
| C4 | a destination equal to a remote's name, which `--get-url` resolves, is refused rightly, but its line names `insteadOf` alone | to the list: the line's wording |
| C5 | the mode's flag kept as module state, set by the kit's entry alone | to the list |
| C6 | CI3 did not pin `set -euo pipefail` before the script's commands | fixed, red first: its first line pinned, a mutant that moves it |
| C7 | the workflow written twice, in `ci.yml` and in `tools/ci_steps.py` | the intended pin, the workflow compared whole with its expected text (the owner's note 3 of the triage) |
| C8 | `parsed_trailers`' repository argument unused | to the list |

There is no second round of that tool nor of any other reviewer (decision 79, its note of 19:58).
