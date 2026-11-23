# Status

*Where we are, the next step and what is waiting for the owner ([AGENTS.md](../AGENTS.md), section 5). Updated on 2026-11-23, at 11:51, by `date`, at P1b's close, before its checker, and at 11:59, after it ([method/skeptic/session-p1b-checker.md](method/skeptic/session-p1b-checker.md)).*

## Where we are: P1b closed; P2 next

- The base, the plan ([PLAN.md](PLAN.md), approved on 2026-11-21), the blind reserve, frozen outside the repository and unread until the code freezes, in P9 ([method/R/report.md](method/R/report.md)), P0, the skeleton ([method/P0/report.md](method/P0/report.md)), P1's step 0 ([method/P1/report-step0.md](method/P1/report-step0.md)), P1, the check digits and the two generators, frozen before any detector ([method/P1/report.md](method/P1/report.md)), and P1c, the check of citations by type ([method/P1c/report.md](method/P1c/report.md)).
- **P1b is closed** ([method/P1b/report.md](method/P1b/report.md)): the reserve's reader, `evaluation/reader.py`, loads a generator of the reserve's interface in a child process, checks each case field by field, turns it into the planted set's form and makes its commit and tag, tested only on stand-ins; the public corpus, chosen by decision 30's points read mechanically before the search, is bytedance/deer-flow, frappe/frappe and PrefectHQ/prefect, 16,268 files, downloaded with the owner's ok into `~/portfolio-corpus/privacy-kit/` and pinned in [evaluation/corpus.json](../evaluation/corpus.json); and the check of citations has its fifth type, `download`, on which the two K7 sources are `ok`. 230 tests pass; none passes with every function returning `None`; 182 mutants, each killed by its case, the 78 new or moved ones at an assertion of their own case; 1,421 lines added outside `docs/`, past decision 40's top of 1,310 by 111, within its ceiling of 1,965. The first real run found S11, a large tree past a page's size limit, fixed at its root, red first.
- **The provisional hook** (decisions 29 and 41) guards every commit, as `commit-msg`. It refused P1b's first commit on runs of 11 digits inside hashes; with the owner's decision 41, the manual check counts 11 bare digits only with a valid CPF check digit, as the kit's rule does, its computation agreeing with the kit's generator's by counts. Its sha256 is now `94171a53e91746aac8d6248973004f2c5c8a5deeec7b97aaae06ebc9b3b8207a`, and the hook's `6e372f77859ba33f6cdc438900f024e169e66755b78b6eeba8185600372036b2` ([method/P1b/provisional-hook.txt](method/P1b/provisional-hook.txt)).
- **Checked at the session's start, and again at its close:** the method guide's sha256 matches AGENTS.md's origin line; the hook's, the leak check's and the freeze file's sha256 match, whole (the first two, decision 41's at the close); `tools/freeze.py --check` passes; the CI's run on `5a39613` passed ([method/P1b/close-checks.txt](method/P1b/close-checks.txt), 1 and 5).
- **The pushes:** `711f482` and `0431153`, of P1c's close, and this session's commits go in this close's push, after its leak check and with the owner's ok (decision 26).

## The next step

1. **P2,** the engine (2.3), the exceptions list (2.7) and the trap file, the first step with the blind reviewer; its expectation reads its estimate in decision 32's unit, before any code.
2. **At P2's close,** the agents' projection redone with the first blind reviewer measured, against the ceiling of 3.6 million (decision 36); the gap that decision 40 asked about, P1b's whole over its code past the ratio that projected P2 to P10, is in [method/P1b/close-checks.txt](method/P1b/close-checks.txt), 4, and goes to the owner at this close.
3. **The open items**, each with the trigger and the proposed fix:
   - **P4's re-freeze** (decision 14, its note of 2026-11-23): the planted private keys are one-line strings, so that their finding's line does not depend on doubt 9; P4's expectation answers it and adds the key written over several lines, as a recorded re-freeze before its detector.
   - **The clean set's positions:** the counts' script prints a hit's position on a clean trap from P4 on, when there is a detector.
   - **P3's swap of the provisional hook** (decisions 29 and 41): `kit install` refuses an existing hook, so P3 removes this one first; its proof checks the refusal's reason, since the kit's hooks run no rule until P4 and read no private term until P6.
   - **A hash whose run of 11 digits has a valid CPF check digit** (decision 41, 0.057% of sha256s, measured): the manual check refuses it, and the question goes back to the owner; until P6, which retires the manual check.
   - **The reader's two waits:** the matching of a path shown with `[<types>]` to its raw path, in P4, the first runner that reads the kit's output; and the flag that points the kit at a terms file, in P6 (2.5).
   - **The corpus's archives downloaded again** (P1b's expectation): whether GitHub's archive of a commit keeps its sha256 is to be validated; the step that needs the corpus again, P5 if the folder is lost, says what it does with an archive of another sha256 and the same content.
   - **The reader's check on an unhashable rule or place** (the session's checker, a doubt): `validate` raises a `TypeError`, not `Invalid`, on a list where a rule or a place goes; it fails loud either way. Proposed: the membership checked after the type, in a cleanup.
   - **pytest's four dependencies,** which the CI installs by their own ranges, are not pinned by hash ([method/P0/report.md](method/P0/report.md)). Proposed: a constraints file, in a cleanup, if the owner wants it.
   - **control characters in a printed path,** which could fake a line of output: P2, which reads the paths from Git.
   - **a review line says its reason, not yet what to do** (2.3): P2, with the exceptions list.

## What is waiting for the owner

- At this close: the week's `/usage` (decision 19); the projection redone by decision 40's request, with its options; and the ok for the push (decision 26). At this session the owner decided P1b's size and decision 30's reading (decision 40), the corpus's download, and the manual check's rule (decision 41).
