# The checker of P11, and the outside review tool's pass beside it

*Written by the orchestrator, no time typed (decision 110). The checker's brief is [briefs/session-p11-checker.md](../briefs/session-p11-checker.md), and its launch, with its cost, its ceiling and its stop, [P11/checker-launch.txt](../P11/checker-launch.txt); its return, taken from its transcript by a script, word for word but one phrase of its leak read, which names what it counted by another word than the precedent's, and is written "a subject of the owner's private life", as decision 151 does: [session-p11-checker.json](session-p11-checker.json). Each excerpt it quotes was found once in its file, and each citation held, 17 of 17, on the commit it read, `e92c166` ([P11's outputs](../P11/notes-outputs.txt), 14). The outside review tool read the same patch, in the private repository apart, by the owner's word (decision 68), at the same time, so that one triage and one acceptance hold for both; its points are here in the orchestrator's own words alone. Every finding of either that speaks of code was built again on a copy before its answer (15 to 18).*

**The checker: 17 findings, 2 high, 7 medium, 8 low, 9 of them blocking by its brief; and 10 doubts. The outside tool: 22 points, 12 of them also the checker's, 9 as findings and 3 as doubts.** Every finding of the checker's held. What is done with each, by the case that proves it ([P11's expectation](../expectations/P11.md), its last amendment):

| # | Severity | Also the tool's | What it found | Done |
|---|---|---|---|---|
| S-01 | high | T10 | the planted table, the clean set, the corpus and its bounds, the longer ids' rates and the whole commit's ratio of v1.0.0 stand under a later version, with no word | every output is judged, and those that measure no kit are a list, by name (VS8); the counts and the corpus's measures name their kit (VS7) |
| S-02 | high |  | a new record moves the constant that names its version, and with it the gate sleeps at the very release it was written for | the version whose outputs name no kit is `1.0.0` for good, apart from that constant, which stays (VS9); the glossary says how a record is taken again |
| S-03 | medium | T9 | a version's line in a form the tool does not read is taken for one in development, and both checks sleep | said, exit 1 (VS10) |
| S-04 | medium |  | a near miss, another rule's case or a clean file that gitleaks never read counts as quiet, or as clean | not read; the clean set's said beside its zero, which the page then refuses (GK1) |
| S-05 | medium | T17 | the line planted after a file's bytes is read as the value of a key that ends it: 5 of 6 such endings give a finding that the file alone does not | a line of one sign between the two, which no gap of that rule spans (GK4); and a finding that runs into the planted line fails the side (GK5) |
| S-07 | medium | T18 | with `--reasons`, a case that passes under its mutant is asked again, and can come out as killed | it is a judgement, asked once (MD8) |
| S-08 | medium | T19 | MD7 passes over a planted tool that stops at its import | it asserts the last line of a run that reached its end |
| S-09 | medium | T14 | the times name one kit, and the installed hook's may be another | the two kits' files compared, and a difference said, exit 1 (TM1) |
| S-10 | low |  | STATUS says that P11's list is done but for one name, and the rule that counts is still outside the measured kit's sha256 | said there, with the why: by design, since the harness's sha256 tells two rulers apart |
| S-11 | medium |  | the page counts as not killed a mutant whose second verdict came after an error | counted (VS12) |
| S-12 | low | T12 | a file of pytest's other name is neither read nor refused; and a helper's class with no test is refused | what a test is comes from pytest's own collection (NE3) |
| S-13 | low | T3 | a mutant's case that is a fixture, a parameter that is gone, or a test that moved into a class passes the excerpts' check | the same source (NE6) |
| S-14 | low |  | review cases that came out wrong leave the page's sentence as it was | the page says how many came out as expected; a planted case not measured is refused (RC2) |
| S-15 | low | T1 | a review case not measured is counted as a miss | apart, as decision 84 says (RC3) |
| S-16 | low |  | the start page says that the report is still to come | corrected with STATUS |
| S-17 | low |  | decision 160 gives a size with no source in the repository | a note under it: the outside plan's own estimate |
| S-18 | low |  | the docstring of part A's file says more than the file does | MP15's domains are drawn now, and MP17 is said apart |

**The tool's own ten,** which the checker did not name:

| # | What it found | Done |
|---|---|---|
| T2 | a rule that asks for the very end of a text stops matching once a line follows it | not changed: of the pinned binary's 222 rules, seven have such an anchor and one changes its verdict, the one for Sidekiq's address, which no set holds ([P11's outputs](../P11/notes-outputs.txt), 18); a set that holds it, or another gitleaks, reopens it |
| T4 | one parameter skipped in a shared list marks every test of the file as skipped | the tests that read the list, alone (ZB4) |
| T5 | the README checked alone says nothing of what a version owes | it does (VS11) |
| T6 | the first command is read as a text: a tag in a comment passes, and the form with `=` is refused | read as a shell reads it (VS3) |
| T7 | the None-check passes over a suite that pytest's own configuration stops at its first failure | each test left with no outcome is named, and fails it (NE7), by the owner's answer (decision 162) |
| T8 | the mutants' run names the kit of the folder it was given, and not that of its copies | the copies' (MD9) |
| T13 | the None-check counts a module that fails at its import as a test that ran | its tests are named as never judged (NE8), with T7 |
| T15 | `python -m tools.false_alarms`, which ran before P11, fails | it runs (NE9) |
| T16 | a suite that another test ends early is said killed or survived | not changed: either verdict already fails the run, so nothing passes by it |
| T21 | over a tree with no reader, the measured sha256 is given all the same, where it was an error before P11 | an error again (SK4) |

**The checker's doubts, and what was done.** Entered: the constant's two meanings (with S-02); which outputs prove six of the outside check's fifteen findings, a sentence of the expectation; a mutant for `.ini` and one for `.yaml`; the reasons with no total beside them, refused (VS5, also the tool's T11), for which two older tests' stand-ins gain their totals; the first command at `1.0.0`, judged too (VS3, also T22); a `skipif` made a `skip`, and a `skip` imported by its name (ZB3, also T20); the excerpts' tool, which read each test file once a mutant; and MP15's domains, drawn. No change: a data file in the kit's folder, which the build does not install unless `pyproject.toml` asks for it; and a skip inside a fixture or a helper, which `tools/check_tests.py` does not see, and says so.

**Its own limits:** read only, as its brief said: 78 calls, each judged against the brief by the session notes' watcher while it ran, 0 outside it. It read 461,916 tokens of context at its peak, under the stop of 600,000, in 19 minutes of the 45. Its cost: 6.83 dollars by its transcript at the list prices, against 5 to 9 expected. The tool that launched it also gave it two messages that the owner had written to the orchestrator, which its brief did not mention.

**What it caught:** a gate that would have slept at the release it was written for; and, in the ruler that this step rewrote so that a file not read is never a miss, the same file still counted as clean.
