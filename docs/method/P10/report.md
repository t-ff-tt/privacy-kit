# P10: the report

*Written at P10's close, its first part, in P10's sixth session, before its session checker; no time is typed in it (decision 110), the commits holding theirs. P10 ran in six sessions from 2026-12-02, from its opening's records (`10d309c`) to this part's commit. By the owner's line at the sixth session, its close comes in two parts: this one, with the report, the mechanical checks, `kit status` and STATUS with the start page; and the next session's, with the session checker, the pin, the timing, the proof, the credit line of the items' row 29 and the push, which completes this report ([the expectation, its amendment at the close](../expectations/P10.md)). Each number cites [P10's outputs](notes-outputs.txt) by section, or is marked an estimate.*

## The result

**v1.0.0 is published, its tag on a commit whose CI is green on Ubuntu and on macOS, and a clean clone installs it by the README's commands.** The tag, annotated, on `c058b4f` (193); its run, the four jobs, macOS and Ubuntu with Python 3.13 and 3.15, 7 of 7 steps each (199); `git diff 40cbbfb v1.0.0` over `src/`, the runner and the reader, one line, the version's (194). The README's 13 commands, each exit 0, a planted token refused and `kit status` 0, three times: by the local tag with no network (196), by the real URL and tag with the repository private (201), and anonymous by the real URL and tag after the opening (240).

- **The repository opened**, public by `gh api`, its name kept, not archived (238); the About and the topics equal to their sources (219 and 251); the release equal to its sentence table's row, not a draft (248); the earlier repository renamed by the owner, private (decision 147).
- **The README:** every measured number a generated block, 19 blocks each equal to its source (281); its sentence table, 104 units and 237 citations, each citation checked ([readme-sentences.md](readme-sentences.md)).
- **The blind reserve in the repository**, byte for byte the frozen one: its 27 sha256 equal before the copy, after it (29) and in the committed blobs (30).
- **Before the opening:** the checks before publishing over the whole history, every branch and every tag, on `9705d4d` (114) and again with the tag (195): the owner's terms and gitleaks each found the planted positive alone, 0 other findings; the leak skeptic, nine slices: 27 of 27 fabricated leaks found, every file read, every slice counts (141), its 533 entries, 33 of them the fabricated leaks', the 500 others in fifteen groups, answered (142; decision 151).
- **After the opening:** the Actions logs' official scan, 33 runs, each attempt: clean but for decision 148's classes, both planted ones as expected (268); the runs counted against the scanned, the same 33, at the opening's step and since (227, 235, 250 and 263); secret scanning's alerts, counted by the owner, 0 at each count (decision 152; [STATUS](../../STATUS.md)).
- **`kit status`:** the portfolio's repositories on this machine 1, its three hooks active 1 of 1, the others 0 (269).

## Against the expectation, number by number

"What the report checks" ([the expectation](../expectations/P10.md)):

- **Each case and mutant:** the reds as the expectation's amendments give each ([red.txt](red.txt), 1 to 10). P10's green, its 36 mutants each at an assertion of its own case (39); the README's tool, 29 mutants with one rewritten on today's code (69 and 70), 29 of 29 after the outside reading (81) and 32 of 32 after its second round (106); the macOS job's 8 of 8 (168). The suite 1,578 (35), 1,585 (66) and 1,587 (103) passed; the None-check, 0 tests still passing each time (36, 67 and 104); `tools/no_red.py`, 0 tests with no red and 0 with no mutant each time (37, 68 and 105). Decision 98's whole list is not run in P10, its last spent at P9 (the expectation, its acceptance).
- **The size:** the estimate 1,011 to 1,681 lines, the ceiling 2,522 (6); 1,924 lines added outside `docs/` and `reserve/` at `c058b4f`, decision 32's measure, within it (181), and by both measures (177). The second half, 429 lines against its estimate of 150 to 230, past 1.5 times, since that estimate left the README itself out (181; 84). After `c058b4f`, every commit changed `docs/` alone.
- **The P10 items:** 33 rows, 0 without a destination against the table (8). Against the README, at this close, each row by an excerpt found once (279): 28 answered in the README, 1 by section 269, 1 conditional whose condition the README does not meet, 1 the whole step, and 2 gaps, each answered by the owner: row 24, decision 56's two planned sentences on WhatsApp's number forms and GitHub's runners' paths, not said, so no claim stands unchecked; row 29, the README by its reader and its result, a credit line to its two sources in the next session (the expectation, its amendment at the close).
- **Each README number:** by `tools/readme.py`, 19 blocks equal to their sources (281).
- **The reserve's 27 sha256:** before the copy, after it (29) and in the blobs (30).
- **Each zero of the checks before publishing beside its planted positive:** 114 and 195.
- **The leak skeptic's return, by what it read:** each slice's files read whole, 0 not read, every fabricated leak found (141).
- **The mechanical checks** ([AGENTS.md](../../../AGENTS.md), 4.7): `tools/check_tests.py` from `10d309c`, 952 tests before and 1,003 after, nothing deleted nor weakened, no new skip, three tests changed with the same assertions (270); every citation record checked by `tools/citations.py` before each commit.

## What the cycle caught

- **The None-check at the green** found the reserve's four tests passing with every function returning None: their subject lived in the test module; the check moved into `tools/reserve_check.py`, each test with a red on the code before (decision 139; 32; [red.txt](red.txt), 5).
- **The clean clone's first real run** found the README's install leaving the identities list unstaged, so the planted commit failed for a reason other than its token; the README's install fixed (`b4453c6`; 46 and 47).
- **The green found two cycles:** the `mutants` block read the count of a suite that checks that block, and P10's own mutants, run after a suite that needs it; the block gives P9's last whole list alone, and P10's mutants go to this report (the expectation, its amendment at the green).
- **The logs' first preview** found 120 e-mail addresses, each the print of the identities list's two noreply addresses: the owner's class, matched by the exact address, with a planted stranger outside it (265 and 266; decision 148, its note).
- **The count of the P10 items against the README** found two rows the README does not answer, each answered by the owner before this part's commit (279).

## What changed from the expectation, and why

The expectation's amendments say each change where it happened ([the expectation](../expectations/P10.md)): the owner's block before the red (decisions 131 to 138); the None-check's finding (decision 139); the publication's pre-mortem (decisions 140 to 150), which put the macOS job, the README's macOS line and the tag before the opening (decision 146) and the owner's steps in the browser (decision 147); the leak skeptic's round and its answers (decisions 149 and 151); after the opening, each push a publication (decision 152); and, at this close, `kit status` and the items against the README.

## P10's close

- **This part:** the sixth session's opening checks (258 to 264); the logs' scan's four outputs brought, kept in the session notes until the first push after the opening, which carries them (265 to 268); `kit status` (269); the mechanical checks (270); the P10 items against the README (279); STATUS and the start page.
- **The next session's part:** the credit line of row 29; the session checker; the pin (decision 48); the timing, on AC power, and the proof; the acceptance of the push's last commit; the two checks before publishing; the dry run; the push by decisions 152 and 97, with the owner's alerts count and ok; its CI to green; the logs' scan of its run. Then this report is completed with them.

## What was not done, and why

- Decision 98's whole list, not run in P10: its last was spent at P9.
- Decision 74's pass of the review tool over the whole kit (decision 103), and P7's C4, C5 and C8 (decision 105): cut from v1.0.
- A linter with a complexity rule and a type checker in the CI, and `kit --help`'s sentence and the package's docstring narrowed as the README's first line: v1.1 ([STATUS](../../STATUS.md); decision 141).
- Decision 56's two sentences on WhatsApp's number forms and GitHub's runners' paths: not said in the README (the owner's answer at this close).

## The cost

- **P10's five measured sessions:** 18 points of the week for all models, 0 of the Fable week, 856,374,894 tokens raw, 275.09 dollars weighted (280), the third's nine agents of the leak skeptic, 69.60 dollars, among them (138 to 140). The sixth session is measured at the next opening.
- **The CI while private:** three runs of the four jobs, 6.588 dollars (estimates by the rates; 280); the month's billing, read by the owner after the second push's run: 12.29 of the plan's 18 dollars left (189). On the public repository the standard runners are free (decision 73).
