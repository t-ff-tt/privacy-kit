# Status

*Where we are, the next step and what is waiting for the owner ([AGENTS.md](../AGENTS.md), section 5). Updated on 2026-11-23, at 09:46, by `date`, at P1c's close, after its checker and the owner's answers.*

## Where we are: P1c closed; P1b next

- The base, the plan ([PLAN.md](PLAN.md), approved on 2026-11-21), the blind reserve, frozen outside the repository and unread until the code freezes, in P9 ([method/R/report.md](method/R/report.md)), P0, the skeleton ([method/P0/report.md](method/P0/report.md)), P1's step 0 ([method/P1/report-step0.md](method/P1/report-step0.md)), and P1, the check digits and the two generators, frozen before any detector ([method/P1/report.md](method/P1/report.md)).
- **P1c is closed** ([method/P1c/report.md](method/P1c/report.md)): `tools/citations.py` checks each citation by its type (a line of the repository, letter by letter at its line; an outside page, in its body only; a data record, selected once; a calculated number, its tool run again), and an empty result fails; no citation can make it read outside the repository. 120 tests pass; none passes with every function returning `None`; 106 mutants, each killed by its own case; 458 lines added outside `docs/`, within decision 35's 371 to 459, ceiling 688. The tool checks the report's 34 citations, all `ok`, and, on the checker's return, it refused a citation with the wrong line. Step 0b found K7 at its two sources, each PDF with its recorded sha256; nothing to re-freeze ([method/facts-before-reserve.md](method/facts-before-reserve.md), 1). The session's checker found 4 points, all taken, one at its root with a new case and its mutant ([method/skeptic/session-p1c-checker.md](method/skeptic/session-p1c-checker.md)).
- **The provisional hook** (decision 29) guards every commit, as `commit-msg`: this session's commits went through it with "the leak check is clean".
- **Checked at the session's start, and again at its close:** the method guide's sha256 matches AGENTS.md's origin line; the provisional hook's, the leak check's and the freeze file's sha256 match, whole; `tools/freeze.py --check` passes; the CI's run on `36a2ffb` passed ([method/P1c/close-checks.txt](method/P1c/close-checks.txt)).
- **The pushes:** P1c's session went in the push of 2026-11-23 at 09:52 (`36a2ffb..5a39613`), after its leak check (0 hits; the author and the committer right) and with the owner's ok; the CI passed on `5a39613`. The commits of this line and of the week's note (decision 19), and of decision 39 and decision 38's note, go in the next session's push, with the owner's ok (decision 26).

## The next step

1. **P1b,** the reserve's reader, by the interface of 4.1, tested on a stand-in generator; the corpus's choice (decision 30) and its download; and the `download` type of the check of citations, an address's sha256 against the cited one, with its two failures (decision 38 and its note); the corpus in its own folder, outside the machine folder (decision 39). Its estimate, 574 to 825 lines, is already in decision 32's unit, plus about 30 to 40 for the new type (estimate). Its close uses `tools/citations.py`.
2. **At P2's close,** the agents' projection redone with the first blind reviewer measured, against the ceiling of 3.6 million (decision 36).
3. **The open items**, each with the trigger and the proposed fix:
   - **P4's re-freeze** (decision 14, its note of 2026-11-23): the planted private keys are one-line strings, so that their finding's line does not depend on doubt 9; P4's expectation answers it and adds the key written over several lines, as a recorded re-freeze before its detector.
   - **The clean set's positions:** the counts' script prints a hit's position on a clean trap from P4 on, when there is a detector.
   - **P3's swap of the provisional hook** (decision 29): `kit install` refuses an existing hook, so P3 removes this one first; its proof checks the refusal's reason, since the kit's hooks run no rule until P4 and read no private term until P6.
   - **pytest's four dependencies,** which the CI installs by their own ranges, are not pinned by hash ([method/P0/report.md](method/P0/report.md)). Proposed: a constraints file, in a cleanup, if the owner wants it.
   - **control characters in a printed path,** which could fake a line of output: P2, which reads the paths from Git.
   - **a review line says its reason, not yet what to do** (2.3): P2, with the exceptions list.

## What is waiting for the owner

- Nothing in the repository. The owner sent the week's `/usage` (66%; decision 19, its note of 09:53) and gave the ok for the push. At this close the owner decided P1c's size (decision 35), the agents' ceiling until P2 (decision 36), the notes' folder (decision 37) and the `download` type in P1b (decision 38).
