# P11: the report

*Written at P11's green, no time typed in it (decision 110). P11, the second step of v1.1, the missing proofs and the instruments, before any rule changes: [its expectation](../expectations/P11.md), decision 160. Its base is `d2de05f`; its red, `8500e3e`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its acceptance is of the push's last commit, so its outputs, and the push's own, come with the next one ([decision 152](../../DECISIONS.md)).*

## The result

**What v1.0.0 already does right now falls at a case of its own when it breaks; the tools that judge it say when they could not; and v1.0.0's numbers cannot stand under another version's name. Nothing in `src/`, the runner nor the reader changed.**

- **The missing proofs (A):** 28 cases, 48 with their parameters, all green on the day they were written, as they had to be: each is proved by its mutants, 49 defects planted one by one, each of which falls at an assertion of its own case (11). Of the 49, 37 passed the whole suite of before unseen (2 to 4).
- **The check of deleted tests (B)** says a base that is no commit of the clone, as the zeros that GitHub gives a branch's first push, and counts a skip over a whole file, or a whole class, for each of its tests.
- **The mutants' instrument (C)** asks a verdict that is no judgement once more, in fresh copies, and prints the first cause beside the second verdict when they differ; a suite that died is an error, where it was "survived"; a step of the tool's own that fails leaves that mutant not judged and the run going on.
- **The other tools (D):** the None-check runs in the instrument's environment, so that no switch of the machine's cuts it short, and says a pytest that did not reach its end; `tools/no_red.py` refuses by its file a test that it does not read; `tools/excerpts.py` reads that each mutant's case is a test; and three small ones.
- **The numbers and their kit (E):** one list of the measured files, in every folder of the kit, `tools/measured.py`, and their record at the tag `v1.0.0`, `evaluation/measured.sha256`. Once a version is another than the one measured and holds no `dev`, a file that differs, a first command that installs another version, or an output that names no kit, or another, is a problem of the README; and two outputs of different kits are never joined in one block, whatever the version.
- **The linter (F):** ruff 0.17.8 in the CI, before the suite, with what else fails in seconds; its version and pytest's pinned in the `dev` extra alone; fifteen fixes, none in a file of the harness, and six exemptions, each with its why, in `pyproject.toml`.
- **gitleaks' side (G):** one run gives its verdict and the proof that it read each file, by a line planted after the file's own bytes; its exit for what it finds, 9, is one that nothing else has; and a word on its standard error fails its side. The planted set's review cases are judged, and not only counted.

## The changed ruler, against the one of before

By both rulers, with the pinned gitleaks: the same verdict on each of the planted set's 191 cases, and no clean hit in either (9). The same cases with a gitleaks whose first run reads nothing and says that all is clean: by the ruler of before, all 52 secrets in a file's content come out missed, the 25 it had caught among them; by the new one, not read (9). The planted set's tables, run again on the same set and the same kit by the changed tool: every line of P10's record, in its order, and two more, RC1's, the review cases, 5 of 5 as expected in each branch (10). So no published number changes, and [P10's record](../P10/notes-outputs.txt) keeps its place in the README.

**The limit that stays:** the blind reserve did not run again, so gitleaks' numbers on it stay judged by the two runs of before, with no way to tell whether one of its misses was a reading that failed. [how-it-was-measured.md](../../how-it-was-measured.md) says it.

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| part A's cases, each `no red:` | 28, 48 with their parameters, green on the code of before ([red.txt](red.txt), 1) |
| the red of B to G | 39 failures, of 33 tests, each by its `AssertionError`; VS2 with no red, as said ([red.txt](red.txt), 1) |
| the mutants, each at its case | 81 new, 49 of part A and 32 of the tools, where it had 78, and 6 of before changed, where it had 5: 87 of 87 at an assertion of their own case, on copies whose tests are cut to the files they name (11); three declare the kit's own stop |
| the planted set's tables | the same lines but RC1's two (10) |
| the older tests | none deleted, none weakened, each with the assertions it had: the counts with the kit, the two of gitleaks' side and the CI's list, as the expectation says; and two that the linter's fixes change, beside imports and a helper's unused name in five files more |
| the suite | 1,701 of 1,701 (12), before the last correction of the green, the line on an output's kit, whose file's tests ran again after it; the acceptance runs the whole once more |
| the size | 1,156 lines added outside `docs/`, against 1,100 to 1,615 foreseen and a ceiling of 2,423 (13) |

P11 did not split, and nothing of the order of a cut was used.

## What the expectation did not foresee

Written in it at the red, before any tool changed: the check of the kit's files against their record runs as a step of the CI and not in the suite, since the instrument's observers change two of those files in every copy; a sixth mutant of before moves, with a line of the linter's; two mutants more, for that step and for a test the linter changes; and a third mutant of part A declares its stop. And at the green: an output names its kit with the version's own line read as the record's, or what a step measures in development would be refused once its version is out; with one mutant more.

## What this step does not prove

- A mutant "killed" whose child was ended from outside, at the very assertion of its case: the limit that the instrument's docstring already states.
- A parametrized case taken off its list, which only pytest's collection shows.
- That the new cases hold on Linux: the CI's two Ubuntu jobs say so, after the push.
- That a version's README is refused in the hands of whoever does not run the CI's steps: the suite alone does not read the kit against its record.
