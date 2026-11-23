# Status

*Where we are, the next step and what is waiting for the owner ([AGENTS.md](../AGENTS.md), section 5). Updated on 2026-11-22, at 22:34, by `date`, at the close of P1's first session.*

## Where we are: P1's step 0 closed; P1's expectation next

- The base, the plan ([PLAN.md](PLAN.md), approved on 2026-11-21), the blind reserve, frozen outside the repository and unread until the code freezes, in P9 ([method/R/report.md](method/R/report.md)), and P0, the skeleton ([method/P0/report.md](method/P0/report.md)).
- **The owner's four answers** (decisions 29 to 32): a provisional hook guards the commits until P3 (29); the public corpus's criterion, one Python repository of each kind, chosen by a mechanical rule (30); the check of citations is a step of its own, P1c (31); P1 splits into P1 and P1b, and a step's size is counted outside `docs/`, tests included, as P0's was (32). The steps are now P1, P1c and P1b, then P2 ([PLAN.md](PLAN.md), 3).
- **P1's step 0 is closed** ([method/P1/report-step0.md](method/P1/report-step0.md)): two tests that passed with every imported function returning `None`, and one that took its expected value from the code, now assert literal values; `tools/none_check.py` finds such a test, in each step's acceptance and in the CI; and the mutants' runner gets a fresh, empty `PYTHONPYCACHEPREFIX` per run, since `PYTHONDONTWRITEBYTECODE` did not stop a stale `.pyc` from being read. After the session's checker, which found two mutants killed by a syntax error and not by their rule, the mutants' script refuses a mutant that does not compile ([method/skeptic/session-p1-checker.md](method/skeptic/session-p1-checker.md)). 38 tests pass; none passes with every function returning `None`; 34 mutants, each killed by its own case; 195 lines added outside `docs/`, within the ceiling of 302 (the expectation's sum, 198, was wrong: its parts give 201, as its note says).
- **The provisional hook** (decision 29) is installed as this repository's `commit-msg` hook; its seven cases passed in a throwaway clone ([method/P1/provisional-hook.txt](method/P1/provisional-hook.txt)), and every commit of this session went through it, each with "the leak check is clean"; the push's leak check runs the same check on each of them again (decision 26).
- **Checked at the session's start:** the method guide's sha256 matches AGENTS.md's origin line; the reserve's brief has changed only in `872e7c5` and `bb6d2bd`, and its line 84 matches `bb6d2bd`'s; the CI's last three runs passed, by `gh run list`.
- **The week,** by the owner's `/usage`: 47% at about 21:55 and 50% at about 22:44, so the session took at most 3 points; the week resets on 2026-11-24 at 04:59. The agents' projection, redone: 2.97 to 3.90 million tokens, its midpoint 3.43, below the ceiling of 3.6 (decision 19, its note). The sessions: P1's step 0 and the four answers counted as a session of their own; P1 keeps 1, with a ceiling of 1.5 (decision 33); 13.0 to 15.5 in all (estimate), within the 4 weeks.
- **The pushes:** with the owner's ok and after the leak check of all four (0 hits, each author and committer this repository's), `main` went from `82abdc9` to `9a19177` at 22:44, by `date`; this record's commit waits for the next push (decision 26).

## The next step

1. **P1's expectation, then its code** ([PLAN.md](PLAN.md), 2.12 and 3; decision 32), at `/effort xhigh`: the check digits, computed by the generator's own code; the planted and the clean generators; the freeze; the counts' script. 977 to 1,394 lines, with a ceiling of 2,091 (estimate). No doubt of 4.4 is P1's, but the generators keep away from the edges that those doubts name, as the reserve did.
2. **Then P1c,** the check of citations (decision 31), **and P1b,** the reserve's reader and the corpus (decision 30).
3. **The open items**, each with the trigger and the proposed fix:
   - **P3's swap of the provisional hook** (decision 29): `kit install` refuses an existing hook, so P3 removes this one first. Two facts that P3's expectation settles: the kit's hooks run no rule until P4, and a run with no rule exits 4, so they would block every commit; and they read no private term until P6, so a commit with a planted term would be refused at P3 for the wrong reason, which is why its proof checks the reason and not only the refusal.
   - **pytest's four dependencies**, which the CI installs by their own ranges, are not pinned by hash ([method/P0/report.md](method/P0/report.md)). Proposed: a constraints file, in a cleanup, if the owner wants it.
   - **control characters in a printed path**, which could fake a line of output: P2, which reads the paths from Git.
   - **a review line says its reason, not yet what to do** (2.3): P2, with the exceptions list.

## What is waiting for the owner

- Now: the ok for the push of this record's commit, after its leak check (decision 26), or it goes with the next session's push.
