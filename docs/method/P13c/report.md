# P13c's report: the password's shapes that no list named, and the private term written another way

*Written against [its expectation](../expectations/P13c.md), number by number. No time typed (decision 110). P13c, the sixth step of v1.1: its size is counted from `a34faf4`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its readers, its pinned kit, its acceptance and its push come after, each in a section of its own.*

## The result

**A password written in a connection string, in the file where a tool keeps its own, or inside a template's expression no longer comes out as "clean"; nor does a private term that a program wrote another way than the list has it. And nothing that v1.0.0 stops is lost, but in the classes that the expectation names.**

- **The passwords:** over 454 places and 38 kinds of value, 41,314 lines, the code before the step lost 1,888 that v1.0.0 stops, in 134 places; the step's, 722, in 39, each in a class with a name (9). Over every other rule, 57,200 lines, none (11).
- **The private terms:** over 100,000 drawn texts, 226,081 hits of the look of before, each there after, with its start and its end, and 35,071 more (10).
- **What it does not close, said by name, each proved on v1.0.0 and on the commit's own code:** a password of letters alone, or with no other field, in a connection string; a literal that a template gives to a function that the kit does not know; other tools' files and a systemd unit; a term whose words are joined with no sign, with two or with a period; and cp850 with none of the letters that tell it (25 to 28).

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| the two proofs first, green on the code of before | in the first commit of the step, before any line of its code: in 27 places, the same nine kinds of value waited in a list, which the template's commit emptied; and the terms' look of before, kept in the test. Each of their four tests has a mutant on that code (30) |
| its 17 rows of cases, the terms' own T3 to T5, the texts made to attack and the counted ones | every one as written: on the copy (12), and on the code that lands, by each commit's suite; the forms of the public lists' lines, on v1.0.0 and on each commit's own code (25 to 29) |
| the red run, 146 of 261 | 143 failures in four sections, each by its `AssertionError`, 49, 26, 59 and 9, each commit's cases on the commit before ([red.txt](red.txt)); and the 3 of the counted tests, which read names that their commit brings, are left to their mutants, as said |
| 121 mutants new, 30 moved, 2 out | 122 new, 30 moved, 2 out, each dead at an assertion of its own case by the acceptance's instrument, `tools/mutants.py --reasons`, on the code of the commit that brings it (30); but for `terms-point-past-the-last`, which makes the rule raise and declares it, as said |
| the older tests | one changed, `test_a_cpf_glued_passes`, whose three forms with a letter or a `_` beside the number stand now among those that block; no other, none out, none with an assertion less, by `tools/check_tests.py` (34) |
| the suite at each commit | 2,681, 2,734, 2,804, 2,898, 2,911 and 2,911, all passed; 9 tests that measure time fell in two of the runs, with the other checks beside them, and passed once more, alone (30) |
| the None-check, `tools/no_red.py` and `tools/broad_except.py`, on each commit's own copy | none passes with the kit's functions returning None; each test with no red has its mutant; no generic `except` (30) |
| this repository's history by the new code, whenever a rule changes | clean after each of the four: 270 commits and 2,406 files on the last (30) |
| the alarms' limits | none passed, lot by lot: 13 files of the ten gain an alarm of the password's rule, where the limits add up to 61; no other rule gains one; and with 100 names of people, 0.12 files in 1,000 gain a term's hit, against a limit of 1 (14 and 15). The code measured is the code that landed, file by file, by its sha256 (32) |
| the times | 12 of 12 within their limits: the history 40.8 s, and with a co-author in each 51.0 s, of 60; with a new image in each, 55.4 s; a whole `git commit`, 0.71 s of 1 (17 and 18). A file of 1 MiB with the longest word of 100 terms all over it, at most 1.32 s of 2 (19) |
| the size, 850 to 1,000, the ceiling 1,500 | 849 lines added outside `docs/`, 250 of them in `src/` (31): the proofs 98, the template 207, the connection string, the tools' files and the URL 181, the private term 352, the CPF and the CNPJ 41, the texts 1, each with the README's count of the public list; their sum, 880, counts again the lines that a later one changed |

Nothing of the order of a cut was used.

## What came out otherwise

- **One case and one mutant more than the copy that was approved,** and one mutant pointed at another case: the texts made to attack a template's reading had no mutant that named them, which `tools/no_red.py` asks for. `template-walk-past-its-end` dies there, and a row beside it says in words what it breaks, a text of the next line. `src/` is the copy's, byte by byte (32).
- **An exception of v1.0.0 stops being enough in one form more of a class that P12 named** (decision 165, its note; [UR2](../P12/what-stops-being-blocked.md)): a URL whose user has a default, and whose password's default ends in a key's word, is taken by the password alone. It is 18 of the 21,732 lines of the grid that v1.0.0 stops, all in that URL's three places; no other form's excerpt changes (33). So is Serverless's `${self:custom.dbUser}:${self:custom.dbPassword}`, an alarm of both.
- **The four tests of the proofs had to fail on the code of before too,** where nothing was broken yet: four of the step's mutants entered there, with the text that they take in that code, and moved with it.
- **The template's own false alarm has its item, and the terms' has one with no way out by the list:** no exception ever holds a private term.

## What the step caught in itself, before each commit

| What | How it showed |
|---|---|
| a shortcut that skipped the search of a term listed with a curly quote or a dash, which lost it in 613 of 20,000 texts; and a raise on a crooked byte | the terms' proof, twice |
| a password's neighbours looked for from the string's start, for each field, past the 2 s of a text made to attack | that text; the look goes 500 characters back at most |
| 46 files of Ansible's lot with a new alarm, against a limit of 15, nearly all an example's `CHANGE_ME` or the word `password` as a default | the lots, whose limits were written before any measure |
| six older mutants that the new code had loosened, and five that live since P12, on the code before the step too | the whole of the older ones of the three files judged on the copy (22); the five wait for P14, in [STATUS.md](../../STATUS.md) |
| a test that would pass with every function of the kit returning None | the None-check's own way, over the new files |
| two mutants of the terms that the notes' quick judge had passed: one still declared the death of its older case, the other declared its own in a form that the list does not read | the acceptance's instrument, on the commit's own copy, before it landed |

## For the release's note

*Decision 176: what changes for whoever uses v1.0.0. Each line is a row of [the expectation](../expectations/P13c.md) or a note of a decision.*

- **What stops now, and passed before:**
  - a password with no quotes of its own inside a connection string, a database's, a JDBC address's or Postgres's own, in a program, a document, a log or a message (S1); Azure's `AccountKey=` and `SharedAccessKey=`, in any file (S2); and the credential in `.npmrc`, `.pypirc` and `.netrc` (S3);
  - a literal in a value's place of a template's expression, as `{{ "<password>" | b64enc }}`, a default after a space, or what a workflow's `||` gives (W3). An exception for one takes the expression, whole. A name of 8 characters or more there, a resource's or an option's, stops too, and asks for one ([false-alarms.md](../../false-alarms.md));
  - a private term of the owner's list written another way: with one `_` or one `-` between its words, in a link, with two spaces or broken at a line's end, with a curly apostrophe, by an escape, an entity or its bytes, in a saved e-mail, in an RTF, and in a file of crooked bytes or in cp850 (T1). A term has no exception: a name of two words that are common in code stops the variable of that name, and the way out is the text, or a longer line in the list;
  - a CPF or a CNPJ with its punctuation, glued to a letter or to `_`, as in a file's name (N1).
- **What passes now, and stopped before, by accident, each accepted by its name:** a literal given to a command that stands inside another command's argument, and the password of a user's pair whose user holds a `/` or an `=`, or more than 64 characters (decision 183, its note); a key's name or a path where a template asks for a name, as a chart's `index`; the message after `:?`; and a value with signs that a shell or a template reads as its own (decision 189). They come beside the classes of P12, which [its report](../P12/report.md) says.
- **What an exception of v1.0.0 no longer lifts:** that of a URL whose user has a default, whose excerpt becomes the password alone (decision 165, its note), takes in one whose password's default ends in a key's word, and Serverless's references. Over the grid, no other excerpt changes by this step (33).
- **What it goes on letting by** is in [not-caught.md](../../not-caught.md), by name; a password in a systemd unit is a line of it.

## What the pages say of v1.0.0, and P14 changes with the tag

*The README installs v1.0.0 until v1.1.0's tag, so these sentences stay until then (decision 181).*

- **[usage.md](../../usage.md), "The private terms list":** "`Blue Heron` finds neither `blue-heron` nor `BlueHeron`, which ask for a line each": from v1.1.0 it finds `blue-heron` and `blue_heron`, as whole words, and never `BlueHeron`; and it finds the letter that a program writes another way.
- **The same page, the next paragraph but one:** "The private terms cost in proportion to their list", with 1.90 s for 500 terms: the time follows what the text writes another way, and not the list's length alone. To be measured again with the text that costs most, a JSON whose accents are escaped, and terms whose longest word is in the file.
- **[not-caught.md](../../not-caught.md):** the last section's lines that this step put there, which leave with the tag; and the lines that start by "From v1.1.0", or that say it inside, which lose those words.
- **[false-alarms.md](../../false-alarms.md):** the same words, in the items on a template's name, on a term of two common words and on a notebook's prompt.

## The mutants, commit by commit

- **The two proofs, 4 new,** each on the code of before, whose text moves with the rule: `template-map-value-pardoned`, `template-name-pardoned-nowhere`, `terms-case-of-two-signs`, `fold-run-shifted`.
- **A template's text, 32 new,** beside the two above: `template-name-pardoned-anywhere`, `template-map-key-counts`, `template-chart-file-counts`, `template-lookup-default-pardoned`, `template-call-stays-open`, `template-or-forgotten`, `template-colon-no-alternative`, `template-question-no-alternative`, `template-own-variable-counts`, `template-asked-one-less`, `password-braced-default-passes`, `template-second-look-off`, `template-workflow-off`, `template-any-function`, `template-given-back-one-less`, `template-variable-takes`, `template-bar-no-alternative`, `template-else-no-alternative`, `template-and-no-alternative`, `template-bars-no-alternative`, `template-index-gives`, `template-option-gives`, `template-compared-gives`, `template-compared-before-gives`, `template-filled-gives`, `template-format-gives`, `template-member-gives`, `template-no-member-gives`, `template-group-asks`, `template-example-s-mark-counts`, `template-key-s-word-counts`, `template-walk-past-its-end`. 8 older ones moved: `password-default-passes`, `password-lookup-any-argument`, `password-template-index-counts`, `password-template-compared-counts`, `password-template-list-passes`, `password-template-path-counts`, `password-command-text-counts`, `password-shell-default-passes`.
- **The connection string, the tools' files and a URL's default, 29 new:** `connection-off`, `connection-passwd-off`, `connection-pwd-off`, `connection-spaced-sign-off`, `connection-longer-key`, `connection-alone`, `connection-neighbour-one-less`, `connection-past-a-quote`, `connection-past-a-line`, `connection-past-a-call`, `connection-arguments`, `connection-port-ends`, `connection-any-start`, `connection-a-name`, `connection-a-call`, `connection-a-key-s-name`, `connection-each-asked`, `connection-back-to-the-start`, `connection-inside-a-value`, `azure-storage-off`, `azure-shared-off`, `azure-any-size`, `npm-token-off`, `pypi-off`, `npm-auth-off`, `netrc-off`, `netrc-one-line`, `tool-key-s-name`, `url-default-ends-in-a-key`. 6 moved: `password-bare-in-code`, `url-default-drawn-passes`, `url-default-passes`, `url-default-with-no-host`, `url-default-named`, `url-default-of-the-url`.
- **The private term, 50 new,** beside the two above: `terms-second-reading-off`, `terms-json-off`, `terms-point-off`, `terms-point-past-the-last`, `terms-hexadecimal-off`, `terms-rtf-off`, `terms-octal-off`, `terms-link-off`, `terms-link-twice-off`, `terms-link-space-off`, `terms-quoted-printable-off`, `terms-soft-inside-off`, `terms-soft-off`, `terms-html-off`, `terms-html-decimal-off`, `terms-html-hexadecimal-off`, `terms-bytes-one-by-one-off`, `terms-bytes-in-three-off`, `terms-cp1252-off`, `terms-plain-letter`, `terms-latin-off`, `terms-latin-in-a-link-off`, `terms-rtf-anywhere`, `terms-equal-anywhere`, `terms-octal-alone`, `terms-bars-each`, `terms-terminal-off`, `terms-terminal-by-a-capital`, `terms-terminal-by-a-dash`, `terms-gap-off`, `terms-gap-blanks-one`, `terms-gap-break-off`, `terms-gap-hash-off`, `terms-gap-bars-off`, `terms-gap-star-off`, `terms-gap-quotation-off`, `terms-gap-plus-off`, `terms-gap-underscore-off`, `terms-gap-hyphen-off`, `terms-gap-inside-a-word`, `terms-gap-own-form-lost`, `terms-gap-place`, `terms-quotes-off`, `terms-list-s-quote-off`, `terms-dash-off`, `terms-end-inside-an-escape`, `terms-look-of-before-late`, `terms-listed-quote-skipped`, `terms-each-asks-for-the-gaps`, `terms-letters-put-again`. 12 moved: `terms-case-off`, `terms-word-no-overlap`, `terms-word-off`, `terms-word-underscore`, `terms-edge-lowered`, `terms-substring-whole`, `terms-search-quadratic`, `terms-content-off`, `terms-path-off`, `terms-message-unfolded`, `terms-hits-quadratic`, `terms-literal-regex`; 2 out, of an expression that a term in ASCII no longer runs: `terms-substring-per-line-quadratic`, `terms-word-backtracks`.
- **The CPF and the CNPJ, 7 new:** `cpf-glued-off`, `cpf-glued-after-off`, `cpf-after-a-digit`, `cpf-after-a-decimal`, `cpf-before-a-digit`, `cnpj-glued-off`, `cnpj-after-a-capital`. 4 moved: `cpf-formatted-off`, `cnpj-formatted-off`, `edge-letter-off`, `edge-decimal-before-off`.

## What it does not see

- **No connection string of the public lots alarms,** so that only the forms prove that rule: a program may write one in a way that none of them has.
- **The private terms were measured with invented lists;** the owner's own is read by each commit's hooks alone, so that what it finds more, in the owner's other repositories, no measure here says.
- **The two texts made to attack that take 2.48 s with 500 terms go to review,** which blocks: a list that long, over a file that crooked, asks for a whole-file exception or for a shorter list (19).
