# P0: the skeleton

*The step's report, written on 2026-11-22, at 19:54, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P0.md](../expectations/P0.md), written at 19:44, before any code; the red run is [red.txt](red.txt), and the acceptance, [acceptance.txt](acceptance.txt). The step is [PLAN.md](../../PLAN.md), 3, P0.*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: the chain's and the masked value's files fail to collect, for `privacy_kit` and `evaluation`; the proof's and the tools' tests fail, the scripts missing | 2 errors of collection and 9 failures, exit 1; both errors name `evaluation`, which the test detector imports before `privacy_kit`; the 9 fail because the three scripts do not exist (each exits 2) | [red.txt](red.txt) |
| 31 cases: 18 of the chain, 4 of the masked value, 2 of the proof, 7 of the tools | 31 passed, in 2.72 s | [acceptance.txt](acceptance.txt), 1 |
| the proof: PASS | PASS | [acceptance.txt](acceptance.txt), 2 |
| 25 mutants, each killed by its named case | 25 of 25 | [acceptance.txt](acceptance.txt), 3 |
| the check of deleted tests from `6f88ea1` to P0 | 0 tests before, 31 after; exit 0; run against the staged step's tree, `1a8b72e` (`git write-tree`), which is P0's commit's tree less the two files the commit adds after it, `acceptance.txt` and `report.md` | [acceptance.txt](acceptance.txt), 4 |
| the `kit` command, installed from the package | `kit --version` exits 0; `kit scan` exits 4, with nothing on stdout, since the kit has no rule yet; the package has no run-time dependency | [acceptance.txt](acceptance.txt), 5 |
| 600 to 800 lines outside `docs/` (estimate) | 833, in 18 files: 1.04 times the prediction's top, within the ceiling of 1,200 (decision 19, its note of 19:43) | [acceptance.txt](acceptance.txt), 6 |
| doubts 13 and 14 answered, each a line of 2.4 | both, with the owner's decisions and the check against the reserve's contract | [DECISIONS.md](../../DECISIONS.md), 9, its note; [PLAN.md](../../PLAN.md), 2.4 and 4.4 |

The size, by piece, against the prediction: the kit, the masked value and the `pyproject`, 204 lines (about 150 predicted, without the masked value); the chain's and the masked value's tests, with the test detector, 205 (160); the proof, with its test, 115 (80); the two tools and their tests, 234 (210); the mutants list, 53 (70); the CI, 22 (30). The tests ran over most: each case of the chain checks the whole output, line by line.

## What the cycle caught

- **The mutants' script passed a mutant by construction, once.** Under the suite, its own test saw a mutant of the same size as its excerpt (`x * 2` for `x * 3`), written within the same second as the unmutated file, survive: Python ran the unmutated file's cached bytecode, whose stamp, the time and the size, still matched. Run by hand, slower, the same case was killed, so only the test showed it. The fix, at the root: every pytest the script starts runs with `PYTHONDONTWRITEBYTECODE=1`, so that no cached bytecode exists to be reused; the suite was green after it ([acceptance.txt](acceptance.txt), 1). The expectation had not foreseen it.
- **The masked value alone was not enough, as the expectation foresaw.** By pytest 9.2.0's own code, a failure's report prints the arguments of the frames it shows in the long style, and the default style shows the last frame long; inside the kit, a file's content is a plain `str`, so a crash would print a planted value. The proof's five doors show the split ([acceptance.txt](acceptance.txt), 7 and 8): the masked value closes two (a test's id and a message, the two through which the control run leaks under the project's flags); `--tb=short` closes the frame's arguments and the crash with the content; `--assert=plain` closes the assertion's introspection. Without either flag, or both, the masked run leaks, and the proof says FAIL. Both flags are in the `pyproject` and, in view, in the CI's command.
- **The proof checks itself.** It fails when its control run shows no leak, since a check that cannot see a leak would pass by construction ([AGENTS.md](../../../AGENTS.md), 4.7); its mutant, the control removed, is killed by that case.

## What changed from the expectation, and why

- The red run's two collection errors name only `evaluation`: the test detector imports the masked value before the kit, and Python stops at the first missing module. Both modules were missing.
- The mutants' script got one rule the expectation did not describe, no bytecode written (above); and, before the mutants, it runs the whole suite unmutated, not each named case: a green suite means each named case passes, and a named case that does not exist shows as an error at its mutant (the session's checker, C-07).
- The size passed the prediction's top by 33 lines, 4%, within the step's ceiling.

## What was not done, and why

- **The CI ran after the report:** on both of the session's pushes, `f3bf47a` and `4c70a91`, every step passed, with 31 passed on Ubuntu and Python 3.13 ([STATUS.md](../../STATUS.md)).
- **A review line says the reason, not yet what to do** (2.3): the legitimate way out, an exception by the file's sha256, is P2's exceptions list.
- **To the list:** pinning pytest's four dependencies by hash, in the CI (they follow their own ranges); control characters in a printed path, which could fake a line of output (P2, which reads the paths from Git).

## The cost

No agent ran in the step; the main session wrote the code and the records. The session's checker runs at its close, with its estimate computed from its brief's bytes before the launch (decision 19, its note of 19:34).
