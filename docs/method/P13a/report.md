# P13a's report: the push and the clone

*Written as the step goes, against [its expectation](../expectations/P13a.md), number by number. No time typed (decision 110). P13a, the fourth step of v1.1: its base is `796040d`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its acceptance and its first push, whose CI fell, have a section of their own, further down, and so have its second ones, with what the step cost.*

## The result

**A new branch over someone else's history is read for its own commits alone, and passes, where it was refused for what the remote already held; and ten commits over 990 that the remote has take 0.43 s as a new branch, from 49.0 s. A commit and a push go through in a partial clone by ssh. And a co-author who is on no list no longer passes in silence under another comment character, nor in a signed tag.**

- **What is asked, and of whom:** the push's destination, once a push, whenever a ref is new to it or names there what this clone lacks. A remote that fails, keeps quiet for 60 s or stands at a rewritten address leaves things as in v1.0.0, and a line says so; but past 1,000 commits, where v1.0.0 would wait for a mute one with no end, the push of a new ref stops at the 60 s (decision 182).
- **No commit left unread:** in thirteen real pushes of the suite, and in 319 random worlds of whole clones and 105 of partial ones, each really pushed, all that arrived had been read (397 commits and tags in the worlds); and no push that v1.0.0 lets through clean was refused (53 and 54, on the code with its checker's mends; 41 and 42, before them).
- **What it costs:** one connection more at a push of a new branch, 0.56 to 0.96 s on GitHub, the middle of five (26), and up to 60 s before a mute remote. In a partial clone, when a branch that it follows has moved, Git brings by itself that branch's whole history of commits and folders, and not only what is new: 9,004 objects, 976 KiB, for one commit over 3,001 (45); v1.0.0 does the same past 1,000 commits.

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| its 55 rows of cases, and the 14 of its two amendments | every one as written, on the code that lands, AR10's as the first amendment changes it, and AR15's as the second does, on this machine's Git and on the CI's; the Before of the 55 is v1.0.0's own too (34), and that of the 14 the code before each mend (47, 83 and 84) |
| the red run | 74 failures in 7 sections, the last one's the same three as the one's before it, on the CI's Git, each by its `AssertionError` ([red.txt](red.txt)); the 10 rows with no red, the amendments' AR17, AR18 and AR19, and the proof pass on the code before, as they have to |
| the push's time, 3 s and 5 s | 0.40 s and 0.43 s, the middle of three each, on the code with its checker's mends (50), and 0.40 s and 0.43 s before them (38); at the start, 0.45 s and 49.0 s (10); by the tool, over other files, 0.42 s and 0.44 s (51), where it gave 0.90 s and 48.8 s (32) |
| the other times | 12 of 12 measures within their limits: the history 43.0 s and, with a co-author in every message, 52.6 s of 60; a whole commit 0.71 s of 1 (51) |
| 54 mutants new, 18 moved, 1 out; and its amendments' 6 and 5 new | 65 new, 18 moved, 1 out. The first push's 79 died at an assertion of their own case by the acceptance's instrument, `tools/mutants.py --reasons` (67), and so do the 13 of the function that the second amendment changes, on the code that lands (87). A quick judge of the notes had said it of all before the checker, but it does not read what stops the kit on the way, which eight of them had yet to declare (46) |
| the older tests | none deleted and none weakened; those of the expectation's list changed, and no other |
| this repository's history by the new code | clean after each of the three commits that change how a message, a tag or a push is read (40), and by the mended code: 243 commits and 2,100 files (52) |
| the None-check and `tools/no_red.py` | at each commit that brings or changes a test: no test passes with the kit's functions returning None, and each test with no red has its mutant |
| the size, 1,125 to 1,355, the ceiling 2,030 | 1,371 lines added outside `docs/`, past the estimate's top by 16, by the second amendment, which the owner approved with that number (88): the push's time 92; the proof 165; the remote asked 508; a partial clone 202; `git fetch` said 128; the comment character 154; a signed tag 78; the older mutants whose line moved 19; LR4 and the two fixtures 2; the page's two numbers 21; the README's two counts 2 |

Nothing of the order of a cut was used.

## What came out otherwise

- **Decision 182 went in with the expectation's commit,** as a decision does at once ([AGENTS.md](../../../AGENTS.md), 5), and not with the second one, as the expectation's own order says; decision 183, the owner's of the same day, went with it. And PLAN.md's note of 2.8 came with the two commits that make it true.
- **One phrase of the approved text changed before its commit:** it named a note of decision 79 by its hour, which no prose of `docs/` may hold (decision 110).
- **On the push's time's own commit, the case of the tool gives the new branch's line 60 s and not 5:** the step itself says that the line is past its limit there, and over the small history it stood on both sides of 5 s. The next commit brings the final form.
- **The page of the times reads its two new numbers by name,** from v1.0.0's own measure (12), with a test, TP3, and a mutant that the copy did not hold.
- **A known false alarm, written:** the price of the comment character, which the expectation tells, is a line of [false-alarms.md](../../false-alarms.md), with two ways out, each tried (36).
- **Four lines of [not-caught.md](../../not-caught.md) are decision 183's,** each shape proved on v1.0.0 and on `main` (31 and 33). A connection string in a `.yml`, a `.properties` or a shell script is stopped already; Azure's keys pass there too.
- **An outside review of the password's rule, the owner's own, came back while the step's suites ran.** Nothing of P13a's code changes for it: its points, run again here (37), have their place at P13c (decision 183, its note).
- **The suite refused the first form of one mend:** whatever left the wait for a mute remote was caught by a generic `except`, which the kit holds only at its two doors (decision 89). It is a `finally` now, with the same cases, one more, AR17, and a mutant of its own.

## What the step caught in itself, before each commit

| What | How it showed |
|---|---|
| the line on `git fetch` never came out: the mode's own loop wrote over the name that held it | the random worlds, which ask that the line be said when a fetch would help |
| two mutants that "died" at a case which fell with no mutant too, a wrong count in the case | the cases' own answers, read one by one; the quick judge now runs each case first with no mutant |
| a forced push past 1,000 commits refused when the remote does not answer, which v1.0.0 lets through: the obvious code, and the outside rehearsal's | v1.0.0's own path, read first; it has its case, AR6 |
| Git ended alone by the kit leaves the ssh that it opened alive | a fake ssh that keeps quiet (27); the whole tree is ended now, and asked to first |
| a set built again at each item of a list, more than a square on a remote of many refs | the code read again |
| the case of the tool held to 5 s on the commit that is past them | that commit's own suite |

## What it does not see

- **The proof reads the walk's own list:** SR1 would not notice a commit that the kit lists and never searches. What searches each listed commit has its own cases.
- **The line on `git fetch` is not always said when a fetch would help:** 25 times in the 319 worlds of whole clones (53), and never in a push typed with the address and not with the remote's name, since Git gives the hook no name to look for.

## Its checker

16 findings and 9 doubts, no commit unread among them: [the triage](../skeptic/session-p13a-checker.md). What is of text was mended in this report and in the public list. What asked for code, four defects of the step's own, went in by the owner's word after [the expectation's amendment](../expectations/P13a.md), with the tests and the mutants that follow it.

## The new pinned kit

By decision 48, once the mends were in, the suite whole on their commit (2,509 tests, 61): the wheel of `f29a06d`, the pin before, kept (56); `e325cab` pinned (57); the times through the pinned Python, 12 of 12 within their limits: the push of ten commits 0.43 s and 0.46 s, of 3 and 5, the co-author's history 52.2 s of 60 and a whole `git commit` 0.71 s of 1 (58); the proof through its own hooks, in a throwaway clone (59); and the session's checks with the two arguments of the next one, that commit and the freeze's sha256 (60).

Pinned again after the mend of the first push's CI, the suite whole on its commit (2,512 tests, 94): the wheel of `e325cab` kept (89); `5e58981` pinned (90); 12 of 12 times within their limits, the push of ten commits 0.65 s and 0.68 s, of 3 and 5, more than at the first pin for the files of the last ten commits, which are others and larger: over the same files, the kit before the mend and this one give the same (95); the co-author's history 53.2 s of 60 and a whole `git commit` 0.71 s of 1 (91); the proof through its own hooks (92); and the session's checks with the two arguments of the next one (93).

## Its acceptance, its first push and its CI

*Added after that push, with the outputs 62 to 82.*

- **The acceptance, once, on `30266c8`:** the checks before publishing, each zero beside its planted one, but for the one line of a test that decision 152's note accepts (62); the dry run (63); the suite, 2,509 of 2,509 (64), and again in the CI's steps, in a clone (65); the 11 tests with no red, by 13 mutants, each at an assertion of its own case (66); the step's 79 mutants, the same way (67); the None-check, 2,509 judged and 0 passing (68); the planted and the clean sets, the same lines as at P12's acceptance (69); and 435 random worlds, 329 of whole clones and 106 of partial ones, none against what is asked of them (70 and 71).
- **One of its checks ended in 1, and it is no defect:** `tools/check_tests.py` shows a renamed test as deleted, and LR4 changed its name by the approved expectation's own row (72). A script, which first said no to three invented lines, read the whole list: its 7 lines are the expectation's, with no assertion less and no new mark (73).
- **The size:** 1,307 lines, within the estimate, 1,125 to 1,355, and under the ceiling, 2,030 (75). The acceptance's own line counted the same and printed P12's estimate and ceiling, 1,594 to 1,724 and 2,586, which its script still held (74).
- **Pushed** (`c012c39..30266c8`) with the owner's ok, by `push_close.sh` of decision 97's sha256, through the kit's own pre-push alone: 12 commits and 124 files, clean (76). The remote's 4 refs as expected, the tag unmoved (79); the 41 runs' logs scanned, clean but for the classes decision 148 accepts (80), and the runs listed the same as the scanned (81); and secret scanning's alerts, counted by the owner: 0 open and 0 closed right before the push, and the same after it.
- **Its CI fell, on the four systems, at the same 2 tests of 2,509** (77 and 78): AR15's two forms, a mute remote on a machine with no `ps`. There the kit ended Git alone and trusted it to end its ssh, which only Git 2.54.0, this machine's, does (82). No commit went unread by it; an ssh stayed with no owner. The step had proved the case on this machine's Git alone, though the owner had warned that the CI runs another: [the expectation's second amendment](../expectations/P13a.md) mends it, and decision 184 is the rule that comes of it.

## Its second acceptance, its second push and its cost

*Added at the next step's opening, with the outputs 96 to 115.*

- **Before the mend's commit was judged whole:** the test files that call Git, on Git 2.56.1, the CI's: 1,730 passed, none fallen (96).
- **The second acceptance, once, on `6d9d432`:** the checks before publishing, each zero beside its planted one, but for the one line of a test that decision 152's note accepts (97); the dry run (98); the suite, 2,512 of 2,512, on this machine's Git, 2.54.0 (99), and again whole in the CI's steps, in a clone, on the CI's (100; decision 184); the 13 tests with no red, by 15 mutants, each at an assertion of its own case (101); the step's 83 mutants, the same way (102); the None-check, 2,512 judged and 0 passing (103); the planted and the clean sets, 0 hits in the clean one's 40 files (104); 435 random worlds, 329 of whole clones and 106 of partial ones, none against what is asked of them (105 and 106); the check of deleted tests, its 7 lines the expectation's own (107); and the size, 1,371 lines, past the estimate's top, 1,355, as approved, and under the ceiling, 2,030 (108).
- **Pushed** (`30266c8..6d9d432`) with the owner's ok, by `push_close.sh` of decision 97's sha256, through the kit's own pre-push alone: 3 commits and 23 files, clean (109). The CI green, four systems of four (110), each on Git 2.56.1, its suite 2,512 passed (111): the way by `/proc` is proved on a real Linux. The remote's 4 refs as expected, the tag unmoved (112); the 42 runs' logs scanned, clean but for the classes decision 148 accepts (113), and the runs listed the same as the scanned (114); and secret scanning's alerts, counted by the owner: 0 open and 0 closed right before the push, and the same after it.
- **What it cost,** at the list prices: its one session, on Claude Opus 5.6, 322,967,199 tokens in 585 answers, most of them read again from the cache, and 109.17 dollars, by its own transcript alone (115); its checker, 8.40 dollars ([checker-launch.txt](checker-launch.txt)); in all 117.57 dollars.

## For the release's note

- **What starts to pass:** a new branch or a tag over what its destination already has; a commit and a push that need something left at the remote, in a partial clone by ssh; a co-author on the list, in the editor's message under another comment character, and in a signed tag.
- **What starts to block:** a co-author or a sign-off on no list, in the same two places; and, at the commit alone, one above a last paragraph whose every line starts with the repository's comment character, in a message given by `-m` or `-F`; and, past 1,000 commits, the push of a new ref whose destination has not answered in 60 s, which v1.0.0 would have waited for (decision 182).
- **What is printed that was not:** the wait for a remote that keeps quiet, after 2 s; that what the remote already has could not be learned, so what it may have was read again; and that a branch of the remote moved after the last fetch, so that a `git fetch` before the push would shorten the reading, last of all.
- **What it asks of Git:** nothing more than before. From Git 2.45 on, no reading of a partial clone opens a connection.

## The mutants, commit by commit

*Each new one by its name in `tools/mutants.json`.*

- **the push's time:** 5 new: `timing-push-limits-off`, `timing-push-refused-passes`, `timing-push-no-kit-passes`, `timing-push-fewer-commits`, `readme-push-of-any-reading`.
- **the remote asked, a partial clone and `git fetch` said:** 32 new: `ask-past-1000-alone`, `ask-new-refs-alone`, `ask-origin-always`, `ask-twice`, `ask-old-refs-trusted`, `ask-moved-refs-trusted`, `ask-moved-refs-trusted-below-1000`, `ask-failure-stops`, `ask-forced-stops`, `ask-rewritten-escapes`, `ask-other-failure-stops`, `ask-unanswered-unsaid`, `ask-waiting-unsaid`, `ask-waiting-said-at-once`, `ask-waits-for-ever`, `ask-ssh-left-alive`, `ask-killed-with-no-word`, `ask-only-told-to-end`, `fetch-said-of-any-ref`, `fetch-said-by-another-remote-s-refs`, `fetch-refuses`, `fetch-said-before-the-rest`, `partial-moved-branch-not-fetched`, `partial-past-1000-not-asked-again`, `fetch-unsaid`, `fetch-said-at-the-end-alone`, `reading-opens-a-connection`, `partial-reading-not-made-again`, `partial-brought-one-by-one`, `partial-brought-in-the-clean-environment`, `partial-not-given-is-unreadable`, `partial-older-git-each-ref-fetched`; 10 of before whose line moved, each the same change on today's code: `push-tracking-excluded`, `push-remote-object-kept`, `push-missing-remote-object`, `push-location-printed`, `ls-remote-off`, `ls-remote-missing-error`, `ls-remote-failure-passes`, `view-replace-inherited`, `ls-remote-by-name`, `exceptions-list-from-head`; 1 out, since what it planted is now the rule: `ls-remote-always`.
- **the comment character:** 9 new: `comments-off`, `comments-alone`, `comments-in-the-push`, `comments-not-the-commit-s-own`, `comments-string-off`, `comments-auto-off`, `comments-the-first-read`, `comments-with-the-whole-configuration`, `comments-cut-the-search`; 5 of before whose line moved, each the same change on today's code: `identity-trailers-off`, `trailers-divider`, `trailers-in-repository`, `terms-message-off`, `trailers-always-asked`.
- **a signed tag:** 9 new: `signature-off`, `signature-alone`, `signature-in-a-commit`, `signature-the-first-line`, `signature-cuts-the-search`, `signature-pgp-off`, `signature-pgp-message-off`, `signature-x509-off`, `signature-ssh-off`; 4 of before whose line moved, each the same change on today's code: `identity-trailers-off`, `history-latin1-off`, `tag-message-off`, `tag-trailers-off`.
- **the mends of its checker:** 6 new: `ask-damaged-branch-refuses`, `ask-ps-refused-waits`, `ask-notice-lost-waits`, `ask-answered-ended-too`, `fetch-one-of-two-at-one-commit`, `partial-two-remotes-asked-once`; 21 of the step's own whose line moved, or that now declare what stops the kit: `ls-remote-by-name`, `ask-origin-always`, `ask-moved-refs-trusted`, `ask-moved-refs-trusted-below-1000`, `ask-failure-stops`, `ask-forced-stops`, `ask-rewritten-escapes`, `ask-other-failure-stops`, `ask-waiting-unsaid`, `ask-waiting-said-at-once`, `ask-waits-for-ever`, `ask-ssh-left-alive`, `ask-killed-with-no-word`, `ask-only-told-to-end`, `fetch-said-of-any-ref`, `fetch-said-by-another-remote-s-refs`, `partial-moved-branch-not-fetched`, `fetch-unsaid`, `partial-reading-not-made-again`, `partial-brought-one-by-one`, `partial-brought-in-the-clean-environment`. `ask-origin-always` names the fetch side by its address, since a name reads as a rewritten one.
- **the mend of the CI's two cases:** 5 new: `ask-ps-asked-again`, `ask-below-one-level`, `ask-no-table-waits`, `proc-name-cut-at-the-first`, `proc-missing-read-as-empty`; 1 of the step's own whose line moved: `ask-ssh-left-alive`; 1 of the step's own out, since there is no `ps` to refuse: `ask-ps-refused-waits`.
