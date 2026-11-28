# AF: the audit's fixes

**The price of the worst case without this piece** ([AGENTS.md](../../../AGENTS.md), 1; decision 45): without AF, the README's count of mutants killed holds mutants that only crashed the kit, a proof false by construction; P9's single blind run builds each case by `git add --all`, which on this machine leaves out in silence a path the home's ignore file names and lets a case's own attributes rewrite its bytes, so a case would be measured on files it does not hold, once, with no second reading; a tag's review line or a raw error stops that run midway; a line of `.privacy-kit/identities` that Git records otherwise blocks its author with no word of why; and a key written `api-key` passes. AF's ceiling, 2,832 lines and 2 sessions (below), is spent before P8 measures with the runner and before P9 freezes the code.

*Written on 2026-11-28, from 06:37, by `date`, before any of its code ([AGENTS.md](../../../AGENTS.md), 3.1). The step is the row AF of [PLAN.md](../../PLAN.md), 3 (decision 82): the audit's triage's section 6 whole, with the owner's answers at AF's start, decisions 82 to 86. The start record is [AF/notes-outputs.txt](../AF/notes-outputs.txt), sections 1 to 4 and 7 (the session's checks, the credential, the previous session's points and tokens, the CI's last run), and the numbers this expectation cites are its sections 5 to 10.*

## What changes, and why

- **A. The mutants' instrument** (`tools/mutants.py`, `tools/mutants.json`; the triage's 1.1). A mutant counts as killed only when its case fails and the kit did not stop by an unexpected error on the way. Two ways tell it: before a mutant runs, its new text is swept for a name the module does not define (the two found, `content-line-raw-path` and `word-every-label`, are of that shape); and, while it runs, an observer appended to the throwaway copy's `src/privacy_kit/cli.py` and `src/privacy_kit/engine.py` notes every error that escapes a mode (the root handler's, decision 69, Git's included) and every search that fails in the engine's child. A note in the mutated run that the unmutated run of the same case does not make turns "killed" into "error". The two mutants are rewritten to their intent; `config-after-search` is rewritten so that it changes the order alone, and CF7 is given the mark that tells a search happened; KR5 is added.
- **B. The cases' build** (`evaluation/reader.py`, `evaluation/runner.py`; the triage's 1.2; decision 82, (b)): one function builds a case's repository for both: each file by `git hash-object -w --no-filters`, the index by `git update-index --add --cacheinfo`, so that no exclude and no attribute, the user's or the case's own, applies; then, for the reader, the commit by `git write-tree` and `git commit-tree`, and the tag as today; and, after every build, the read-back of what Git recorded (the index's or the tree's paths and bytes, the author and the committer as `git var` gives them, the commit's and the tag's objects), compared byte by byte with the case, refused otherwise with the reader's error, naming the field and never the value.
- **C. P9's run** (`evaluation/runner.py`, `evaluation/reader.py`; decision 84): `run_places` in two phases, chained: every case built and read back first; then the kit on each built case. A case decided without the kit is "not measured", with its class; what depends on the kit's output is an outcome of its own, which `same()` never equals to an expected one. The reader's `load` refuses a case by its field and reads on.
- **D. The identity** (`src/privacy_kit/identities.py`, `evaluation/reader.py`; decision 85): the kit reads a list's line by the last ` <` and the final `>`, and refuses, exit 4, a line whose name or e-mail Git would record otherwise, by one function that follows Git byte by byte; the reader splits an identity by the same shape, judging no character.
- **E. The reader's raw errors** (the triage's 2.1): a generator's wrapper that exits 0 with nothing written, and an unhashable rule or place, become the reader's own errors.
- **F. The clean set's zero for the push and the tag** (the triage's 2.1, P7-6): clean cases with a tag, through the runner's push mode, and PLAN.md, 3's sentence narrowed to what the clean set holds.
- **G. The product's missing proofs** (the triage's 2.2): the leak's mutants (PT16, PT1 to PT3, ID4, ID5, G13); the span of the password and of the URL; the message mode with the required list missing; the whole-repository mode's pairs read once (`src/privacy_kit/cli.py`, line 431), with a case that brings one pair twice.
- **H. The generic red** (`tools/no_red.py`; decision 86): a red line proves its test only when its reason is `AssertionError`, whole; then, once, P7's and P6's tests with only a generic red, each with a mutant at its own assertion or out with its reason.
- **I. The keys' separators** (`src/privacy_kit/rules.py`; decision 83).
- **J. The triage's 3.1 on the reader and the runner**: `validate`'s rules with no case; the commit's fixed date; `same()`'s C4, rewritten so that it can fail by its own rule; and the reasons why `--template=` and `GIT_CONFIG_NOSYSTEM` keep no mutant.

What does not change: the frozen files of `evaluation/` (`clean.py`, `digits.py`, `filler.py`, `masked.py`, `planted.py`; their sha256 file), the engine's search and its limits, the exit codes, the exceptions list's format, the installer's hook text, the CI's workflow, the reserve (unread), and the files' runner, `run`, which stays as it is and out of P9 (decision 84, (1)).

## The piece and its model

- **What it promises:** a mutant counted killed only when its case fails by what it checks; a case of the blind reserve measured only on what Git recorded, byte for byte the case, its build and its reading by one rule; P9's run whole, its not measured cases counted apart and its kit's answers never out of the score (decision 84); a list's line the kit can never match refused, with its line's number; the compound keys caught in every separator (decision 83).
- **What it protects against:** a proof false by construction (a crash counted as a kill; a red that proves only that a subcommand was missing); a silent error of the harness in the single blind run; an author blocked with no word of why; a key written with a hyphen or a dot, leaked.
- **What stays out:** P9's own script, its sentinel case and its harness's sha256 (P9, by decision 84's rule); P9's pre-flight's measures of the reserve's generator; the files' runner; Git's other levers on a case's build beyond the ones measured (the red decides each one this expectation names); a mutant's death through a configuration error the kit means (`Stop`), which is the rule's own answer.

### The design, where the plan leaves room

- **The observer.** `tools/mutants.py` appends, to the copy's `src/privacy_kit/cli.py`, a wrapper of `run` that writes the class of any error but `Stop` to `.mutant-observed`, at the copy's root, found from the file's own place, and re-raises it; and, to `src/privacy_kit/engine.py`, a wrapper of `Engine.search` that writes `failed` when a search fails. Appended after the mutant is applied, it never meets a mutant's excerpt; it lives only in the copy, and the copy's file is no file of the kit's (`own_files` reads the copy's list). A mutated run whose case exits 1 and leaves a note that the unmutated run of the same case, observed the same way, does not leave, is "error (the kit stopped by an unexpected error: <class>)"; `--reasons` says "not at its own assertion" for it. The unmutated run is made only when the mutated one leaves a note.
- **The sweep.** Before a `.py` mutant runs: its mutated module's symbol table; a name read in a function's scope as a global that the module does not bind and the builtins do not hold is "error (its new text names an undefined name)", with no run.
- **The build.** `reader.build(case, folder)`: a new repository (`git init -q --template= -b main`, the caller's `GIT_*` dropped, the global configuration nulled, the system's off, as today); each file's blob by `git hash-object -w --no-filters --stdin`, the index by `git update-index --add --cacheinfo 100644,<blob>,<path>`; the identities list's default line as today; then the read-back: `git ls-files -s -z` gives exactly the case's paths, each blob's bytes (`git cat-file blob`) the case's bytes, and `git var GIT_AUTHOR_IDENT` and `GIT_COMMITTER_IDENT`, with the case's identity in the environment, the case's pair. `reader.commit` builds, then `git write-tree`, `git commit-tree -F -` with the fixed date and `git update-ref`, then the tag by `git tag -a --cleanup=verbatim -F -` as today; and reads back the commit's object (its author's and committer's pairs, its message's bytes) and the tag's (its tagger's pair, its message's bytes). A difference is `reader.NotFaithful("<field>")`: the field (`paths`, `bytes of file <n>`, `author`, `committer`, `message`, `tagger`, `tag message`), never a value. A Git command that fails in a build is `reader.BuildError("<step>")`. `run_places` takes the build and runs the kit on its index, as today.
- **The outcomes of the places' run.** Phase 1 gives each case its build or `{"outcome": "not_measured", "why": <class>}`, the classes `interface: <field>`, `recorded otherwise: <field>` and `build: <step>`; phase 2 runs the kit on the built ones only. Each of the case's calls (the commit mode, the message mode and, for a tag, the push mode) is read: an exit outside 0, 1 and 3 in any is `{"outcome": "stopped"}` for the whole case; a line the runner does not read, `{"outcome": "unread"}`; a shown path that matches no file or two, `{"outcome": "unread path"}` (until the item before P9 finds a file by its position); a summary line that disagrees with the exit code or with the lines read (`kit: clean` with any finding, `kit: blocked: <n> findings` against another count, no summary at all), `{"outcome": "incoherent"}`; a review by the engine's time or failure, `{"outcome": "time"}`; the case's calls past 120 s together, `{"outcome": "harness time"}`. A message's or a tag's review joins the case's review with no file, a finding winning over it (2.4). `same()` is false for every outcome but `pass`, `review` and `block`.
- **The identity.** The kit's `identities.recorded(name_or_email)`: the text with Git's stripped characters taken off its two ends (each character up to the space, and `,`, `:`, `;`, `<`, `>`, `"`, `\` and `'`) and `<`, `>` and the line feed taken out of its middle; a line is an identity when it ends in `>`, holds ` <`, its name and e-mail are each non-empty and each equal to its `recorded` form; else `line <n> is not as Git records it: <the rule>`, exit 4. The reader's `identity` and `person` split by the last ` <` and the final `>` alone.
- **The keys.** `KEYS` keeps its words; the compound ones are written with a separator class, `[-_.]?`, between their words (`api`, `key`; `secret`, `key`; `aws`, `secret`, `access`, `key`; `client`, `secret`); the rest of the pattern stays.
- **The generic red.** `tools/no_red.py` reads a red line's reason after ` - `; only `AssertionError`, whole, makes a red; the red records from AF on are written with a line wide enough that pytest cuts no reason (`COLUMNS=500`).

## The cases

Each with its axis (H happy, E edge, N negative, A adversarial within the model) and its result before AF's code and after it. Every value is built at run time, by the planted generator's own functions or by letters at run time; no key's spelling and no value is written whole in a test's text.

### A. The mutants' instrument

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AO1 | N | a fabricated mutant of the kit whose new text raises at run time inside the commit mode (a call given one argument too many), its case a test that expects exit 1 | `killed` | `error (the kit stopped by an unexpected error: TypeError)` |
| AO2 | N | a fabricated mutant of a rule whose body raises inside the engine's child, its case a test that expects a finding | `killed` | `error (the kit stopped by an unexpected error: failed)` |
| AO3 | E | a fabricated mutant of the root handler's fixed line, its case TB2, whose unmutated run itself ends in the root handler (decision 69) | `killed` | `killed`: the note is the unmutated run's too |
| AO4 | H | an ordinary mutant of the list (`exit-review-wins`) | `killed` | `killed`, nothing noted |
| AO5 | N | `--reasons` on AO1's mutant | `at an assertion of its own case` | `not at its own assertion (the kit stopped by an unexpected error)`, exit 1 |
| AO6 | A | the unmutated named case in a copy with the observer: its outcome the same; the observer's file in no list of the kit's files | no observer | passes; `own_files` never lists it |
| AW1 | N | a mutant whose new text names a name the module never binds (`content-line-raw-path`'s first text) | `killed` | `error (its new text names an undefined name)`, with no run |
| AW2 | E | new texts that name a builtin, a module's own name, an import, a parameter, a local assigned later and a comprehension's own variable | no sweep | no error |
| AW3 | E | a mutant of a file that is not `.py` | no sweep | not swept |
| KR5 | N | `--reasons` on a mutant whose case exits 1 at a line of its own file that is no assertion (an error raised in the test) | `not at its own assertion (exit 1)` | the same: the change with no red, proved by `reasons-exit-only` |
| CF7 | N | changed: an unknown key in `config.toml`; a detector given to `main` leaves a mark when it searches: no mark, exit 4, the configuration's line | passes, with no mark asserted | passes: the change with no red, proved by the rewritten `config-after-search` |

### B. The cases' build (one function, the reader's and the runner's)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AB1 | N | a case whose own `.gitignore` names one of its files: committed by `reader.commit`, staged by `run_places` | the file left out of the tree and of the index | in both, its bytes the case's |
| AB2 | N | a fake home whose `.config/git/ignore` names a case's file | left out | in |
| AB3 | N | a fake home whose `.config/git/attributes` sets `text eol=lf` on `*.txt`, a CRLF `.txt` | stored with LF | stored with CRLF |
| AB4 | N | the case's own `.gitattributes` with `* text eol=lf`, a CRLF file | stored with LF | stored with CRLF |
| AB5 | E | a path written in NFD, on this machine's disk | as Git's `add` finds it (to be validated by the red) | recorded as given, or refused by the read-back as `paths`; never measured on another path |
| AB6 | E | two paths whose folders differ in case alone (`A/x`, `a/y`), on a case-insensitive disk | as the disk folds them (to be validated by the red) | recorded as given |
| AB7 | N | an author's name ending in `"`, a committer's e-mail ending in `'`, a tagger's name ending in `;` (each a case) | committed as Git records it, measured as the case | `NotFaithful("author")`, `("committer")`, `("tagger")` |
| AB8 | E | a name ending in `Jr.`, and one ending in a no-break space | committed | committed; the read-back passes (no false refusal) |
| AB9 | N | a tag's name Git refuses (two dots) | a raw `CalledProcessError` | `BuildError("tag")` |
| AB10 | E | a message with trailing spaces, blank lines and no final line feed | verbatim, by `--cleanup=verbatim` | verbatim, by `commit-tree`; the read-back passes |
| AB11 | N | the read-back's comparison given a recorded tree whose bytes differ from the case's by one, and one with a path more | no read-back | `NotFaithful("bytes of file 0")`, `NotFaithful("paths")` |
| AB12 | H | the planted set's cases through the runner (CT1) | as expected | the same outcomes, unchanged |
| AB13 | A | the caller's `GIT_*` and a global configuration with a hook and signing (K9) | the commit untouched by them | the same, by the build |

### C. P9's run (decision 84)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AP1 | H | three fabricated cases, a pass, a block and a review by size, through `run_places` | outcomes as expected | the same; every build done before the first kit call (the order of calls, recorded) |
| AP2 | N | a generator of four cases, one breaking the interface by one field | `Invalid` stops the read | that case `not_measured`, `interface: <field>`; the other three read |
| AP3 | N | a case whose author's name ends in `;` | measured as written | `not_measured`, `recorded otherwise: author` |
| AP4 | N | a case whose tag's name Git refuses | the run stops | `not_measured`, `build: tag` |
| AP5 | N | a case whose identities list the kit refuses (exit 4), its message clean | the run stops (`RunnerError`) | `stopped`, for the whole case; `same()` false against a pass |
| AP6 | N | a stand-in kit (the runner's `python`) that prints a crooked line | the run stops | `unread` |
| AP7 | N | a stand-in kit that exits 0 and prints nothing; one that says `kit: clean` and exits 1; one that says one finding and prints two | read as pass, or the run stops | `incoherent` each |
| AP8 | N | a case holding the trap file (P2) | `review` | `time`, not run again |
| AP9 | N | a stand-in kit that sleeps past the harness's limit, lowered for the test | the run hangs | `harness time`; the next case runs |
| AP10 | E | a stand-in kit giving a message's review line, with a finding in the same case, and without | the run stops | the finding wins: `block`; alone: `review` with no file |
| AP11 | E | a stand-in kit giving a tag's review line | the run stops | read as a review of the case (as AP10) |
| AP12 | N | a shown path that matches two of a case's files | the run stops | `unread path` |
| AP13 | N | the generator fails, or its wrapper exits 0 with nothing written | `ReaderError`; a raw `IndexError` | `ReaderError` each: a stop, nothing of the cases returned |
| AP14 | E | `same()` against each new outcome, an expected pass included | no such outcome | false each |
| AP15 | E | `tools/counts.py --kit`'s report on outcomes made by hand with each class | no class | by type, the measured over the total and each class's count, never a percentage alone |

### D. The identity (decision 85)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AI1 | N | a list's line whose name ends in each character Git strips (the space, the tab, `<`, `>`, `"`, `'`, `,`, `:`, `;`, `\`) | accepted, never matching | exit 4, `line <n> is not as Git records it` |
| AI2 | N | a list's line whose e-mail ends in `"`, `'`, `,`, `:`, `;` or `\` | accepted | exit 4 |
| AI3 | N | two spaces before the `<` | accepted | exit 4 |
| AI4 | E | the table from Git: each ASCII character from 1 to 127 but the line feed, at a name's start, end and middle and at an e-mail's: the kit's verdict against whether `git var GIT_AUTHOR_IDENT` records the text unchanged | disagrees on the stripped signs | agrees on every one |
| AI5 | E | a name ending in a no-break space | refused (`\S`) | accepted, as Git records it |
| AI6 | E | a name ending in `Jr.` | accepted | accepted |
| AI7 | H | this repository's kind of list: the owner's shape and Claude's four pairs | accepted | accepted |
| AI8 | N | a refused line holding a planted e-mail | no refusal | the line's number printed, the e-mail and the name never |
| AI9 | E | the reader: an identity with `<x>` inside its name, before the last ` <`; and a text with no ` <` | `Invalid` for the first | the first passes `validate` by its shape and is refused by the read-back (AP3's class); the second `Invalid` |

### E, F. The reader's raw errors, and the clean set's tag

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AE1 | N | a case whose rule is a list | `TypeError` | `Invalid: <id>: rule` (in `load`, `not_measured`) |
| AE2 | N | a finding whose place is a list | `TypeError` | `Invalid: <id>: expected.<branch>.findings[<n>]` |
| AT1 | H | clean cases with a tag: a listed tagger, a clean name, a message of the clean generator's near misses, through `run_places`' push mode | no case | `pass` each |
| AT2 | E | PLAN.md, 3's sentence on the clean set's zero, narrowed to the places that set holds | says the push and the tag | says the files, the message, the author and the committer; the tag's places by AT1 |

### G. The product's missing proofs

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| PT16, PT1, PT2, PT3, ID4, ID5, G13 | N | unchanged; each named by a mutant of its own (below) | no mutant | each killed at its own assertion |
| AS1 | N | an exception by the sha256 of a quoted password's value alone lifts it; one by the sha256 of the key, the sign and the value does not | no case | lifted; not lifted |
| AS2 | N | the same for a URL's password | no case | the same |
| AM1 | N | the commit-msg hook with `private_terms = "required"` and no list, in a fake home | no case | review, exit 3, the line naming the missing list |
| AR1 | N | a history where two branches each add the same file, with a planted value, at the same path | one finding | one finding, once: the case that tells the set of pairs (`cli.py`, line 431) |
| WR17, WR12, WR18, HR1 | N | unchanged; each named by a mutant of its own | the generic red | each killed at its own assertion |

### H. The generic red (decision 86)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AN1 | N | a red record whose test failed with `SystemExit: 2`, no mutant naming it | counted a red: passes | no red; the tool fails, naming the test |
| AN2 | N | a reason cut by pytest (`A...`) | a red | no red |
| AN3 | N | `ModuleNotFoundError`, `ImportError`, `AttributeError`, `FileNotFoundError` | a red | no red, each |
| AN4 | H | `AssertionError`, whole | a red | a red |
| AN5 | E | a parametrized test, one parameter by `AssertionError`, another by `SystemExit` | a red | a red: the function is proved by the one |
| AN6 | E | the one-time check over P7's range (`cb836de` to `76a82dd`, its two red records) and P6's (`75cc3a1` to `cb836de`, its four) | not run | every test it lists has a mutant that dies at its own assertion, or leaves with its reason; [AF/notes-outputs.txt](../AF/notes-outputs.txt), 8 and 9, give 23 and at most 20 |

### I. The keys' separators (decision 83)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AK1 | N | each new spelling (`api-key`, `x-api-key`, `X-API-Key`, `api.key`, `secret-key`, `secretKey`, `secret.key`, `aws-secret-access-key`, `awsSecretAccessKey`, `aws.secret.access.key`), a quoted literal in a `.py` | clean ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 5) | one finding each, on its line |
| AK2 | N | the same, an unquoted literal in a `.yaml` | clean | one finding each |
| AK3 | E | a command line's `--api-key=` and a literal in a `.sh`; and `--api-key`, a space and the literal | clean both | a finding; clean (PLAN.md, 6) |
| AK4 | E | `api-key-id`, `secret-keys` and `api_key_id` with a literal | clean | clean: never only at a name's start |
| AK5 | E | an environment read and a marker as the value of the new spellings | clean | clean |
| AK6 | E | the translation label: a translation YAML whose `api-key` holds a quoted sentence of 8 characters or more | clean | a finding: the known false alarm, pinned, its line to decision 81's list |
| AK7 | E | `Authorization: Bearer` and a token's shape outside the six vendors' | clean | clean (PLAN.md, 6) |
| AK8 | A | PF3's hostile lines run again with the new pattern, and a line of a thousand separators between `api` and `key` | within the engine's limit | within it |
| AK9 | H | the keys caught before (`api_key`, `apikey`, `apiKey`, `client-secret`) | a finding each | the same |

### J. The triage's 3.1 on the reader and the runner

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AV1 to AV9 | N | `validate` refuses: a message that is no string; files that are no list; a tag whose value is no string; a review with no path; a pass with an extra key; an unknown outcome; a finding with an extra key; empty types; an unknown place | refused, with no case of its own | refused, each by its field, each with its mutant |
| AV11 | N | the commit's author and committer dates read back | no case | the fixed date, both |
| C4 | N | rewritten: a pass against a review of no file, so that only the outcome differs | a block against a review of the same file, which differs by its pairs too | not the same; `reader-same-ignores-outcome` dies at it |

The tables' rows and their axes, by a script of this file ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 11); some rows are a family of cases (AV1 to AV9, AI4's table, AK1's spellings), which the red run counts one by one.

## The mutants

Each switches off or swaps one rule and names the case that kills it, each killed at an assertion of its own case, the observer's note none.

| Mutant | What it does | Killed by |
|---|---|---|
| `content-line-raw-path` | rewritten: the content line shows the raw path, by a name the function holds | C9 (P0) |
| `word-every-label` | rewritten: every word counts for every label, by names the function holds | WB9 (P5) |
| `config-after-search` | rewritten: the configuration's error held until after the search, its value kept | CF7 |
| `reasons-exit-only` | `--reasons` takes any exit 1 of the case | KR5 |
| `observer-off` | the copy gets no observer | AO1 |
| `observer-engine-off` | the engine's wrapper not appended | AO2 |
| `observer-no-baseline` | a note counts with no unmutated run | AO3 |
| `reasons-observer-off` | `--reasons` ignores the note | AO5 |
| `sweep-off` | no sweep | AW1 |
| `sweep-no-builtins` | the builtins not taken out | AW2 |
| `build-add-all` | the build by `git add --all` | AB1 |
| `build-filters` | `hash-object` without `--no-filters` | AB3 |
| `readback-identity-off` | the identities not read back | AB7 |
| `readback-bytes-off` | the bytes not compared | AB11 |
| `readback-paths-off` | the paths not compared | AB11 |
| `build-error-raw` | a failed Git command raised raw | AB9 |
| `phases-interleaved` | each case built right before its kit run | AP1 |
| `load-stops-on-invalid` | an invalid case stops the read | AP2 |
| `stopped-as-pass` | an exit 4 read as no line | AP5 |
| `summary-unchecked` | the summary line not checked | AP7 |
| `time-as-review` | a review by time kept as a review | AP8 |
| `harness-no-limit` | no limit on a case's calls | AP9 |
| `message-review-stops` | a message's review line stops the run | AP10 |
| `same-new-outcomes` | `same()` compares the new outcomes by their pairs | AP14 |
| `counts-percent-only` | the report prints the share alone | AP15 |
| `identity-ends-unchecked` | the list's line not compared with its `recorded` form | AI1 |
| `identity-email-unchecked` | the e-mail not compared | AI2 |
| `identity-spaces-allowed` | the spaces before the `<` taken | AI3 |
| `identity-crud-dot` | `.` counted among the stripped characters | AI6 |
| `identity-crud-nbsp` | a no-break space counted among them | AI5 |
| `reader-shape-judges` | the reader's shape refuses a `<` inside a name | AI9 |
| `reader-rule-unhashable` | `rule` checked by membership before its type | AE1 |
| `reader-wrote-nothing` | the empty output read as no case | AP13 |
| `tag-tagger-against-nothing` | the push mode's tagger compared with an empty list | AT1 |
| `redact-keeps-hit` | a path's hit printed before its bracket (`findings.py`, line 76) | PT16 |
| `terms-content-off` | the terms' rule gives no hit in a content | PT1 |
| `terms-path-off` | no hit in a path | PT2 |
| `terms-message-off` | the message mode's engine without the terms' rule | PT3 |
| `hook-drops-author-name` | the hook drops Git's author's name (`install.py`, line 26) | ID4 |
| `hook-drops-author-email` | the hook drops Git's author's e-mail | ID5 |
| `child-stdout-shown` | the engine's child keeps its standard output | G13 |
| `password-span-whole` | the password's hit spans the key, the sign and the value | AS1 |
| `url-span-whole` | the URL's hit spans the whole URL | AS2 |
| `message-required-off` | the message mode reads the list as not required | AM1 |
| `history-pairs-twice` | the set of pairs taken out (`cli.py`, line 431) | AR1 |
| `repository-identities-optional` | no identities list read as an empty one | WR17 |
| `repository-required-wins` | the whole-repository mode's flag loses to `required` | WR12 |
| `repository-files-by-pair` | the summary counts files by pair | WR18 |
| `history-summary-pairs` | the summary counts the pairs brought otherwise | HR1 |
| `no-red-any-reason` | any reason makes a red | AN1 |
| `no-red-cut-reason` | a cut reason makes a red | AN2 |
| `keys-hyphen-off` | the separator class without `-` | AK1 `[api-key]` |
| `keys-dot-off` | without `.` | AK1 `[api.key]` |
| `keys-joined-off` | the separator required | AK1 `[secretKey]` |
| `keys-aws-separators-off` | `aws_secret_access_key` with `_` alone | AK1 `[aws-secret-access-key]` |
| `validate-*` (nine) | each of AV1 to AV9's checks switched off | AV1 to AV9 |
| `reader-date-off` | the fixed date not given | AV11 |

And decision 86's: each test of P7's range and of P6's that the one-time check lists (AN6; 23 and at most 20) gets a mutant named after its test, switching off what that test checks, written into this table by an amendment before the red run, with its time; a test that cannot have one leaves, with its reason, in the report.

The mutants that the sweep and the observer find in the list (the 668 run again on the final tree): each rewritten to its intent, the count and the names in the report.

## The size, piece by piece

By script, in decision 32's unit, an estimate ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 10): 928 to 1,888 lines (the pieces A 174 to 364, B 160 to 286, C and E 85 to 176 and 86 to 160, D 64 to 118, G 127 to 321, I 47 to 96, J 99 to 181, H 86 to 186); 1.5 times the top, 2,832, the ceiling. Decision 82 said 842 to 1,702 and 2,553 before decision 86's part; the rise is that answer's, not a second one (a note under decision 82). Past 1.5 times the top, the step stops, and the orchestrator says why.

## The red run

The new and changed tests run on the code before AF, with `COLUMNS=500`, so that pytest cuts no reason; each fails for its reason, recorded whole, by function, in `docs/method/AF/red.txt`; the tests with no red (KR5, CF7, AK4, AK5, AK7, AK9, AI6, AI7, AB8, AB12, AB13 and the cases decision 86 names) are listed, each proved by its mutant at the acceptance.

## The acceptance

With the tree still during each run that copies it: the suite green; the None-check, 0; the whole list of mutants on the final tree by the new instrument, each killed by its case, a death by the kit's stop counted apart, and the 668's sweep's and observer's findings in the report; the reasons of the new and changed mutants, each at an assertion of its own case; `tools/no_red.py` on AF's range by decision 86's rule, and its one-time run over P7's and P6's; `tools/check_tests.py` over AF's range (the deleted and the changed tests, each with its replacement); `tools/counts.py --kit`, the planted set's outcomes unchanged and the clean set's zero with AT1; `tools/ci_steps.py`, the CI's one script in a throwaway clone of `HEAD`; and the step's size by `git diff --numstat` outside `docs/`.

## The close (the prompt's step 3)

In this order, each heavy run alone on the machine: one pass of the code-review tool at effort high, once, on AF's diff alone (its code and its tests against AF's start commit, the records apart), with no automatic fix, its findings in one triage, what lies within the model fixed red first and the rest to the list, no second round; the whole list of mutants on the final tree, `tools/no_red.py` and `tools/ci_steps.py`; the triage's records (its 3.2); PLAN.md's lines that P10 inherits (its 2.3); P9's pre-flight's rules (its 2.1); its 3.3 and 2.4, in P10; the rest of its 3.1, each in a cleanup before P9's freeze or with its reason; its 3.4, from AF on; the outbox brought whole and the phrase detector; the session's checker (Sonnet 5.5, high), with the owner's `/usage` before, decision 34's narrow brief and its estimate by the bytes' line; its findings to the owner in one block, before the push; the pin, since the kit's code changed (decision 48), with the timing of the pinned hooks; and the push through the kit's pre-push, with the owner's ok, the CI followed to its end.

## What the report checks, number by number

The cases by axis, the red's failures by reason, the suite's count, the None-check, the mutants (the new, the rewritten, the 668's findings, the whole list's count), the tests with no red and their mutants, decision 86's one-time check by step, the size against 928 to 1,888 and 2,832, and each finding of the code-review pass and of the checker, with what was done.
