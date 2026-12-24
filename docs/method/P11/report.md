# P11: the report

*Written at P11's green, no time typed in it (decision 110). P11, the second step of v1.1, the missing proofs and the instruments, before any rule changes: [its expectation](../expectations/P11.md), decision 160. Its base is `d2de05f`; its red, `8500e3e`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its acceptance is of the push's last commit, so its outputs, and the push's own, come with the next one ([decision 152](../../DECISIONS.md)).*

## The result

**What v1.0.0 already does right now falls at a case of its own when it breaks; the tools that judge it say when they could not; and v1.0.0's numbers cannot stand under another version's name. Nothing in `src/`, the runner nor the reader changed.**

- **The missing proofs (A):** 28 cases, 48 with their parameters, all green on the day they were written, as they had to be: each is proved by its mutants, 49 defects planted one by one, each of which falls at an assertion of its own case (11). Of the 49, 37 passed the whole suite of before unseen (2 to 4).
- **The check of deleted tests (B)** says a base that is no commit of the clone, as the zeros that GitHub gives a branch's first push, and counts a skip over a whole file, or a whole class, for each of its tests, and one that a shared list holds, for the tests that read it.
- **The mutants' instrument (C)** asks a verdict that is no judgement once more, in fresh copies, and prints the first cause beside the second verdict when they differ; a suite that died is an error, where it was "survived"; a step of the tool's own that fails leaves that mutant not judged and the run going on.
- **The other tools (D):** the None-check runs in the instrument's environment, so that no switch of the machine's cuts it short, and says a pytest that did not reach its end, and names each test left with no outcome; `tools/no_red.py` refuses by its file a test that it does not read, and `tools/excerpts.py` reads that each mutant's case is a test, both by what pytest itself collects; and three small ones.
- **The numbers and their kit (E):** one list of the measured files, in every folder of the kit, `tools/measured.py`, and their record at the tag `v1.0.0`, `evaluation/measured.sha256`. Once a version is another than the one measured and holds no `dev`, a file that differs, a first command that installs another version, or an output of a measure that names no kit, or another, is a problem of the README, each output judged but those that measure no kit, listed by name; and two outputs of different kits are never joined in one block, whatever the version.
- **The linter (F):** ruff 0.17.8 in the CI, before the suite, with what else fails in seconds; its version and pytest's pinned in the `dev` extra alone; fifteen fixes, none in a file of the harness, and six exemptions, each with its why, in `pyproject.toml`.
- **gitleaks' side (G):** one run gives its verdict and the proof that it read each file, by a line planted after the file's own bytes, so that a file never read is neither a miss, nor quiet, nor clean; its exit for what it finds, 9, is one that nothing else has; and a word on its standard error fails its side. The planted set's review cases are judged, and not only counted.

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

## After its two reviews

*Added after P11's checker and the outside review tool read `e92c166` ([the record](../skeptic/session-p11-checker.md); decisions 161 and 162). The numbers of the sections above are the first green's.*

The checker gave 17 findings, 2 of them high, and the outside tool 22 points, 12 of them the checker's own. Each that speaks of code was built again on a copy, and each happened (15 to 18). Two change nothing, with their why in the record; the others are fixed, red first: 29 failures of 26 tests, then 2 of 2 for the None-check, each by its `AssertionError` ([red-review.txt](red-review.txt)).

**What this report claimed and the code did not hold:** that v1.0.0's numbers cannot stand under another version's name, where three of the seven outputs that measure the kit were judged, and the gate would have slept once a new record moved its constant; that a file gitleaks did not read is never taken for a result, where that held for a must-block case alone; and that `tools/no_red.py` refuses each test it does not read, where it knew two forms of them.

| What was run again, on a copy of the tree | What came out |
|---|---|
| the suite | 1,724 of 1,724 (26) |
| the mutants, new or moved | 48 of 48 at an assertion of their own case: 36 new, 117 of P11's in all, and 12 that a fix moves (22) |
| the older mutants of the eleven files that the fixes touch, and part A's, but for one that runs the counts whole | 269 of 316; the other 47, whose copy had lost a test file that theirs reads from, in a second run: 47 of 47 (23 and 24) |
| the None-check | 1,724 tests judged of 1,724 collected, 0 still passing (25) |
| both rulers, over the planted and the clean sets | the same verdict on every case that gitleaks reads (20) |
| the planted set's tables | the 183 lines of P10's record, in their order, and 4 more: the review cases' two, the kit's own, and the 3 below (21) |
| a file that ends in a key and no value, 7 endings | the same findings alone and as the ruler writes it (19) |
| the size | 1,555 lines added outside `docs/`, against 1,100 to 1,615 foreseen (27) |

**What the None-check showed as soon as it changed** (decision 162): 48 tests, part A's whole file, had never been judged by it, since a parameter built the kit's rules at the file's import, and one of this step's own, VS2, passed with every function returning None. The acceptance would have counted the first as one test that ran. Both are corrected, with their mutants run again.

**A line that came out different, and its cause.** The first tables after the fix said that gitleaks had not read the file of 3 cases, where P10's record says 0. Each reading was proved: three of the five planted review cases are binary files, which gitleaks skips, and which its side had counted as quiet. The count of P10's record is of the cases that must block, and is still 0; the three have a line of their own. No published number changes.

## Its acceptance and its push

- **On the push's last commit, `4222f60`, before it:** the suite, with nothing beside it, 1,724 of 1,724 (30); the None-check, 1,724 judged and 0 passing (31); the 26 tests with no red, by 55 mutants, each at an assertion of its own case (32); the step's other mutants, 78 of 78 (33); the CI's steps in a clone (34); the planted set's tables, as above (35); the checks before publishing, each zero beside its planted one (28); and the dry run (29).
- **Pushed** (`1809626..4222f60`) with the owner's ok, by `push_close.sh` of decision 97's sha256, through the kit's own pre-push alone: 9 commits and 127 files, clean (36). The CI green, four jobs of four, Ubuntu's two among them (37); the remote's refs as expected, the tag unmoved (38); the 38 runs' logs scanned, clean but for the classes decision 148 accepts (39), and the runs listed the same as the scanned (40); and secret scanning's alerts, counted by the owner right before it, 0 open and 0 closed.

## What this step does not prove

- A mutant "killed" whose child was ended from outside, at the very assertion of its case: the limit that the instrument's docstring already states.
- A parametrized case taken off its list, which only pytest's collection shows.
- A skip inside a fixture or a helper, which `tools/check_tests.py` does not see, and says so.
- That a version's README is refused in the hands of whoever does not run the CI's steps: the suite alone does not read the kit against its record.
