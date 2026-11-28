# AF: the audit's fixes, before P8

**The price of the worst case without this piece** ([AGENTS.md](../../../AGENTS.md), 1; decision 45): without AF, the README's count of mutants killed holds mutants that only crashed the kit or its harness, a proof false by construction; P9's single blind run builds each case by `git add --all`, which on this machine leaves out in silence a path the home's ignore file names and lets a case's own attributes rewrite its bytes, so a case would be measured on files it does not hold, once, with no second reading; a tag's review line or a raw error stops that run midway; a line of `.privacy-kit/identities` that Git records otherwise blocks its author with no word of why; and a key written `api-key` passes. AF's ceiling (below) is spent before P8 measures with the runner and before P9 freezes the code.

*Written on 2026-11-28, from 06:37, by `date`, before any of its code ([AGENTS.md](../../../AGENTS.md), 3.1); the first version is `f68084e`. The step is the row AF of [PLAN.md](../../PLAN.md), 3 (decision 82): the audit's triage's section 6 whole, with the owner's answers at AF's start, decisions 82 to 86. The start record is [AF/notes-outputs.txt](../AF/notes-outputs.txt), sections 1 to 4 and 7 (the session's checks, the credential, the previous session's points and tokens, the CI's last run); the numbers this expectation cites are its other sections.*

*Revised on 2026-11-28, from 07:29, by `date`, before any code and before the red run, after the owner's reading with an independent check (three readers and a skeptic, each point checked in the code at `f68084e`), with its fifteen swaps: the observer reads also a crash that reaches the test, and Stop, by where it was born, with a death a mutant declares (A); the sweep by the new text's difference; the first check of the suite in an observed copy; a limit per run in the mutants' tool and the harness's group killed; the tests with no red listed by a script from the column "Before"; decision 86 recounted by `tools/no_red.py`'s own `touched()`; every exception of a case's build not measured; a mutant for each class of decision 84, with the calls one by one and a tag built in phase 1; the outcomes' order and the review lines read by their reason first; Git's trimming alone in the kit's identity reading; the read-back's message, tag message and tag name; the outcomes' mutant that is not equivalent; and no parametrized function that mixes ids with and without a red.*

*Split on 2026-11-28, at 07:57, by `date`, by decision 87, before any code: this file holds AF's part, what P8's measure and P9's harness need; the rest of the revised expectation, every row moved whole by its id, is AF2's, [AF2.md](AF2.md), after P8 and before P9's freeze. The owner's answers (a) to (c) are decision 86's and 84's notes of this time and decision 87.*

## What changes, and why

- **A. The mutants' instrument** (`tools/mutants.py`, `tools/mutants.json`; the triage's 1.1). A mutant counts as killed only when its case fails at one of its test's assertions and nothing died on the way that the unmutated run does not die of, beyond what the mutant declares. Three ways tell it. Before a mutant runs, its new text is swept for a name it adds that the module does not bind. While it runs: an observer appended to the throwaway copy's `src/privacy_kit/cli.py` and `src/privacy_kit/engine.py` notes each error that escapes a mode, `Stop` included, by its class and the module and function where it was raised, never its message, and each search that fails in the engine's child; and the case's own failure line, read with `--tb=line` as `--reasons` already reads it, must be an assertion of its test (an `AssertionError`, or pytest's `Failed`). A note or a failure line that the unmutated run of the same case does not give, and that the mutant does not declare in a new field of the list, `declared`, turns "killed" into "error"; a declared death that does not happen is an error too. Each pytest run of the tool has a limit, past which the mutant is an error, never killed. The two mutants found are rewritten to their intent; `config-after-search` is rewritten so that it changes the order alone, and CF7 is given the mark that tells a search happened; KR5 is added.
- **B. The cases' build** (`evaluation/reader.py`, `evaluation/runner.py`; the triage's 1.2; decision 82, (b)): one function builds a case's repository for both: each file by `git hash-object -w --no-filters`, the index by `git update-index --add --cacheinfo`, so that no exclude and no attribute, the user's or the case's own, applies; then, for the reader, the commit by `git write-tree` and `git commit-tree`, and the tag; and, after every build, the read-back of what Git recorded (the index's or the tree's paths and bytes, the author and the committer as `git var` gives them, the commit's and the tag's objects, the tag's name in its object and its ref), compared byte by byte with the case, refused otherwise with the reader's error, naming the field and never the value. Every text of a case is turned into bytes by one rule, the paths': UTF-8, with a byte that was not UTF-8 kept as it came (`surrogateescape`); a text that does not turn is a build's error of its field.
- **C. P9's run** (`evaluation/runner.py`, `evaluation/reader.py`; decision 84): `run_places` in two phases, chained: every case built and read back first, its tag included; then the kit on each built case. A case decided without the kit is "not measured", with its class; what depends on the kit's output is an outcome of its own, which `same()` never equals to an expected one; when a case meets several, one order decides. The reader's `load` refuses a case by its field, its id included, and reads on. A generator's `build()` that raises on one case makes that case "not measured", `generator: <class>`, and the read goes on (decision 84, its note of 07:57).
- **D. An identity's shape in the reader** (`evaluation/reader.py`; decision 85, (2)): the reader splits an identity by the last ` <` and the final `>` alone, judging no character; the read-back against Git decides (B). The kit's own reading of a list's line is AF2's.
- **E. The reader's raw errors** (the triage's 2.1): a generator's wrapper that exits 0 with nothing written, and an unhashable rule or place, become the reader's own errors.
- **F. The clean set's zero for the push and the tag** (the triage's 2.1, P7-6): clean cases with a tag, through the runner's push mode; and PLAN.md, 3's sentence narrowed to the places the clean set holds, the tag's by these cases.

AF2's, by decision 87: the kit's reading of an identity, the product's missing proofs, the generic red's rule and its one-time check, the keys' separators, the triage's 3.1 on the reader and the runner, and the whole list's own findings ([AF2.md](AF2.md)).

What does not change: the frozen files of `evaluation/` (`clean.py`, `digits.py`, `filler.py`, `masked.py`, `planted.py`; their sha256 file), the engine's search and its limits, the exit codes, the exceptions list's format, the installer's hook text, the CI's workflow, the reserve (unread), and the files' runner, `run`, which stays as it is and out of P9 (decision 84, (1)).

## The piece and its model

- **What it promises:** a mutant counted killed only when its case fails at its own assertions, by no death the unmutated run does not have and the mutant does not declare; a case of the blind reserve measured only on what Git recorded, byte for byte the case, its build and its reading by one rule; P9's run whole, its not measured cases counted apart and its kit's answers never out of the score (decision 84).
- **What it protects against:** a proof false by construction (a crash counted as a kill); a silent error of the harness in the single blind run.
- **What stays out:** P9's own script, its sentinel case and its harness's sha256 (P9, by decision 84's rule); P9's pre-flight's measures of the reserve's generator; the files' runner; a tool of the method run by a test as a process of its own (`tools/citations.py`, `tools/ci_steps.py`), whose death the observer does not see and whose failure line is the test's own: its mutants keep the reading of today, and the citations' mutant that dies in a `KeyError` (the triage's 3.1) goes to the cleanup before P9's freeze; Git's other levers on a case's build beyond the ones measured. And AF2's parts (decision 87).

### The design, where the plan leaves room

- **The observer.** `tools/mutants.py` appends, to the copy's `src/privacy_kit/cli.py`, a wrapper of `run` that writes, for any exception that escapes it, `Stop` included, a note `<class> at <module>.<function>`, the function where it was raised, read from its traceback's last frame, never its message, to `.mutant-observed` at the copy's root, found from the file's own place, and re-raises it (since DR10, at AF's close, by a context whose exit notes it and lets it go on, so that the copy holds no generic `except` of the instrument's own); and, to `src/privacy_kit/engine.py`, a wrapper of `Engine.search` that writes `failed search` when a search fails. Appended after the mutant is applied and after the sweep, it never meets a mutant's excerpt; it lives only in the copy, and the copy's file is no file of the kit's (`own_files` reads the copy's list). The tool's first check, that the suite passes unmutated, runs in a copy with the observer, the same form as every run it judges.
- **The verdict.** A mutant's case runs with `--assert=plain --tb=line`; its failure lines are read as `--reasons` reads them. With exit 1, the mutant is "killed" when every failure line is an `AssertionError` or pytest's `Failed` of its own test file, and the notes and the failure lines that the unmutated run of the same case does not give (made only when the mutated one gives any) are exactly the ones the mutant declares; else "error (<what>)": "the kit stopped: `<note>`", "the case fell by `<class>` at `<file>`", "a declared death did not happen". The list's new field, `declared`, holds the notes a mutant's intended death leaves (a mutant whose purpose is the error that escapes, the search that fails, or a refusal by `Stop`, as `git-var-traceback`, `toml-deep-uncaught`, `exceptions-deep-crash`, `scan-list-unnamed`, `engine-no-restart` and the identity's `identity-crud-*`); a mutant with no field declares none. `--reasons` gives the same judgement. Each pytest run of the tool has a limit (300 s a case, 1,800 s the whole suite), and a run past it is "error (past its limit)".
- **The sweep.** Before the observer is appended: the names read as globals in the mutated module's functions that the module does not bind and the builtins do not hold, minus the same names of the unmutated module; a name left is "error (its new text names an undefined name: <name>)", with no run. So `__file__` read in a function, which the module does not bind by its symbol table, stays out unless the new text adds it.
- **The build.** `reader.build(case, folder)`: a new repository (`git init -q --template= -b main`, the caller's `GIT_*` dropped, the global configuration nulled, the system's off, as today); every text turned into bytes by the paths' rule; each file's blob by `git hash-object -w --no-filters --stdin`, the index by `git update-index --add --cacheinfo 100644,<blob>,<path>`; the identities list's default line as today; then the read-back: `git ls-files -s -z` gives exactly the case's paths, each blob's bytes (`git cat-file blob`) the case's bytes, and `git var GIT_AUTHOR_IDENT` and `GIT_COMMITTER_IDENT`, with the case's identity in the environment, the case's pair. `reader.commit` builds, then `git write-tree`, `git commit-tree -F -` with the fixed date and `git update-ref`, then the tag by `git tag -a --cleanup=verbatim -F -`; and reads back the commit's object (its author's and committer's pairs, its message's bytes) and the tag's (its tagger's pair, its message's bytes, its `tag` header) and the ref `refs/tags/<name>`. A difference is `reader.NotFaithful("<field>")`: the field (`paths`, `bytes of file <n>`, `author`, `committer`, `message`, `tagger`, `tag message`, `tag name`), never a value. Any other exception of a build is `reader.BuildError("<step>")`. `run_places` takes the build and runs the kit on its index, as today.
- **The outcomes of the places' run.** Phase 1 gives each case its build, its tag's commit and its revisions resolved, or `{"outcome": "not_measured", "why": <class>}`, the classes `interface: <field>`, `generator: <class>`, `recorded otherwise: <field>` and `build: <step>`; phase 2 runs the kit on the built ones only, each case's calls (the commit mode, the message mode and, for a tag, the push mode) within 120 s together, its process group killed past it. Each call's output is read line by line, a review line by its reason first (a path's or a name's review by the engine's time or failure, `[a path whose ...]`, `ref [a name not searched]`, the message's, is "time" whatever its place), then its place. A case's outcome is the first that holds, in this order: `stopped` (an exit outside 0, 1 and 3 in any call), `harness time`, `incoherent` (a summary line that disagrees with the exit code or the lines read, by the grammar of `summary()` and `told()` in `cli.py`: `clean`, `blocked: <n> finding(s)`, `; <n> file(s)` or `place(s)` `in review`, `review: <n> file(s)` or `place(s)`; or no summary), `unread` (a line read by no shape), `unread path` (a shown path that matches no file of the case or two), `time`, `block`, `review` (a message's or a tag's review joins it with no file), `pass`. Between `block` and `time`, `time` wins: a file not searched may hide a finding, and the published number is never better than the kit. `same()` is false for every outcome but `pass`, `review` and `block`.
- **The identity, in the reader.** The reader's `identity` and `person` split by the last ` <` and the final `>` alone, judging no character; whether an empty name or e-mail stays refused follows what `git var` records (AF2's AI4, to be validated).
- **The tests with no red.** A case's column "Before" opens with `red:` (it fails at its assertion on the code before), `no red:` (it passes on the code before, or it reads a name the code before lacks) or `unchanged:` (an existing test, not changed by AF); a script lists every `no red:` row, each named by a mutant of the table below. Where the code before raises on purpose, the test keeps the exception's class in a value and checks it in one assertion, as X11 does (`tests/test_exceptions.py`, lines 133 to 138), so its red is an assertion's; a name the code before lacks is read at the call, as `tests/test_ci.py`'s `tool()` reads its module, never imported at the file's top, so that one missing name never breaks the collection; and such a test stays `no red:`, with its mutant.

## The cases

Each with its axis (H happy, E edge, N negative, A adversarial within the model) and its result before AF's code and after it. Every value is built at run time, by the planted generator's own functions or by letters at run time; no key's spelling and no value is written whole in a test's text.

### A. The mutants' instrument

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AO1 | N | a fabricated mutant of the kit whose new text raises at run time inside the commit mode (a call given one argument too many), its case a test that expects exit 1 | red: `killed` | `error (the kit stopped: TypeError at cli.<function>)` |
| AO1b | N | a fabricated mutant of `evaluation/reader.py` that raises inside `validate`, its case a reader test | red: `killed` | `error (the case fell by <class> at evaluation/reader.py)` |
| AO1c | N | a fabricated mutant of a kit module a test calls directly (a function of `personal.py`) that raises | red: `killed` | `error (the case fell by <class> at src/privacy_kit/personal.py)` |
| AO2 | N | a fabricated mutant of a rule whose body raises inside the engine's child, its case a test that expects a finding | red: `killed` | `error (the kit stopped: failed search)` |
| AO3 | E | a fabricated mutant of the root handler's fixed line, its case TB2, whose unmutated run itself ends in the root handler (decision 69) | no red: `killed` | `killed`: the note is the unmutated run's too |
| AO4 | H | an ordinary mutant of the list (`exit-review-wins`) | no red: `killed` | `killed`, nothing noted |
| AO5 | N | `--reasons` on AO1's mutant | red: `at an assertion of its own case` | `not at its own assertion (the kit stopped: ...)`, exit 1 |
| AO6 | A | a fabricated project whose `src/privacy_kit/cli.py` holds a `run`, and whose one test fails when that file holds anything appended | red: the first check passes, every mutant `killed` | `the suite fails unmutated`, exit 1: the first check runs observed |
| AO7 | E | a fabricated mutant that declares `Stop at cli.<function>`, its case dying by that refusal | no red: `killed` | `killed` |
| AO8 | N | a fabricated mutant whose case dies by a `Stop` it does not declare | red: `killed` | `error (the kit stopped: Stop at ...)` |
| AO9 | N | a fabricated mutant that declares a death its case never meets | red: `killed` | `error (a declared death did not happen)` |
| AO10 | N | a fabricated mutant whose case sleeps past the tool's limit, lowered by its flag, then passes | no red: a flag the code before lacks (its red line is an `AssertionError`, since the tool runs as a process and its argparse exits 2 there) | `error (past its limit)` |
| AW1 | N | a mutant whose new text names a name the module never binds (`content-line-raw-path`'s first text) | red: `killed` | `error (its new text names an undefined name)`, with no run |
| AW2 | E | new texts that read a builtin, a module's own name, an import, a parameter, a local assigned later, a comprehension's own variable, and `__file__` inside a function (each its own function) | no red: no sweep | no error |
| AW3 | E | a mutant of a file that is not `.py` | no red: no sweep | not swept |
| KR5 | N | `--reasons` on a mutant whose case exits 1 at a line of its own file that is no assertion (an error raised in the test) | no red: `not at its own assertion (exit 1)` | the same |
| CF7 | N | changed: an unknown key in `config.toml`; a detector given to `main` leaves a mark when it searches: no mark, exit 4, the configuration's line | no red: passes | passes |

### B. The cases' build (one function, the reader's and the runner's)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AB1 | N | a case whose own `.gitignore` names one of its files: committed by `reader.commit`, staged by `run_places` | red: left out of the tree and of the index | in both, its bytes the case's |
| AB2 | N | a fake home whose `.config/git/ignore` names a case's file | red: left out | in |
| AB3 | N | a fake home whose `.config/git/attributes` sets `text eol=lf` on `*.txt`, a CRLF `.txt` | red: stored with LF | stored with CRLF |
| AB4 | N | the case's own `.gitattributes` with `* text eol=lf`, a CRLF file | red: stored with LF | stored with CRLF |
| AB5 | E | a path written in NFD, on this machine's disk | red: Git records the name in NFC (decided by the red) | recorded as given, or refused by the read-back as `paths`; never measured on another path |
| AB5b | E | a tag's name written in NFD | red: Git recomposes it in NFC from its arguments (decided by the red) | recorded as given, or refused as `tag name` |
| AB6 | E | two paths whose folders differ in case alone (`A/x`, `a/y`), on a case-insensitive disk | red: the disk folds `a/` into `A/` (decided by the red) | recorded as given |
| AB7 | N | an author's name ending in `"`, a committer's e-mail ending in `'`, a tagger's name ending in `;` (each a case; the class kept in a value) | red: no error | `NotFaithful`, with `author`, `committer`, `tagger` |
| AB8 | E | a name ending in `Jr.` | no red: committed | committed; the read-back passes |
| AB8b | E | a name ending in a no-break space | no red: the reader's pattern refuses it, and its `person()` falls by an `AttributeError` (decision 88's re-run of the red) | committed; the read-back passes |
| AB9 | N | a tag's name Git refuses (two dots; the class kept) | no red: a raw `CalledProcessError`, the helper's names missing (decision 88's re-run of the red) | `BuildError`, with `tag` |
| AB10 | E | a message with trailing spaces, blank lines and no final line feed | no red: verbatim | verbatim, by `commit-tree`; the read-back passes |
| AB11 | N | the read-back's comparison given a record that differs from the case by one byte of a file, by a path more, by a byte of the message, by a byte of the tag's message and by the tag's name (each its own id) | no red: a function the code before lacks | `NotFaithful` with `bytes of file 0`, `paths`, `message`, `tag message`, `tag name` |
| CT1 | H | the planted set's cases through the runner | unchanged: as expected | the same outcomes |
| K9 | A | the caller's `GIT_*` and a global configuration with a hook (the test as written) | unchanged: the commit untouched | the same, by the build |

### C. P9's run (decision 84)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AP1 | H | four fabricated cases, a pass, a block, a review by size and one with a tag, through `run_places`, each command recorded | red: builds and kit calls interleaved, the tag built after the commit mode | the same outcomes; every build, `reader.commit` and revision resolved before the first kit call |
| AP2 | N | a generator of four cases, one breaking the interface by one field (the class kept) | red: `Invalid` stops the read | that case `not_measured`, `interface: <field>`; the other three read |
| AP3 | N | a case whose author's name ends in `;` | red: measured as written | `not_measured`, `recorded otherwise: author` |
| AP4 | N | a case whose tag's name Git refuses (the class kept) | no red: a raw `CalledProcessError` (decision 88's re-run of the red) | `not_measured`, `build: tag` |
| AP4b | N | a message holding a lone surrogate, a path holding one, an author holding a NUL, a case whose id is a list, two cases with one id (each its own id; the class kept) | no red: a raw `UnicodeEncodeError`, `ValueError` and `TypeError`; the repeated id's red, an assertion's, in a function of its own (decision 88's re-run of the red); its functions split by rule 15 | `not_measured`: `build: message`, `build: path`, `build: author`, `interface: id`, `interface: id` |
| AP5 | N | a stand-in kit (the runner's `python`) that exits 4 on the message mode alone, the other calls clean | no red: a raw `RunnerError` (decision 88's re-run of the red) | `stopped`; `same()` false against a pass |
| AP5b | N | a stand-in kit that exits 2 on the push mode alone, the case with a tag | no red: a raw `RunnerError` (decision 88's re-run of the red) | `stopped` |
| AP6 | N | a stand-in kit that prints a crooked line | no red: a raw `RunnerError` (decision 88's re-run of the red) | `unread` |
| AP7 | N | a stand-in kit that exits 0 and prints nothing; one that says `kit: clean` and exits 1; one that says one finding and prints two (each its own id) | red: read as pass, as pass, as two findings | `incoherent` each |
| AP7b | E | the kit itself, in the push mode, on a tag whose message holds a NUL (`message: review: binary`, `kit: review: 1 place`; Git keeps the NUL in a tag's message, checked) | no red: a raw `RunnerError` (decision 88's re-run of the red) | `review` with no file, coherent |
| AP8 | N | a stand-in kit giving a path's review by the search's time, and one by a failed search (each its own id; the trap file of P2 stalls only the tests' own detector, never the kit's rules, so no case of the kit itself reaches it) | red: `review` both | `time` both, not run again |
| AP8b | N | a stand-in kit giving the reviews with no file: `[a path whose search passed 2 s]`, `ref [a name not searched]`, the message's by time (each its own id) | no red: a raw `RunnerError` (decision 88's re-run of the red) | `time` each |
| AP9 | N | a stand-in kit that sleeps past the harness's limit, lowered for the test, then prints a valid clean output, and leaves a sleeping child of its own, off the pipe the runner reads (so that the code before does not wait for it) | red: `pass`, the child alive | `harness time`; no process of its group left; the next case runs |
| AP9b | E | the harness's limit as the runner holds it | no red: a name the code before lacks | 120 s, the case's calls together |
| AP10 | E | a stand-in kit giving a message's review line, with a finding in the same case, and without (each its own id) | no red: a raw `RunnerError` (decision 88's re-run of the red) | the finding wins: `block`; alone: `review` with no file |
| AP11 | E | a stand-in kit giving a tag's review line | no red: a raw `RunnerError` (decision 88's re-run of the red) | read as a review of the case |
| AP12 | N | a shown path that matches two of a case's files, and one that matches none (each its own id) | no red: a raw `RunnerError` (decision 88's re-run of the red) | `unread path` |
| AP13 | N | the generator fails | no red: `ReaderError` | `ReaderError`: a stop |
| AP13b | N | the generator's wrapper exits 0 with nothing written (the class kept) | no red: a raw `IndexError` (decision 88's re-run of the red) | `ReaderError`: a stop |
| AP14 | E | `same()` of an expected pass against each new outcome | no red: false | false each |
| AP15 | E | `tools/counts.py --kit`'s report on outcomes made by hand with each class (the class kept) | red: each class counted as not as expected | by type, the measured over the total and each class's count, never a percentage alone |
| AP16 | E | a stand-in kit whose case meets `time` and a finding | red: `block` | `time`: the order |
| AP16b | E | stand-in kits whose case meets `stopped` and a finding, and `incoherent` and `unread` (each its own id; split from AP16 by rule 15) | no red: a raw `RunnerError` (decision 88's re-run of the red) | `stopped`; `incoherent`: the order |
| AP17 | N | a generator whose `build()` raises on one case of four, the class kept (decision 84, its note of 07:57) | red: `ReaderError` stops the read | that case `not_measured`, `generator: <class>`; the other three read |

### D. An identity's shape in the reader (decision 85, (2))

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AI9 | E | the reader: an identity with `<x>` inside its name, before the last ` <` (the class kept) | no red: `Invalid`, the helper's names missing (decision 88's re-run of the red) | passes `validate` by its shape; the read-back refuses it (AP3's class) |
| AI9b | N | the reader: a text with no ` <` | no red: `Invalid` | `Invalid` |

### E, F. The reader's raw errors, and the clean set's tag

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AE1 | N | a case whose rule is a list (the class kept) | no red: a raw `TypeError`, the helper's names missing (decision 88's re-run of the red) | `Invalid: <id>: rule` (in `load`, `not_measured`) |
| AE2 | N | a finding whose place is a list (the class kept) | no red: a raw `TypeError`, the helper's names missing (decision 88's re-run of the red) | `Invalid: <id>: expected.<branch>.findings[<n>]` |
| AT1 | H | clean cases with a tag: a listed tagger, a clean name, a message of the clean generator's near misses, through `run_places`' push mode | no red: `pass` | `pass` each |

### K. Decision 88: the form forbidden, the one helper, the clock

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AX1 | H | the suite's tests/, read by the form check | no red: a module the code before lacks | `broad_except: <n> files read; generic excepts: 0`, exit 0 |
| AX2 | N | `except Exception` inside a function | no red: a module the code before lacks | named, with its line and its function |
| AX3 | N | a bare `except` | no red: a module the code before lacks | named |
| AX4 | N | a tuple that holds `BaseException` | no red: a module the code before lacks | named |
| AX5 | E | `except ValueError` and `except reader.NotFaithful` | no red: a module the code before lacks | none named |
| AH1 | H | the helper given an exception it names | no red: a module the code before lacks | its class and message as one string |
| AH2 | N | an exception the helper does not name | no red: a module the code before lacks | it rises |
| AH3 | E | the types given as a function, read only when an exception comes | no red: a module the code before lacks | the call's value; the types never read |
| AO11 | N | a stand-in mutant of the reader that raises an exception its test's helper does not name | no red: `error` already, by the failure line | `error (the case fell by TypeError at evaluation/reader.py)` |
| AO12 | E | a stand-in mutant that declares the fall it causes | red: `error` | `killed` |
| AC1 | N | a stand-in mutant at a clock's test whose unmutated case, run again in the same copy, fails too | red: `killed` | `error (the clock)` |
| AC2 | E | the same, the unmutated case passing again | no red: `killed` | `killed` |

### L. AF's close: every failure read, the doors watched by form, each case asked whether it was measured (decision 89)

*Written on 2026-11-28, at 15:39, by `date`, before any red of the block, from decision 89; its one red and its one whole list cover every row below.*

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AL1 | N | a stand-in mutant whose case falls inside a frozen module (`os.environ` of a name no environment holds) | red: `killed` | `error (a failure pytest reported, not read)` |
| AL2 | N | a stand-in mutant that makes its case's fixture raise (pytest's "1 error", with no crash line) | red: `killed` | the same error |
| AL3 | E | a stand-in mutant whose case fails at its own assertion, its message's second line shaped as a crash line | red: `error (the case fell by Fake at second.py)` | `killed` |
| AL4 | H | a stand-in mutant whose case is one function of two parametrized ids, both failing at their own assertion | no red: `killed` | `killed` |
| AL6 | N | a stand-in mutant of the conftest that sets the session's exit status to 1, every test passing (nothing reported) | red: `killed` | `error (exit 1 with no failure reported)` |
| AL5 | N | `--reasons` on AL1's mutant | red: `not at its own assertion (exit 1)` | `not at its own assertion (a failure pytest reported, not read)` |
| DR1 | N | a stand-in mutant of a stand-in harness module whose generic `except` turns the `IndexError` it causes into a value, its case failing at its own assertion | red: `killed` | an error naming the door's note, `door: IndexError at harness.measured` |
| DR2 | E | the same mutant, declaring that note | red: `error (a declared death did not happen)`, no observer to note it | `killed` |
| DR3 | E | a stand-in mutant whose case's unmutated run passes the same door, killed at its own assertion | no red: `killed` (a new test; `tools/no_red.py` asked for its mutant at the acceptance) | `killed` |
| DR4 | N | a stand-in mutant of a harness file run as a process, from another folder, whose generic `except` turns its `IndexError` into a value | red: `killed` | an error naming the door's note |
| DR5 | N | the form check on a root whose list targets `tools/`, a generic `except` there | red: not read, `tests/` alone | named |
| DR6 | N | a generic `except` in `src/privacy_kit/` outside the kit's two doors | red: not read | named |
| DR7 | E | the kit's two doors, and a generic `except` of `evaluation/` | no red: not read, none named | none named |
| DR8 | H | the repository itself, every folder its list targets | red: `tests/`'s files alone read | the list's folders' files read; generic excepts: 0 |
| DR9 | E | the generator's child in a file of its own: `load()` | unchanged: the reader's load tests | the same |
| DR10 | N | the observers the instrument appends to a copy, read by the form check (added at the green, 16:04: the first check of the list found the run's observer, appended to a copy's `cli.py`, holding a generic `except` that re-raises, which the form check now reads in `src/`) | red: one named, `observed` | none named: a context that lets the exception go on |
| CM1 | N | `kit_report` with the clean set's outcome `incoherent` | red: `hits: 0`, exit 0 | the clean set named not measured, `incoherent`, exit 1 |
| CM2 | N | the clean set's outcome `not_measured`, with its why | red: `hits: 0`, exit 0 | named with its why, exit 1 |
| CM3 | N | another case's outcome `stopped` | red: no line, exit 0 | named, exit 1 |
| CM4 | E | the clean set's outcome a pass with no finding | unchanged: `hits: 0`, exit 0 | the same |
| CM5 | E | a planted case `not_measured` and one `time` | unchanged: AF's lines | the same, by the one function |

### M. AF's close: the environment of every run, by an allow-list (decision 91)

*Written on 2026-11-28, at 18:47, by `date`, before any red, from decision 91, after the CI on `1233c9e` failed on AL3. Amended at 19:58: EC1 was CS1 before the red, P7's ids being CS; `mutants-home-kept` rewritten to the account's home (no `HOME` at all failed its case by a `KeyError`), judged by the whole list; `-rN` and `--color=no` out, measured as telling nothing apart.*

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| EN1 | N | AL3's mutant, run by the instrument with `CI=true` in its own environment | red: `error (a failure pytest reported, not read)` | `killed` |
| EN1b | N | the same with `BUILD_NUMBER=1` | red: the same error | `killed` |
| EN2 | N | an ordinary mutant run with `PY_COLORS=1` | red: an error | `killed` |
| EN2b | N | the same with `FORCE_COLOR=1` | red: an error | `killed` |
| EN3 | E | a stand-in suite that needs a variable the list leaves out, set in the instrument's environment | red: the mutant judged, `killed` | `the suite fails unmutated: no mutant can be judged`, exit 1, at the first check |
| EN4 | H | `environment()` given a machine's environment with the path, the temporary folder, the locale and the four switches | red: every variable kept | the path, the temporary folder, the locale, its cache and its home alone |
| EC1 | N | `tools/ci_steps.py`'s environment for the CI's script | no red: a function the code before lacks | `CI` and `GITHUB_ACTIONS`, both `true` |

The tables' rows, their axes and their `no red:` rows, by a script of this file ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 17, after the red run's amendment, 19, and after the green's and decision 88's, 22); a row may be a family of cases, which the red run counts one by one.

## The mutants

Each switches off or swaps one rule and names the case that kills it, each killed at an assertion of its own case, its declared death, if any, said; every `no red:` row is named by one.

| Mutant | What it does | Killed by |
|---|---|---|
| `content-line-raw-path` | rewritten: the content line shows the raw path, by a name the function holds | C9 (P0) |
| `word-every-label` | rewritten: every word counts for every label, by names the function holds | WB9 (P5) |
| `config-after-search` | rewritten: the configuration's error held until after the search, its value kept | CF7 |
| `reasons-exit-only` | `--reasons` takes any exit 1 of the case | KR5 |
| `observer-off` | the copy gets no observer | AO1 |
| `verdict-failure-line-off` | the case's failure line not read | AO1b |
| `verdict-own-file-only` | a failure line in the kit's own file read as the case's | AO1c |
| `observer-engine-off` | the engine's wrapper not appended | AO2 |
| `observer-no-baseline` | a note counts with no unmutated run | AO3 |
| `observer-always-error` | any note, the unmutated run's too, is an error | AO4 |
| `reasons-observer-off` | `--reasons` ignores the note | AO5 |
| `first-check-unobserved` | the first check of the suite in a copy with no observer | AO6 |
| `declared-ignored` | the field `declared` not read | AO7 |
| `stop-unobserved` | the run's wrapper lets `Stop` through unnoted | AO8 |
| `declared-may-not-happen` | a declared death that does not happen passes | AO9 |
| `mutant-no-limit` | the tool's runs have no limit | AO10 |
| `sweep-off` | no sweep | AW1 |
| `sweep-whole-module` | the sweep over the whole module, not the new text's difference | AW2 `[file-in-function]` |
| `sweep-no-builtins` | the builtins not taken out | AW2 `[builtin]` |
| `sweep-every-file` | a file that is not `.py` swept too | AW3 |
| `build-add-all` | the build by `git add --all` | AB1 |
| `build-filters` | `hash-object` without `--no-filters` | AB3 |
| `build-name-dot-stripped` | the build strips a final dot from a name | AB8 |
| `build-error-raw` | a failed Git command raised raw | AB9 |
| `build-commit-cleanup` | the commit made by `git commit` with the default cleanup | AB10 |
| `readback-bytes-off` | the bytes not compared | AB11 `[bytes]` |
| `readback-paths-off` | the paths not compared | AB11 `[paths]` |
| `readback-message-off` | the message not compared | AB11 `[message]` |
| `readback-tag-message-off` | the tag's message not compared | AB11 `[tag-message]` |
| `readback-tag-name-off` | the tag's name not compared | AB11 `[tag-name]` |
| `phases-interleaved` | each case built right before its kit run | AP1 |
| `load-stops-on-invalid` | an invalid case stops the read | AP2 |
| `recorded-otherwise-measured` | a case the read-back refuses measured as written | AP3 |
| `build-failure-stops` | a build's failure stops the run | AP4 |
| `build-message-misnamed` | the message's encoding error named another field | AP4b `[surrogate-message]` |
| `build-path-encoding` | a path turned into bytes by strict UTF-8 | AP4b `[surrogate-path]` |
| `load-id-type-unchecked` | an id that is no text read on | AP4b `[id-list]` |
| `load-repeat-stops` | a repeated id stops the read | AP4b `[id-repeated]` |
| `stopped-first-call-only` | only the commit mode's exit read for `stopped` | AP5 |
| `stopped-only-four` | only exit 4 is `stopped` | AP5b |
| `unread-as-pass` | a line read by no shape dropped | AP6 |
| `summary-unchecked` | the summary line not checked | AP7 `[nothing]` |
| `summary-grammar-file-only` | the summary read with `file` alone, not `place` | AP7b |
| `time-as-review` | a review by time or failure kept as a review | AP8 |
| `path-before-reason` | a review line's place matched before its reason | AP8b `[path]` |
| `harness-no-limit` | no limit on a case's calls | AP9 |
| `harness-limit-low` | the limit 60 s | AP9b |
| `harness-kills-kit-only` | past the limit, the kit's process alone killed | AP9 |
| `message-review-stops` | a message's review line stops the run | AP10 `[alone]` |
| `tag-review-stops` | a tag's review line stops the run | AP11 |
| `unread-path-as-pass` | a path matching none or two dropped | AP12 `[none]` |
| `reader-failure-ignored` | a failed generator read as no case | AP13 |
| `reader-wrote-nothing` | the empty output read as no case | AP13b |
| `pairs-new-as-pass` | `pairs()` reads a new outcome as a pass | AP14 `[stopped]` |
| `counts-percent-only` | the report prints the share alone | AP15 |
| `order-block-over-time` | `block` wins over `time` | AP16 |
| `reader-shape-judges` | the reader's shape refuses a `<` inside a name | AI9 |
| `reader-shape-any` | the reader's shape takes any text | AI9b |
| `reader-rule-unhashable` | `rule` checked by membership before its type | AE1 |
| `reader-place-unhashable` | `place` checked by membership before its type | AE2 |
| `tag-tagger-against-nothing` | the push mode's tagger compared with an empty list | AT1 |
| `generator-case-error-stops` | a generator's `build()` that raises on one case stops the whole read | AP17 |
| `reader-shape-trims-spaces` | the reader's shape refuses a name ending in a space of any kind | AB8b |
| `build-nul-author` | a NUL in an identity reaches Git's environment | AP4b `[nul-author]` |
| `order-block-over-stopped` | `block` wins over `stopped` | AP16b `[stopped-over-block]` |
| `order-unread-over-incoherent` | `unread` wins over `incoherent` | AP16b `[incoherent-over-unread]` |
| `caught-everything` | the helper catches any exception | AH2 |
| `caught-nothing` | the helper catches none | AH1 |
| `caught-eager` | the helper reads its types before the call | AH3 |
| `broad-exception-off` | `Exception` not named | AX2 |
| `broad-bare-off` | a bare `except` not named | AX3 |
| `broad-tuple-off` | a tuple's names not read | AX4 |
| `broad-every-except` | every `except` named | AX5 |
| `broad-no-files` | no file of tests/ read | AX1 |
| `clock-unconfirmed` | a death at a clock's test not confirmed | AC1 |
| `clock-always-error` | a death at a clock's test always an error | AC2 |
| `declared-falls-ignored` | a declared fall still an error | AO12 |
| `verdict-harness-lines-ignored` | a failure line in the harness's files not counted | AO11 |
| `unread-killed` | every failure reported read: the check off | AL1 |
| `fixture-error-unread` | pytest's errors not counted | AL2 |
| `crash-line-stripped` | a crash line read after its left is stripped | AL3 |
| `one-failure-assumed` | exactly one crash line taken as all read | AL4 |
| `reason-unread-ignored` | `reason` not naming the unread failure | AL5 |
| `nothing-reported-read` | an exit 1 with nothing reported taken as read | AL6 |
| `doors-unobserved` | the observer of `evaluation/`'s doors not applied | DR1 |
| `door-note-unnamed` | a door's note written without its prefix | DR2 |
| `door-notes-relative` | a door's notes written beside the current folder | DR4 |
| `form-folders-fixed` | the folders read fixed, `tools/` left out | DR5 |
| `form-src-every-door` | every generic `except` of `src/` allowed | DR6 |
| `form-observed-refused` | `evaluation/`'s generic excepts named | DR7 |
| `form-tests-only` | the form check reads `tests/` alone | DR8 |
| `clean-unmeasured-read` | the clean set not asked whether it was measured | CM1 |
| `unmeasured-why-dropped` | a case not measured named without its why | CM2 |
| `others-unmeasured-read` | the other cases not asked whether they were measured | CM3 |
| `observer-generic-except` | the run's observer written again with a generic `except` | DR10 |
| `door-note-per-copy` | a door's note naming its copy, so that the unmutated run's never matches | DR3 |
| `environment-whole` | the suite's environment the machine's whole again | EN4 |
| `environment-ci-kept` | `CI` kept in the suite's environment | EN1 |
| `environment-colors-kept` | `PY_COLORS` kept in the suite's environment | EN2 |
| `first-check-environment-whole` | the first check run with the machine's whole environment, the trials with the list | EN3 |
| `ci-steps-ci-unset` | `tools/ci_steps.py` not setting `CI` | EC1 |
| `reasons-declared-off` | `--reasons` not taking a declared fall (decision 88's fix; named here at the close, 17:53, by the close's check) | AO13 |
| `capture-read` | a case's captured output shown, its lines read as failure lines (decision 88's fix; named at the close) | AO14 |
| `failure-class-first-word` | an exception's class read by its module's first word (decision 88's fix; named at the close) | AO15 |
| `history-review-uncounted` | an old commit's file in review not counted (`tools/no_red.py`'s ask at AF's acceptance, WR21 changed by the clock's mark alone; named at the close) | `test_the_trap_in_an_old_commit_ends_in_review` |
| `reader-unlined-places-refused` | `validate` refusing the unlined places (`tools/no_red.py`'s ask at AF's acceptance; named at the close) | `test_validate_accepts_each_place` |

**The whole list's own findings** (decision 87, (2)): AF's acceptance runs the whole list of mutants on its final tree by the new instrument; AF's new and rewritten mutants are each killed by their case, and each other mutant it marks is named in the report as an item of AF2, with no count of "N of N" until AF2's close.

## The size, piece by piece

By script, in decision 32's unit, an estimate ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 16): 1,073 to 1,858 lines (the instrument 361 to 646, the build 236 to 401, P9's run 376 to 626, the reader's errors and the clean set's tag 56 to 106, an identity's shape in the reader 24 to 39, a generator's case that raises 20 to 40); 1.5 times the top, 2,787, the ceiling, within decision 82's note's 2,832 (decision 87). Past it, the step stops, and the orchestrator says why.

## The red run

*Amended on 2026-11-28, at 09:02, by `date`, at the green and by decision 88, before any mutant's whole run: decision 88's re-run of the red, with the one helper that turns into a value only the types a test names, on the code before AF in a throwaway copy of `5593e98` ([AF/red.txt](../AF/red.txt), its section 5), turned to no red every row whose red was an exception made a value (AB8b, AB9, AE1, AE2, AI9, AP4, AP4b, AP5, AP5b, AP6, AP7b, AP8b, AP10, AP11, AP12, AP13b and AP16b), each with its mutant; AP16 and AP4b's ids split by rule 15; decision 88's cases (K) and mutants added. At the green, for the mutants: AB1 to AB4 and AB10 keep reader.commit's refusal in a value, AW3's stand-in mutant names a name, K9 gains signing on with a program that marks, and tests/test_reader.py's helpers no longer raise; build-home-kept and build-case-attributes left (no plumbing mutant reaches the home's ignore nor a case's attributes but build-add-all; AB2 and AB4 keep their red); tag-built-in-phase-2 left (one excerpt cannot move a step between the phases; phases-interleaved kills AP1, its tag case included); readback-identity-off merged into recorded-otherwise-measured; two renamed (build-name-dot-stripped, build-message-misnamed); of the 668, 16 moved to the new code with the same mutation, 3 rewritten, and 2 left: reader-default-cleanup, replaced by build-commit-cleanup, and reader-autocrlf, equivalent under hash-object's --no-filters; L4's [raises] and L5, P1b's, left for AP17 and AP4b, decision 84's note having changed their promise; AP6's stand-in made coherent but for its crooked line.*

*Amended on 2026-11-28, at 08:16, by `date`, by the red run ([AF/red.txt](../AF/red.txt)), before any code: AB5, AB5b and AB6 decided red; AB8 split into AB8, no red, and AB8b, red, so that no parametrized function mixes the two; AP8 by a stand-in on both sides, since the trap file stalls only the tests' own detector; AP7b by a tag's message holding a NUL; AP15's red is an assertion's; AO10's red line is an assertion's, its row still no red; AP9's stand-in child off the runner's pipe, after a first run in which the code before waited for it and so could not tell the kill (that run kept in the session notes). By the owner's note, a red row that fails by anything but its assertion becomes no red, with its mutant: none did; AB11 and AP9b, no red rows, fail by `AttributeError`, the names the code before lacks.*


The new and changed tests run on the code before AF, with `COLUMNS=500`, so that pytest cuts no reason; each `red:` row fails at its assertion, recorded whole, by function, in `docs/method/AF/red.txt`; each `no red:` row passes there, or fails for want of a name, and is proved by its mutant at the acceptance. AB5, AB5b and AB6 are decided by the red: a row that does not fail becomes `no red:`, with a mutant, by an amendment.

## The acceptance

With the tree still during each run that copies it: the suite green; the None-check, 0; the whole list of mutants on the final tree by the new instrument, AF's new and rewritten mutants each killed by their case, every other mutant it marks named for AF2 (decision 87, (2)); the reasons of AF's new and changed mutants, each at an assertion of its own case; `tools/no_red.py` on AF's range by its rule of today (decision 78), the new rule running over AF's range in AF2's acceptance (decision 87, (1)); `tools/check_tests.py` over AF's range; `tools/counts.py --kit`, the planted set's outcomes unchanged and AT1 clean; `tools/ci_steps.py`, the CI's one script in a throwaway clone of `HEAD`; the step's size by `git diff --numstat` outside `docs/`; and, before P8, the script of decision 87, (3), on the planted and the clean sets, its output into the outbox.

## The close (the prompt's step 3)

In this order, each heavy run alone on the machine: one pass of the code-review tool at effort high, once, on AF's diff alone (its code and its tests against AF's start commit, the records apart), with no automatic fix, its findings in one triage, what lies within the model fixed red first and the rest to the list, no second round; the whole list of mutants on the final tree, `tools/no_red.py` and `tools/ci_steps.py`; the triage's records (its 3.2); PLAN.md's lines that P10 inherits (its 2.3); P9's pre-flight's rules (its 2.1); P8's line in PLAN.md, 3, citing decision 84's rule for gitleaks (its (5)); the triage's 3.3 and 2.4, in P10; the rest of its 3.1 (its items on the reader and the runner being AF2's), each in a cleanup before P9's freeze or with its reason; its 3.4, from AF on; the outbox brought whole and the phrase detector; the session's checker (Sonnet 5.5, high), with the owner's `/usage` before, decision 34's narrow brief and its estimate by the bytes' line; its findings to the owner in one block, before the push; the pin, since the kit's code changed (decision 48), with the timing of the pinned hooks; and the push through the kit's pre-push, with the owner's ok, the CI followed to its end.

## What the report checks, number by number

The cases by axis, the red's failures by reason, the suite's count, the None-check, AF's mutants (the new, the rewritten, the declared), each other mutant the new instrument marks, by name, for AF2, the tests with no red and their mutants, the size against its estimate and its ceiling, decision 87, (3)'s check, and each finding of the code-review pass and of the checker, with what was done.
