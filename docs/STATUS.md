# Status

*Where we are, the next step and what is waiting for the owner ([AGENTS.md](../AGENTS.md), section 5). Updated on 2026-11-22, at 20:25, by `date`, at the close of P0's session.*

## Where we are: P0 closed; P1 next

- The base, the plan ([PLAN.md](PLAN.md), approved on 2026-11-21) and the blind reserve, frozen outside the repository and unread until the code freezes, in P9 ([method/R/report.md](method/R/report.md)).
- **P0, the skeleton, is closed** ([method/P0/report.md](method/P0/report.md)): the `kit` command, with one mode, `kit scan`, which exits 4 while the kit has no rule; the finding and the exit codes; the masked value and its proof; the CI, with the tests only; the mutants' script and the check of deleted tests. 31 tests pass; 25 mutants, each killed by its own case; 833 lines outside `docs/`, within the ceiling of 1,200 that the owner set before the code (decision 19, its note of 19:43).
- **What P0 caught:** the masked value needs `--tb=short` as well as `--assert=plain`, both now in the `pyproject` and in the CI's command; and the mutants' script writes no bytecode, since a mutant of the same size, written in the same second, ran from the cached `.pyc` and survived.
- **The reserve agent's doubts** ([PLAN.md](PLAN.md), 4.4): 14 answered, and 13 in its part for P0, both with the owner's decisions and checked against the reserve's contract without opening it, now lines of 2.4 (decision 9, its note); the 19th was answered in R's record. Left: 1 to 12, 13's rest and 15 to 18, each in its step's expectation.
- **The checkers** (decision 19, its note of 19:34): one per session, whose brief lists only the session's diff and the lines it cites, with its estimate computed before the launch from the bytes it lists; the agents' ceiling is 3.6 million tokens. This session's checker, the first with it, used 124 thousand tokens against 86 to 91 computed, within the stop rule, and found 7 points, all taken, one in part ([method/skeptic/session-p0-checker.md](method/skeptic/session-p0-checker.md)); refitted on it, the agents' sum is 2.79 to 3.71 million (estimate), past the ceiling at its top.
- **The pushes:** `main` was pushed at 12:17, 12:27, 20:51, 21:05, 21:48 and 23:03 of 2026-11-21, by Git's reflog, each after the manual leak check and with the owner's ok (decision 26). This session's first push, with the owner's ok and after the leak check of its four commits, was refused by GitHub, since the access token lacked the permission to change a workflow file, which P0's `.github/workflows/ci.yml` is; nothing was sent. The owner added it, and the push of 20:24 of 2026-11-22 sent the session's five commits, after the leak check of all five. The CI's first run cannot be read yet: the token has no permission to read GitHub Actions, nor a commit's checks.
- **The method** (decision 28): six ideas from pstack, with their credit, in AGENTS.md, which follows the guide's new revision.
- The gate does not run on this repository yet (the hooks come in P3), so each commit goes through the manual leak check first, recorded in its message.

## The next step

1. **P1, the generators** ([PLAN.md](PLAN.md), 3), at `/effort xhigh`, by the cycle of [AGENTS.md](../AGENTS.md), 3: the planted and the clean generators, frozen before any detector; the counts' script; the freeze file and its test; the reserve's reader, tested on a stand-in generator, comparing the findings by their pairs of place, path, line and type (4.4); the corpus's criterion, then its choice. No doubt of 4.4 is P1's.
2. **The open items**, each with the trigger and the proposed fix:
   - **the CI's first run**: the owner gives the access token the permission to read Actions (read only), or reads it on GitHub's page; then its result goes here.
   - **"the test that cannot fail"** (decision 28): P1's step 0 runs P0's 31 tests against it; `test_kit_command_points_at_main`, which checks the `pyproject`'s mapping, would pass with the command doing nothing.
   - **the check of citations** ([AGENTS.md](../AGENTS.md), 4.7) is in the layout of 2.11, in `tools/`, but in no step: until it exists, the orchestrator checks the citations by scripts of its own, outside the repository. Proposed: in P1, before its close; the owner decides at P1's expectation.
   - **pytest's four dependencies**, which the CI installs by their own ranges, are not pinned by hash ([method/P0/report.md](method/P0/report.md)). Proposed: a constraints file, in a cleanup, if the owner wants it.
   - **control characters in a printed path**, which could fake a line of output: P2, which reads the paths from Git.
   - **a review line says its reason, not yet what to do** (2.3): P2, with the exceptions list.

## What is waiting for the owner

- Now: the permission to read Actions, read only, on the repository's access token, so that the CI's result can be read by command.
- At P1's expectation: the corpus's criterion, before the choice, and whether the check of citations comes in P1.
