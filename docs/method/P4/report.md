# P4: the secrets of 2.2

*The step's report, written on 2026-11-25, from 04:58, by `date` ([AGENTS.md](../../../AGENTS.md), 3.6). The expectation is [expectations/P4.md](../expectations/P4.md), written from 04:21, before any code, and committed before it, with the re-freeze, in the step's start commit (`d5198c6`); the decisions taken at the step's start are 53 (the reserve agent's doubts of P4) and 54 (a hash the manual check reads as digits). The red runs are [refreeze.txt](refreeze.txt), with [red-refreeze.txt](red-refreeze.txt), and [red.txt](red.txt); the acceptance is [acceptance.txt](acceptance.txt), its first run, on the final tree. Each number below that comes from an output is a citation in [citations.json](citations.json), checked by `tools/citations.py`. P4 has the session's checker, not the blind reviewer; the pinned installation and its timing come at the close, on the owner's machine.*

## Against the expectation, number by number

| What the expectation said | What happened | The source |
|---|---|---|
| the re-freeze: FZ1, FZ2, FZ5 and FZ6 fail on the generator frozen at P1, FZ3 and FZ4 pass | 4 failed, 2 passed | [red-refreeze.txt](red-refreeze.txt) |
| P1's 185 cases build the same bytes | the same sha256 before and after, of their bytes and of their expected results | [refreeze.txt](refreeze.txt), 2 |
| the red run: the rules end at P0's guard, exit 4; the runner does not exist; the hook prints its "not yet"; `--kit` is unknown; the timing tool names the tests' detectors | 120 failed in `tests/test_rules.py`; `No module named 'evaluation.runner'`; in `tests/test_install.py` 7 failed and 4 passed; 3 failed of CT1, CT2 and T6; the tests of today 333 passed; and the five reasons, each its line | [red.txt](red.txt) |
| the suite green | 469 passed | acceptance, 1 |
| no test passes with every imported function returning `None` | 469 tests run, 0 still passing | 2 |
| the proof still passes | PASS | 3 |
| 78 new mutants, 341 in all, each killed by its case, at an assertion of its own | 341 of 341; the 78 new, each at an assertion of its own case | 4 and 8 |
| the freeze holds, on the re-freeze | "frozen: 5 files; all match" | 5 |
| 55 new test functions and 15 changed, none deleted | 235 tests before, 290 after; the 15 changed, the ones the expectation names; none deleted; exit 0 | 6 |
| 778 to 1,105 lines outside `docs/`; ceiling 1,658 | 904 added, within the range and the ceiling | 7 and 12 |
| the kit on both sets: every planted case of its rules in a content or a path as expected; no finding of its types in the others; no clean hit | by rule and place, 10 of 10, 12 of 12, 16 of 16, 14 of 14 and 10 of 10; 129 others with 0; the clean set, 26 files, 0 hits | 13 |
| the limits, with the kit's rules: 10 files within 1 s, 1,000 within 10 s, every file read clean, the trap in review within 5 s, the installed hook within 1 s | 10 files 0.172 s, 1,000 files 1.658 s, the trap 2.127 s in review, the hook 0.172 s, exit 0; 6 of 6 within | 11 |
| the tool on this report: every citation `ok` | the tool's verdicts | [citations.json](citations.json) |

**The size, piece by piece** (by `git diff --numstat` against `8623160`, lines added, the acceptance's 12, summed by a script of the orchestrator's): the code, 281, against 243 to 370: `rules.py` 98 against 110 to 160, its five rules shorter than estimated; `cli.py` and `engine.py` 19 against 12 to 25; the re-freeze 29 against 22 to 35; `evaluation/runner.py` 69 against 65 to 95; `tools/counts.py` 54 against 30 to 45, by the report's lines of the misses, the crossings, the clean hits and the clean files in review; `tools/timing.py` 12 against 4 to 10, by its one list of detectors (below); the tests: `tests/test_rules.py` 328 against 260 to 360, `tests/test_runner.py` 49 against 70 to 110, `tests/test_install.py` 31 against 25 to 45, the other tests 55 against 30 to 50; the mutants' list 160 against 150 to 170. In all, 904, inside 778 to 1,105 and under the ceiling of 1,658; the whole over the code, 3.22.

**The cases and the tests:** 55 new cases, by a script of the expectation's tables: 19 happy, 9 edge, 18 negative and 9 adversarial; 55 new test functions, which pytest runs as 131 tests (`tests/test_rules.py` 120, `tests/test_runner.py` 6, and 2, 2 and 1 in the install, counts and timing files); 15 tests changed, each named in the expectation; H1 lost its pre-commit name, which H7 replaces, so the suite went from 339 to 469.

**The session:** P4, from its expectation at 04:21 to this report at 04:58, by `date`; the start checks, the owner's five answers (decision 53), the AWS example's check, the re-freeze and decision 54 came from 03:51.

## The limits, measured

`tools/timing.py --python`, with the kit's rules and the tests' stall for the trap, by a pip-less venv whose `.pth` points at `src/`, the pinned installation's stand-in: a commit of 10 of the kit's files in 0.172 s and of 1,000 in 1.658 s, every file read clean, which also shows that the kit's own 193 files pass its rules; the trap in review in 2.127 s; the slowest search 0.022 s; and the installed pre-commit hook, which now runs the commit mode, in 0.172 s, exit 0 (the acceptance, 11). On 1,000 files the rules took 1.658 s, where the tests' detectors took 0.281 s at P3 (one run each), within the limit of 10 s. The pinned installation's own hook is timed after the pin, at the close.

## What the cycle caught

- **A hash that the manual check read as a CNPJ.** The provisional hook refused the step's start commit: the re-freeze's new sha256 of `evaluation/planted.py` held a bare run of 14 digits, which the manual check counts as a CNPJ with no check digit; 1.034% of sha256 digests do, by a script. The second time of decision 41's family, put to the owner ([AGENTS.md](../../../AGENTS.md), 1.4): until P6 retires the check, such a hash changes by a wording of its file, each swap recorded, and only a hash that cannot change comes back (decision 54; [hash-swaps.txt](hash-swaps.txt)). The first wording cleared `planted.py`'s hash and left a run of 14 in the freeze file's own, which the records cite, so the script then required both.
- **A line of the orchestrator's read as a password assignment.** The marker's loss printed "token" followed by a colon and a number of 8 characters; the manual check refused it; the line was reworded.
- **A number from the orchestrator's head.** Decision 53's first text put the token marker's loss at about once in a billion; the script gives at most 1.58 in 10 million, for Slack's user token, whose body is hexadecimal ([marker-loss.txt](marker-loss.txt)); the decision was fixed before its commit.
- **Test sources that the kit and the manual check would refuse.** Read against both before the red run: a URL helper whose scheme stood right before its `://`, which the kit's own rule would block in its own test file once the hooks run it; a host in a subdomain of `example.com`, which the manual check does not take as reserved; and a dictionary whose key and value were both a "your" marker followed by a colon. Each was rebuilt at run time, the scheme written apart.
- **Three of P3's mutants moved.** The place and the path added to two searches, and the hook's new indentation, left `path-not-scanned`, `path-name-by-name` and `hook-not-yet-blocks` with no excerpt; a script that checks every excerpt to occur once found them before the whole list ran, and each was moved, the same mutation on the line as it is now.
- **Kills that would not have been at an assertion.** RN3 to RN6, as first written, expected the runner's error by `pytest.raises`, so a mutant that stopped a refusal would have ended at "did not raise", or at the error itself, not at the case's assertion; before any mutant ran, they compare what a helper returns, the result or the error's message.
- **A tool's mutant that could not die.** The timing tool named the kit's rules in its first line but ran its commit measures by a list of its own; a mutant that put the tests' detectors back in one of the two would have survived, since the kit's own files are clean either way. The measures and the line now take one list, `DETECTORS`, and `timing-tests-detectors` dies at T6.
- **P0's guard, tested by a process with the kit's own rules.** `tests/test_cli.py`'s no-rule case ran `kit scan` as a process, which, from P4, has rules; it runs in process with an empty list, the same guard.

## What changed from the expectation, and why

- **The base of the check of deleted tests and of the size:** `8623160`, the commit before the step's start commit, not the start commit, so that the re-freeze's changed tests and lines, which the start commit holds, show in the counts; the expectation counted them in the size.
- **RN3 to RN6** compare a helper's return with the runner's result or the error's message, not `pytest.raises` (above); what they check is what the expectation says.
- **The timing tool** takes one list of detectors for every measure and for its first line; its child imports that list from the tool itself.
- **The re-freeze's freeze file** is `b438224729b0effa62db80486bdd942d1759d4033da609df69092e27baac350e`, after decision 54's wording, not the first one computed ([refreeze.txt](refreeze.txt)).
- **Decision 54** came after the expectation, at the start commit's refusal; it changes no case.

## What was not done, and why

Nothing of the expectation was left out. What stays out stays as it said: the message, the tag's message and the identities (P6), the push mode (P7), the personal data (P5) and the private terms (P6); the forms that are not an assignment by `=` or `:`; a token outside the six vendors. To the list:

- **the README (P10):** a password written without quotes outside a configuration file or a shell script passes (decision 53, PLAN.md, 6); a comparison, an arrow and a typed annotation are not assignments; an unquoted configuration value of several words counts by its first word; a value read from a shell command, `$(...)`, passes as a read;
- **the pin and the installed hook's timing:** at the close, with the step's commit (decision 48).

## The cost

The main session wrote the code and the records; no agent ran in the step. The session's checker comes at the close, with its cost computed before its launch.
