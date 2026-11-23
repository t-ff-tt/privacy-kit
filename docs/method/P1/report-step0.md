# P1, step 0: three fixes to P0's instruments

*The step's report, written on 2026-11-22, at 22:30, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P1.md](../expectations/P1.md), its section "Step 0", written at 22:24, before any code; the red run is [red-step0.txt](red-step0.txt), and the acceptance, [acceptance-step0.txt](acceptance-step0.txt).*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the red run: S1, S6, S7, S8 and S10 fail, each for its reason; S2 to S5 pass | 5 failed, 32 passed, exit 1; the runner returned 0 in S1's scenario, so the stale bytecode ran; the tool exits 2, since its file does not exist | [red-step0.txt](red-step0.txt) |
| the suite green | 37 passed | [acceptance-step0.txt](acceptance-step0.txt), 1 |
| S9: no test of the kit passes with every imported function returning `None` | 23 functions rewritten, 37 tests run, 0 still passing; exit 0 | [acceptance-step0.txt](acceptance-step0.txt), 2 |
| the proof still passes | PASS | [acceptance-step0.txt](acceptance-step0.txt), 3 |
| 8 new mutants, each killed by its named case, and P0's `masked-is-str` still killed by S4 | 33 of 33, at the second run (below) | [acceptance-step0.txt](acceptance-step0.txt), 4 and 5 |
| the three rewrites show as changed, none with fewer assertions | 31 tests before, 37 after; 3 changed, assertions 1 to 2, 1 to 1 and 1 to 1; none deleted; exit 0 | [acceptance-step0.txt](acceptance-step0.txt), 6 |
| 150 to 198 lines outside `docs/` (estimate; ceiling 297); its parts add up to 150 to 201, with a ceiling of 302, as its note of 22:34 says | 174 added, 18 deleted, in 7 files | [acceptance-step0.txt](acceptance-step0.txt), 7 |

## What the cycle caught

- **Two tests that could not fail, and one that took its expected value from the code** (the owner asked that the first be described here). `test_kit_command_points_at_main` checked that the `pyproject`'s `[project.scripts]` is `{"kit": "privacy_kit.cli:main"}` and that `main` is callable: the mapping is a text read from a file, never run, and a function that returns `None` is still callable, so the test passed whatever `main` did. `test_masked_value_is_not_a_str` checked `not isinstance(value, str)`, which `None` satisfies too. `test_version` failed with `None`, but expected `f"kit {__version__}\n"`, the code's own constant. Now the first runs the mapping's target with `--version` and expects the literal output, the second the literal names of the type's method resolution order, and the third the literal version line; with every function returning `None`, all three fail ([acceptance-step0.txt](acceptance-step0.txt), 2).
- **The check is now code.** `tools/none_check.py` runs in each step's acceptance and in the CI, so a test that cannot fail is caught without a reading.
- **The mutants' cache, at its root.** P0's `PYTHONDONTWRITEBYTECODE` stopped the writing of bytecode but not its reading: in S1's scenario, a `.pyc` beside the source, with the mutant's size and time of change, ran, and the runner returned 0 ([red-step0.txt](red-step0.txt)). Each run now gets a fresh, empty `PYTHONPYCACHEPREFIX`, so Python ignores any `__pycache__` beside the code, and the fix no longer rests on Git ignoring it. S2, the owner's case, kills the two mutants that write or share the bytecode every time, not only when two writes fall within one second.
- **A mutant's excerpt was wrong, and the script said so.** At the first run, `none-check-empty-passes` named its block with 8 spaces of indentation, where the code has 12, inside its `with`; the script reported "error (its excerpt occurs 0 times)", not a kill and not a survival. The list was fixed, and the whole list ran again: 33 of 33 ([acceptance-step0.txt](acceptance-step0.txt), 5).

## What changed from the expectation, and why

- **S10 and its mutant came in before the red run** (at 22:25, by `date`): the rule "no test ran" needed its own case.
- **S1 and S2 clear any inherited `PYTHONPYCACHEPREFIX`** before they call the runner: under the mutants' script, the outer run's folder would otherwise reach the inner runs and hide the mutant that brings back P0's fix. Written in the expectation before the red run.
- **A change with no red:** the copy of the repository moved from the mutants' script's `main` into a function of its own, `copy_repository`, which `none_check` imports, so that the rule of what is copied has one source. P0's two cases of the mutants' script pin what it does: they passed before the change, in the red run, and after it ([AGENTS.md](../../../AGENTS.md), 3.2).

## What was not done, and why

Nothing of the expectation was left out. The provisional hook (decision 29) lives outside the repository and is not counted here; its seven cases ran in a throwaway clone, all as expected, and the commit of decisions 29 to 32, `358982f`, was the first it checked: 0 hits, exit 0.

## After the session's checker (at 22:41, by `date`)

The checker found two of the eight new mutants killed by construction: each emptied an `if`'s body, which leaves Python that does not compile, so its case failed on a syntax error ([skeptic/session-p1-checker.md](../skeptic/session-p1-checker.md), C-01 and C-02; confirmed by compiling every mutant of the list). The 33 of 33 above was true by the script and false by construction for those two. Their new text is `pass`, and the root: the mutants' script refuses a mutant of a `.py` file that does not compile, before any case runs, red first ([red-s11.txt](red-s11.txt): today's script called such a mutant killed). Then: 38 tests pass; none passes with every function returning `None`; the proof passes; 34 mutants, each killed by its own case, and every Python mutant compiles; no test deleted or weakened from `82abdc9`; 195 lines added outside `docs/`, within the ceiling of 302 ([acceptance-step0.txt](acceptance-step0.txt), 8).

## The cost

No agent ran in the step; the main session wrote the code and the records. The session's checker used 88,989 tokens, against 88 thousand computed.
