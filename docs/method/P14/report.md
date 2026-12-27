# P14's report: the freeze, the measures, the README of one minute, and v1.1.0

*Written against [its expectation](../expectations/P14.md), number by number. No time typed (decision 110). P14, the last step of v1.1: its size is counted from `6374f1f`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its readers, its pinned kit, its acceptance and the way out come after, each in a section of its own.*

## The result

**v1.1.0 is better than v1.0.0 in what the owner asked to see proved before a tag (decision 163, its note), and the tree that holds it is frozen, its version's line at 1.1.0.**

- **It stops at least what v1.0.0 stops,** in each type: the reserve's 372 cases, run again and no longer blind, each as expected, and none that v1.0.0 stops let by (39); and the 257 planted, all as expected, where v1.0.0 gives 200 (23). Beyond the two sets, over 41,314 lines with a password and 57,200 with personal data, tokens or keys, in the names that people write, v1.0.0 alone stops 722, each in a class that the owner accepted by name (35 and 36).
- **What it lets by and v1.0.0 stops has a name:** 11 classes, each a line of [the public list](../../not-caught.md), counted in both READMEs and in the release's note.
- **It stops less for nothing:** none of the clean set's traps, against 17 (23); 6 of 300 ordinary lines written by an agent that never saw the code, against 7 (18). In 15,734 public files, where an alarm may be right, 539 alarm at a password against 533, 101 at a URL with credentials against 106, and 11 at a token against 15; each limit written before the run held (40 and 41).
- **It costs no more:** a whole commit of ten files takes 0.61 s on both; a new branch's push, 0.72 s against 41 s; the history of a thousand commits, 34 s against 46 s (46 and 47).
- **Its tests tell each rule:** of the 1,921 mutants, 1,913 distinct defects, the whole list killed 1,911 by their own case, once on the frozen tree, and left none living (50 and 51). The other ten, older ones that v1.1's code had moved, are brought back, and the 1,921 were judged again by the acceptance's instrument: 1,911 die at an assertion of their own case and 10 at a fall that they declare (59).

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| the ordinary lines first, since they may still change the code | 300 lines by a writer on Claude Fable 5.2 that got the kit's promise and nothing else, a process apart, 2.01 dollars and 7.2 minutes ([its launch](writer-launch.txt)); frozen before any version read them; read once by both. No class came to the owner: none is v1.1.0's alone, and the one that no page said takes one line (18 and 19). The code did not change |
| the code's freeze, and then the tree's | `2028ea2` and `cdca8c6`; from the first to the second, `src/`, the runner and the reader differ by the version's line alone. The kit's sha256 is the record's, `c9b62112...`, in every measure (20) |
| the reserve, once, by its launcher, rehearsed first | the first rehearsal did not pass, by a made-up reserve of the wrong form (25 and 26); by the owner's rule the reserve did not run that night. In its own form both rehearsals passed (27 and 28), and it ran by the owner's word: 372 of 372, no divergence, 27 of its 27 files the same before and after (38 and 39) |
| gitleaks beside it | of the 44 secrets that both read, it catches 20 and the kit 44, as at P9 (39); on the planted set, 16 of 16 keys, 14 of 20 tokens, 4 of 38 passwords, 0 of 16 URLs (21), with why (24) |
| the corpus, once, each limit written before | files with a new alarm: the password 13, of 47 at most; the e-mail 5, of 8, each with its sign written by an escape, which v1.1 finds on purpose; the home folder 1, of 1; any other 0 (40 and 41). Nobody opened a hit |
| the random ids | the four lines of v1.0.0's own ([P10b's outputs](../P10b/notes-outputs.txt), 19), letter by letter: 8.26%, 0.34%, 0.08% and 1.02% (42) |
| the times, three turns of both versions over the same files, and v1.1.0 over its own | 12 of 12 within their limits (55); beside v1.0.0, none of its 11 is slower by a tenth of a second (46 and 47) |
| items A to D, one a commit, each with its red | [red.txt](red.txt), 11 sections, each by its `AssertionError`; the five mutants that lived since P12 have each its case; the whole suite on Git 2.36.0, 2,966 of 2,968, the two others skipped, as said (29 and 30) |
| 37 mutants new, 22 moved, 1 out, 1,907 in all | 51 new, 23 moved, 1 out, 1,921 in all. Of the 14 more, five are of the ordinary lines' runner and its brief's role, two of the e-mails written with an escape, which the owner asked for with the approval, one of the file that the times leave out, and the rest of the READMEs' tool; each commit's judged on its own copy by the acceptance's instrument before it landed. Nine older ones moved besides, with the whole list's answer |
| the whole list once, each by its own case, some 97 minutes | 1,911 of 1,921, in 3 hours and 39 minutes, since each mutant that dies by another test alone costs a whole suite. What the ten were is said below. The last list, which decision 98 gives, runs after the readers, on the tree to be tagged (the owner) |
| the older tests that change, and no other | 15 changed and 4 out, each on the expectation's list; and one more, by the owner's word, for one of the ten: the kit of `test_a_kit_inside_another_worktree_is_refused` stands now in a repository of its own ([the amendment](../expectations/P14.md)). None has an assertion less, by `tools/check_tests.py` (58) |
| the suite at each commit | from 2,953 tests to 3,003, all passed at each of the sixteen before this one (57) |
| the pages' command blocks in the CI | 12 blocks, each as its page says (31), and again on this tree (56) |
| the README of one minute, some 1,300 words, and the Portuguese 1,400 | 1,289 and 1,385, by the repository's ruler. The sentence on the planted defects, 14 words in each, waits for the last list; the owner accepted the 1,303 that the English one has with it |
| the size, some 1,910 lines, the ceiling 2,250 | 2,032 lines added outside `docs/`, of them 1 in `src/`: `tools/` 810, `tests/` 506, `evaluation/` 339, the READMEs, `SECURITY.md` and AGENTS.md 233, the mutants' list 137 (57). Nothing of the order of a cut was used |

## What came out otherwise

- **Ten older mutants were out of place, and the whole list was the first to ask them again.** They are of P3 to P13a, and three steps of v1.1 had changed the kit under them. P13a asks the push's destination, and reads the trailers, by functions of their own. P13b tells where the kit stands by Git's own answer first, took a constant away, and prints the push's note where the exit code is not known. P13c finds a punctuated CPF or CNPJ glued to a letter, so that four cases of the second reading no longer needed it. Five died by another test alone, and five broke before their own. None lived, but one rule had lost its test since P13b: that the kit looks at every worktree of the repository (`install-toplevel-only`), which the tests where that mutant died do not ask. Each is brought back with its id and its rule: five by the text that today's code asks for, four by a case that sees them, one by its own test, and no line of the kit changes (59). **The step's own table asked for this to be found before:** each mutant whose lines had changed was to run alone first. Only the five of P12 did, and the 107 of the files that the tree's freeze changed. Decision 98 has the family's note, and what each step's acceptance runs from the next version on.
- **A count of the page of the method was older than the tree that it spoke of.** It gave the mutants' list 1,897 entries, by an output taken before the tree's freeze brought 24 more; the owner's reader saw it on the frozen commit. Counted again (51). Looked for in every other output that a page reads: the times named 686 files of the kit's own, and ran again on this tree (55); and four proofs of the sentence table still counted v1.0.0's tree, the modules, the decisions, the links and the mutants that declare a fall: each is counted on this one now (51 and 54), and none of the four sentences was false.
- **The same page gave another count for what it said.** From v1.0.0 on it told how many mutants die at a fall that they declare, and not at an assertion: nine. The number that the tree's freeze put there, 62, took every entry that declares something, and 52 of them die at an assertion after what they declare. The instrument's run over the whole list gives 10, and the page takes it from there (51 and 59). Each number of the pages was then compared with the one that stood in the same sentence before the step: no other changed its meaning.
- **A link of the architecture's page led to a heading that the README no longer has,** and no test reads a link's heading. Of the 2,649 links inside the repository it was the only one that led nowhere (54). The test waits for the next version, since it is code.
- **The times of v1.1.0 over its own files ran three times** before the freeze: the first with a `build/` that pip had left in the tree, the second told to read `.`, by which the tool did not leave out the one page that it has to.
- **The note of the release said three things more than the code does,** each seen by running it: "the common forms" of a password, where some still pass; that the kit says whenever it did not read a file whole, where the public list has exceptions; and three forms of an old exception that is no longer enough, where they are five (52 and 53).

## What the step caught in itself, before each commit

| What | How it showed |
|---|---|
| gitleaks' whole side failing on the sets that P12 had frozen, by two markers of documentation taken for values | the comparison on the step's copy: nobody had run it over them |
| an assertion that was always true on an older Git: `A == B if kept else C` reads as `(A == B) if kept else C` | reading the item again before it landed; by their syntax, no other assertion of the repository has that form |
| a helper called as its test module loads, which gives nothing under the None-check, so that the module falls whole | the None-check, before the suite |
| two tests of the pages that passed with every function of the tools returning None | the same check, at the tree's freeze |
| the made-up reserve of today's shapes, which the reserve's side of the harness, written for v1.0.0's, does not know | the launcher's rehearsal |
| two records whose kit the page's tool could not read, the reserve's and the corpus's | reading the tool against each output before it was brought |
| what the two public lists said and the code does otherwise, five sentences; the one that mattered said that a URL whose password's default is `password` passes, and with `DB_PASSWORD` it is stopped | each item run on both versions with the names that people write (decision 190; 34) |
| a page's address of GitHub's own, which passes here by an exception that no tool may read, and which stopped seven tests of the times | the suite; that one file is named and left out, with its case and its mutant |
| a number typed in the README's tool, v1.0.0's count of mutants | reading it on the copy; it is read from P9's output now |

## The mutants, commit by commit

- **The ordinary lines' runner, its count apart and its writer's role.** 9 new: `ordinary-alone-swapped`, `ordinary-pieces-apart`, `ordinary-other-kit-unnamed`, `ordinary-no-class-passes`, `ordinary-class-of-a-passing-line`, `ordinary-any-kit-answers`, `ordinary-unread-passes`, `ordinary-slip-for-nothing`, `readme-role-of-the-ordinary-lines`.
- **The counter's mend and the freeze.** 2 new: `counts-marker-hidden`, `measured-before-is-the-record`.
- **The five that lived since P12.** 5 moved: `password-env-read-off`, `password-substitution-off`, `password-actions-off`, `template-read-off`, `keys-reads-off`.
- **The corpus's tool.** 8 new: `corpus-pdf-unsearched`, `corpus-secrets-pdf-unsearched`, `corpus-cause-unsaid`, `versions-gain-is-all`, `versions-loss-is-all`, `versions-other-kit-unchecked`, `corpus-escape-unseen`, `versions-escape-in-some-is-in-each`; 3 moved: `measure-base-all`, `corpus-kit-unnamed`, `corpus-counts-a-pdf-as-read`.
- **The times over another repository's files.** 1 new: `timing-files-cut`.
- **The pages' command blocks, a pip set for the user and the one file that the times leave out.** 6 new: `clean-clone-plain-pip`, `pages-no-name-passes`, `pages-twice-passes`, `pages-no-case-passes`, `pages-no-block-passes`, `timing-lifted-file-read`.
- **The two READMEs, their numbers and their drawing.** 25 new: `corpus-kit-by-the-record-unread`, `again-fault-named-as-the-blind-run-s`, `mutants-first-list-is-this-one`, `readme-secrets-of-the-blind-run`, `readme-numbers-of-the-blind-run`, `versions-before-is-now`, `versions-sets-of-now`, `versions-any-other-kit`, `readme-ordinary-set-changed`, `readme-ordinary-other-kit`, `readme-ordinary-sides-swapped`, `again-divergences-unsaid`, `times-later-unread`, `times-row-left-out`, `mutants-list-not-run-unsaid`, `translated-words-unchecked`, `translated-numbers-unchecked`, `translated-commands-unchecked`, `words-digest-holds-the-numbers`, `portuguese-signs-kept`, `readme-pt-typed-unread`, `dependencies-typed`, `let-by-counts-every-item`, `opening-with-no-shape`, `drawing-portuguese-word-missing`; 15 moved: `readme-measured-old-only`, `readme-about-own-text`, `readme-pyproject-unchecked`, `rates-line-missing-passes`, `drawing-limit-typed`, `defects-counted-twice`, `defects-of-any-list`, `drawing-last-box-linked-inside`, `corpus-two-kits`, `measured-two-kits`, `kitless-one-more`, `why-total-optional`, `asked-again-uncounted`, `clean-unread-published`, `readme-push-of-any-reading`; 1 out: `readme-lead-pt-english`.
- **What the whole list found out of place.** 9 moved: `install-worktrees-fail-open`, `trailers-in-repository`, `git-error-argv`, `link-target-unsized`, `escape-break-off`, `escape-tab-off`, `escape-place-not-moved`, `escape-line-end-not-counted`, `fetch-refuses`.

## What it does not see

- **The reserve's side of the harness reads the shapes of v1.0.0 alone:** a reserve written for v1.1 asks for it to be widened first.
- **The ordinary lines are one writer's,** 300 of them, asked to come near what the gate looks for: the count compares two versions, and is no rate of anyone's repository.
- **Git 2.36 is proved on one Mac,** at each acceptance, and in no CI (decision 191).
- **One test, the counter over the whole planted set, takes nearly all of the suite's minutes,** and no part of the suite can be shorter than it (30).
