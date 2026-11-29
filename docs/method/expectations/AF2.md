# AF2: the audit's fixes, after AF and before P8 (decision 90)

**The price of the worst case without this piece** ([AGENTS.md](../../../AGENTS.md), 1; decision 45): without AF2, a line of `.privacy-kit/identities` that Git records otherwise blocks its author with no word of why, and a name that starts with a space Git keeps is blocked the same way; a key written `api-key` passes; the leak's promises and four of the whole-repository mode's stand with no mutant of their own; a red that proves only a missing subcommand counts as a proof, over 53 tests of P7 and P6; and the score's comparator and the reserve's interface keep checks with no case. AF2's ceiling (below) is spent before P9 freezes the code.

*Drafted on 2026-11-28, at 07:57, by `date`, by decision 87, before any code: every row moved whole, by its id, from AF's revised expectation (its revision of 07:29, before the split, kept in the session notes; its first version is `f68084e`); read again at AF2's start, after AF and before P8 (decision 90), before its red run, with the whole list's findings AF's acceptance names.*

*Read again at AF2's start, on 2026-11-28 at 23:20, by `date`, before any code (decision 92): the items from AF's close given their cases and their mutants below, in decision 92's inner order; section K given decision 93's eight, and item 18 decision 94's case; decision 86's one-time check split into the ten tests section G holds and the 43 its next amendment names; the size made again by script, with its ceiling; and three of the split's leftovers that said AF where AF2 is meant (this paragraph's axis line, the red run's base and its record).*

## What changes, and why

- **D. The kit's reading of an identity** (`src/privacy_kit/identities.py`; decision 85): a list's line read by the last ` <` and the final `>`, and refused, exit 4, when its name or e-mail Git would record otherwise, by one function that follows Git byte by byte; the date of `git var`'s identity cut by its position, and a trailer's value trimmed of what Git trims alone, never by Python's `str.strip()`.
- **G. The product's missing proofs** (the triage's 2.2): the leak's mutants (PT16, PT1 to PT3, ID4, ID5, G13); the span of the password and of the URL; the message mode with the required list missing; the whole-repository mode's pairs read once (`src/privacy_kit/cli.py`, line 431), with a case that brings one pair twice; WR17, WR12, WR18 and HR1, each with its mutant.
- **H. The generic red** (`tools/no_red.py`; decision 86): a red line proves its test only when its reason is `AssertionError`, whole; a line with no reason, a cut one or another class does not; then, once, P7's and P6's ranges by the tool's own `touched()`: each test it lists with a mutant that dies at its own assertion, or out with its reason; and the mutants that already name such tests run through `--reasons` for the first time.
- **I. The keys' separators** (`src/privacy_kit/rules.py`; decision 83).
- **J. The triage's 3.1 on the reader and the runner**: `validate`'s rules with no case; the commit's fixed date; `same()`'s C4, rewritten so that it can fail by its own rule; and the reasons why `--template=` and `GIT_CONFIG_NOSYSTEM` keep no mutant: with the caller's `GIT_*` dropped and the global configuration nulled, no template but the system's default and no system configuration a test can write reach the reader, so a mutant of either is equivalent on this machine.
- **K. The whole list's own findings** (decision 87, (2)): each mutant that AF's acceptance named, rewritten to its intent, or declaring its death when the error is its purpose.

What does not change: the frozen files of `evaluation/` (`clean.py`, `digits.py`, `filler.py`, `masked.py`, `planted.py`; their sha256 file), the engine's search and its limits, the exit codes, the exceptions list's format, the installer's hook text, the CI's workflow, the reserve (unread), and the files' runner, `run`, which stays as it is and out of P9 (decision 84, (1)).

## The piece and its model

- **What it promises:** a list's line the kit can never match refused, with its line's number; the compound keys caught in every separator (decision 83); each promise of the leak and of the whole-repository mode proved by a mutant of its own; a test proved only by a red at its assertion, or by its mutant (decision 86); the reserve's interface checks and the score's comparator, each with a case that can fail.
- **What it protects against:** an author blocked with no word of why; a key written with a hyphen or a dot, leaked; a proof false by construction (a red that proves only that a subcommand was missing).
- **What stays out:** what AF holds (decision 87); P9's own script; the red counted by pytest's id (decision 86, its note of this time, (c)).

### The design, where the plan leaves room

- **The identity.** The kit's `identities.recorded(text)`: the text with Git's stripped characters taken off its two ends (each character up to the space, and `,`, `:`, `;`, `<`, `>`, `"`, `\` and `'`) and `<`, `>` and the line feed taken out of its middle; a line is an identity when it ends in `>`, holds ` <`, and its name and e-mail are each equal to its `recorded` form; else `line <n> is not as Git records it`, exit 4. `undated` cuts `git var`'s date and zone by their position after the last `>`; a trailer's value is trimmed of the space, the tab, the carriage return and the line feed alone. Whether an empty name or e-mail stays refused follows what `git var` records (to be validated by the red, AI4).
- **The keys.** `KEYS` keeps its words; the compound ones are written with a separator class, `[-_.]?`, between their words (`api`, `key`; `secret`, `key`; `aws`, `secret`, `access`, `key`; `client`, `secret`); the rest of the pattern stays.
- **The generic red.** `tools/no_red.py` reads a red line's reason after ` - `; only `AssertionError`, whole, makes a red; the red records from AF on are written with a line wide enough that pytest cuts no reason (`COLUMNS=500`). In AF's own tests, no parametrized function mixes ids with a red and ids without one, since the tool counts a red by function (decision 78).
- **The tests with no red.** A case's column "Before" opens with `red:` (it fails at its assertion on the code before), `no red:` (it passes on the code before, or it reads a name the code before lacks) or `unchanged:` (an existing test, not changed by AF); a script lists every `no red:` row, each named by a mutant of the table below. Where the code before raises on purpose, the test keeps the exception's class in a value and checks it in one assertion, as X11 does (`tests/test_exceptions.py`, lines 133 to 138), so its red is an assertion's; a name the code before lacks is read at the call, as `tests/test_ci.py`'s `tool()` reads its module, never imported at the file's top, so that one missing name never breaks the collection; and such a test stays `no red:`, with its mutant.

## The cases

Each with its axis (H happy, E edge, N negative, A adversarial within the model) and its result before AF2's code and after it. Every value is built at run time, by the planted generator's own functions or by letters at run time; no key's spelling and no value is written whole in a test's text.

### D. The kit's reading of an identity (decision 85)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AI1 | N | a list's line whose name ends in each character Git strips (the space, the tab, `<`, `>`, `"`, `'`, `,`, `:`, `;`, `\`) | red: accepted, never matching | exit 4, `line <n> is not as Git records it` |
| AI2 | N | a list's line whose e-mail ends in `"`, `'`, `,`, `:`, `;` or `\` | red: accepted | exit 4 |
| AI3 | N | two spaces before the `<` | red: accepted | exit 4 |
| AI4 | E | the table from Git: each ASCII character from 1 to 127 but the line feed and `#` at a name's start (the format's comment), at a name's start, end and middle and at an e-mail's, each verdict "in the set read" or `Malformed`, against whether `git var GIT_AUTHOR_IDENT` records the text unchanged; and the empty e-mail, by what `git var` records | red: disagrees on the stripped signs | agrees on every one |
| AI5 | E | a name ending in a no-break space | red: refused (`\S`) | accepted, as Git records it |
| AI5b | E | a name starting with a no-break space, with U+3000 and with U+0085, in the commit mode, in the push mode and in a trailer (each its own id) | red: refused, or blocked with no word of why | accepted, and the author, the committer and the trailer pass |
| AI6 | E | a name ending in `Jr.` | no red: accepted | accepted |
| AI7 | H | this repository's kind of list: the owner's shape and Claude's four pairs | no red: accepted | accepted |
| AI8 | N | a refused line holding a planted e-mail | red: no refusal | the line's number printed, the e-mail and the name never |

### G. The product's missing proofs

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| PT16 | N | a term is never printed | unchanged: no mutant | killed by its own mutant |
| PT1 | N | a term in a content blocks | unchanged: no mutant | the same |
| PT2 | N | a term in a path blocks | unchanged: no mutant | the same |
| PT3 | N | a term in the message blocks | unchanged: no mutant | the same |
| ID4 | N | an author flag off the list is refused, through the installed hook | unchanged: no mutant | the same |
| ID5 | N | an amend keeps its author, a reset takes the listed one | unchanged: no mutant | the same |
| AU1 | N | an author off the list by the e-mail alone (the listed name, another e-mail), through the installed hook (decision 95) | no red: refused | the same |
| AU2 | N | an author off the list by the name alone (the listed e-mail, another name), through the installed hook (decision 95) | no red: refused | the same |
| G13 | N | a detector that prints shows no value | unchanged: no mutant | the same |
| AS1 | N | an exception by the sha256 of a quoted password's value alone lifts it; one by the sha256 of the key, the sign and the value does not | no red: lifted; not lifted | the same |
| AS2 | N | the same for a URL's password | no red: the same | the same |
| AM1 | N | the commit-msg hook with `private_terms = "required"` and no list, in a fake home | no red: review, exit 3 | the same, the line naming the missing list |
| AR1 | N | a history where two branches each add the same file, with a planted value, at the same path | no red: one finding | one finding: the case that tells the set of pairs (`cli.py`, line 431) |
| WR17 | N | no identities list in the whole-repository mode | unchanged: the generic red | killed by its own mutant |
| WR12 | N | `--no-private-terms` wins over `required` | unchanged: the generic red | the same |
| WR18 | N | a blob kept across fifty commits counts once | unchanged: the generic red | the same |
| HR1 | N | each pair a history brought is read once | unchanged: the generic red | the same |

### H. The generic red (decision 86)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AN1 | N | a red record whose test failed with `SystemExit: 2`, no mutant naming it | red: counted a red, the tool passes | no red; the tool fails, naming the test |
| AN2 | N | a reason cut by pytest (`A...`) | red: a red | no red |
| AN2b | N | a failure line with no reason at all (no ` - `) | red: a red | no red |
| AN3 | N | `ModuleNotFoundError`, `ImportError`, `AttributeError`, `FileNotFoundError` (each its own id) | red: a red | no red |
| AN4 | H | `AssertionError`, whole | no red: a red | a red |
| AN5 | E | a parametrized test, one parameter by `AssertionError`, another by `SystemExit` | no red: a red | a red: the function is proved by the one (decision 78) |

### I. The keys' separators (decision 83)

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AK1 | N | each new spelling (`api-key`, `x-api-key`, `X-API-Key`, `api.key`, `secret-key`, `secretKey`, `secret.key`, `aws-secret-access-key`, `awsSecretAccessKey`, `aws.secret.access.key`), a quoted literal in a `.py` | red: clean ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 5) | one finding each, on its line |
| AK2 | N | the same, an unquoted literal in a `.yaml` | red: clean | one finding each |
| AK3 | E | a command line's `--api-key=` and a literal in a `.sh` | red: clean | a finding |
| AK3b | E | `--api-key`, a space and a literal, in a `.sh` | no red: clean | clean (PLAN.md, 6) |
| AK4 | E | `api-key-id`, `secret-keys` and `api_key_id` with a literal | no red: clean | clean: never only at a name's start |
| AK5 | E | an environment read and a marker as the value of the new spellings | no red: clean | clean |
| AK6 | E | the translation label: a translation YAML whose `api-key` holds a quoted sentence of 8 characters or more | red: clean | a finding: the known false alarm, pinned, its line to decision 81's list |
| AK7 | E | `Authorization: Bearer` and a token's shape outside the six vendors' | no red: clean | clean (PLAN.md, 6) |
| AK8 | A | PF3's hostile lines run again with the new pattern, and a line of a thousand separators between `api` and `key` | no red: within the engine's limit | within it |
| AK9 | H | the keys caught before (`api_key`, `apikey`, `apiKey`, `client-secret`) | no red: a finding each | the same |

### J. The triage's 3.1 on the reader and the runner

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AV1 to AV9 | N | `validate` refuses: a message that is no string; files that are no list; a tag whose value is no string; a review with no path; a pass with an extra key; an unknown outcome; a finding with an extra key; empty types; an unknown place | no red: refused, with no case of its own | refused, each by its field |
| AV11 | N | the commit's author and committer dates read back | no red: the fixed date | the fixed date, both |
| C4 | N | rewritten: a pass against a review of no file, so that only the outcome differs | no red: not the same | not the same |

The tables' rows, their axes and their `no red:` rows, by a script of this file ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 18); a row may be a family of cases (AV1 to AV9, AI4's table, AK1's spellings), which the red run counts one by one.

### From AF's close (decision 89)

*Added on 2026-11-28, at 15:39, by `date`: the code-review pass's points 5 to 8, their cases written at AF2's start, each with its red and its mutant ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 38).* (5) An interface refusal's why cut at the first ": " (`reader.load`, `runner.prepared`), so that an id holding ": " names the wrong field. (6) `clock()` sees neither a test in a class (`path::Class::test`) nor a mark written as a call: the mark read by pytest's own collection, one source. (7) The unmutated suite past `--suite-limit` read as failing. (8) `os.killpg` after the child's end, in `runner.kit` and `tools/mutants.limited`: on macOS, a group whose leader alone is left, ended but not reaped, gives `PermissionError`; 0 of 200 trials at the limit's edge raised (measured, [AF/notes-outputs.txt](../AF/notes-outputs.txt), 44).

*Added on 2026-11-28, at 17:33, by `date`: the owner's pre-flight of the whole list, nine items, each with its root, their cases written at AF2's start.* (9) The tree still by construction: the instrument takes a still copy at its start and makes it the root of every copy, unmutated run and confirmation (`own_files` already takes `.kit-files`, decision 77), and writes each verdict as it comes. (10) Moved to AF's close by decision 91: the child's environment by an allow-list, from one function; `--color=no` measured as telling nothing apart once the list holds. (11) The clock's confirmation inside the one function: `verdict` confirms on every exit 1 it accepts, `reason` only at its own assertion, and a declared fall leaves as `at its declared fall` with no clock; latent, since no clock's test declares anything and the list runs `verdict`, but against decision 89's letter; the root: the confirmation enters the function, and `verdict` and `reason` only translate what it returns. (12) No case runs alone with no mutant, and the unmutated run's exit is discarded (before decision 89); the root: a death counts only if the same case, alone and with no mutant, passes; the cheap guard, an unmutated run whose exit is not 0 is an error. (13) `counts.unmeasured()` decides by an open list of the bad classes, copied from the runner, tied to `ORDER` by no test; the root: measured is an outcome in block, review and pass, read from the runner, and the rest leaves named. (14) The door the form check allows is a whole function (`main`, `serve`), and `evaluation/` passes by its prefix, while `observe()` walks `evaluation/*.py` alone; the root: one function returns the watched handlers, and the form check and the observer read the same return. (15) `tests/` is read only because 7 mutants target it, so that without them decision 88's rule falls silent; the root: `tests/`, `src/`, `tools/` and `evaluation/` enter by rule, and the list only adds. (16) The runner's `run()` takes an exit 1 with no summary line and gives every case `pass` (in `run_places` it is `incoherent`); the root: an exit 1 with no coherent summary is never `pass`, in both; by decision 87, (4), should it move P8's table, the table is made again. (17) The generator child's door note imports `traceback` and `pathlib` after the folder's `sys.path.insert`; the root: the note walks `__traceback__` with builtins alone. (18) From the whole list of AF's close ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 53): `warnings-summary-read` survives, since decision 89 reads a crash line at a line's start alone and the warnings summary's lines are indented, so that `-p no:warnings` is now a second guard of the same fact; with item 10, either the guard goes and the mutant leaves with its reason, or a case tells them apart; AO14 keeps its red ([AF/red.txt](../AF/red.txt), 9) and a second mutant that the whole list killed, `capture-read`.

*Note of 2026-11-28, at 18:51, by `date` (decision 92): the ceiling rises once, at AF2's start, with every item sized by script; past 1.5 times the new top, the scope changes, by the inner order: the product (G, D, I), the runner's proofs (J), the three items of measure (5, 13, 16), the rule of the red (H), the count of "N of N" (K and item 18), and the instrument's items last.*

### 5, 13 and 16. The three items of measure (decision 92's second place)

*Written at AF2's start, 23:20, by `date`.* Item 5: `Invalid` carries its field, and the reader's `load` and the runner's `prepared` give `interface: <field>` from it, never from the message cut at its first `: `. Item 13: measured is an outcome in the runner's own three, `block`, `review` and `pass`, read from `evaluation/runner.py` (one source, beside `ORDER`), and any other outcome, or none, leaves named. Item 16: the files' `run` reads the kit's summary line by the runner's `coherent()`, the function `run_places` already uses, and an exit with no coherent summary is refused, never `pass`.

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| AY1 | N | the reader's `load`: a case whose id holds `: ` and whose message is no string | red: `interface: ` and the id's tail | `interface: message`, by the error's field |
| AY2 | N | the runner's `prepared`: a case whose id holds `: ` and whose first path the build refuses | red: the id's tail | `interface: files[0].path` |
| CU1 | N | `counts.unmeasured` on an outcome the runner never gives | red: `None`, counted as measured | named by its outcome |
| CU2 | N | `counts.unmeasured` on a result with no outcome | red: `None` | named, `no outcome` |
| CU3 | E | each class of the runner's `ORDER` but its three measured | no red: named | named, read from the runner |
| CU4 | H | `block`, `review` and `pass` | no red: `None` | `None`, the runner's three |
| RX1 | N | the files' `run` with a stand-in kit that exits 1 and prints nothing | red: every case `pass` | refused, `RunnerError`: the kit's output incoherent |
| RX2 | N | the same, its summary line saying clean | red: `pass` | refused |
| RX3 | E | `run_places` with the same stand-in kit | no red: `incoherent` | `incoherent`, by the same function |

### K. The whole list's own findings (decision 93)

*Written at AF2's start, 23:20, by `date`.* AF's last whole list's eight errors ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 78), each with its case unchanged; each checked by `--only` with `--reasons` before the whole list (decision 94, (3)), its verdict `killed`, at its own assertion or at its declared fall.

| Mutant | Its case | AF's whole list | Now |
|---|---|---|---|
| `kit-entry-point-wrong` | `tests/test_cli.py::test_kit_command_points_at_main` | error: `TypeError at tests/test_cli.py` | rewritten: `kit = "sys:exit"`; killed at its assertion |
| `install-folder-local` | `tests/test_install.py::test_the_worktrees_share_the_hooks` | error: `NotADirectoryError at _local.mkdir` | rewritten: the hooks' folder by `--git-dir`; killed at its first assertion |
| `citations-missing-value-passes` | `tests/test_citations.py::test_record_without_its_value` | error: `KeyError at tools/citations.py` | declares `KeyError at tools/citations.py` |
| `engine-no-restart` | `tests/test_engine.py::test_the_file_after_the_trap_is_searched` | error: `failed search` | declares `failed search` |
| `engine-start-timed` | `tests/test_engine.py::test_the_childs_start_is_not_timed` | error: `failed search` | declares `failed search` |
| `status-python-unchecked` | `tests/test_install.py::test_status_fails_on_a_gone_python` | error: `FileNotFoundError at subprocess._execute_child` | declares it |
| `commit-needs-head` | `tests/test_commit.py::test_before_the_first_commit` | error: `GitError at gitindex.git` | declares it |
| `message-read-as-a-list` | `tests/test_lists.py::test_the_message_keeps_its_own_reading` | error: `UnicodeDecodeError at utf_8_sig.decode` | declares it |

### 18. The warnings' test-name line (decision 94)

*Written at AF2's start, 23:20, by `date`.* `-p no:warnings` stays in the trial; `warnings-summary-read`'s case moves from AO14, which stays as it is, to WN1.

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| WN1 | N | a stand-in case parametrized with the id `a.py:1: X`, which warns and fails at its assertion, its stand-in mutant judged by the instrument | no red: `killed`, the guard in | `killed`; with `warnings-summary-read`, `error (a failure pytest reported, not read)` |

### The instrument's items: 6, 7, 8, 9, 11, 12, 14, 15 and 17 (decision 92's last place)

*Written at AF2's start, 23:20, by `date`.* Item 6: a test is a clock's when pytest's own collection selects it by `-m clock`, read once from the still copy, so that a test in a class and a mark written as a call count. Item 7: the unmutated suite past its limit is said as such. Item 8: the group's end, in the runner's `kit` and in `limited`, takes `ProcessLookupError` and `PermissionError` (named, not generic) and goes on to reap the child. Item 9: the instrument copies the root once, at its start, into a still copy, the root of the first check, of every mutant's copy, of the unmutated runs and of the clock's confirmations, and prints each verdict as it comes. Item 11: the clock's confirmation goes into the one function, so that `verdict` and `--reasons` only translate what it returns, a declared fall at a clock's test confirmed too. Item 12: a death counts only when the same case, alone and with no mutant, passes in the still copy; its run cached by case for the run (the list holds 718 distinct cases for 770 mutants: about one more run of a case per death, an estimate of 25 to 35 more minutes for a whole list, measured at the acceptance). Item 14: one function of `tools/broad_except.py` returns the watched handlers, each a handler and not a whole function (a door holds one generic `except`), every `.py` of an observed folder at any depth; the form check and the observer read its return. Item 15: the form check reads `tests/`, `src/`, `tools/` and `evaluation/` by rule, and the list's folders only add. Item 17: the door's note finds the raising frame by walking `__traceback__` with builtins alone, so that a child run from a folder that holds a `traceback.py` or a `pathlib.py` still notes its door.

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| CK1 | N | a stand-in clock's test inside a class, its mutant dying while the unmutated case is slow right after | red: `killed`, no confirmation | `error (the clock)` |
| CK2 | N | a stand-in clock's test whose mark is written as a call, `@pytest.mark.clock()` | red: `killed` | `error (the clock)` |
| CK3 | E | a stand-in test with no mark, slow the same way, its mutant dying at its assertion | no red: `killed`, no confirmation | the same |
| SL1 | N | the stand-in with a `--suite-limit` its unmutated suite cannot meet | red: `the suite fails unmutated: no mutant can be judged` | `the suite ran past its limit unmutated: no mutant can be judged`, exit 1 |
| KG1 | N | the runner's `kit` past its limit, the group's end raising `PermissionError` (macOS: a leader alone left, ended and not reaped) | red: the error rises | `None`, past its limit |
| KG2 | N | `tools/mutants.limited`, the same | red: the error rises | `(None, "")` |
| KG3 | E | both with `ProcessLookupError`, the group gone | red: the error rises | as KG1 and KG2 |
| TS1 | N | a stand-in list of two mutants, the root's file edited after the first verdict so that the second's excerpt is gone | red: the second `error (its excerpt occurs 0 times)` | the second judged on the start's tree, `killed` |
| TS2 | N | the run stopped after its first verdict | red: no verdict printed | the first verdict printed |
| TS3 | E | the still copy: the kit's files alone, a file the root's `.gitignore` ignores left out | no red: left out | the same |
| CC1 | N | `--reasons` on a stand-in mutant at a clock's test that declares its fall, the unmutated case slow right after | red: `at its declared fall` | `not at its own assertion (the clock)` |
| CC2 | E | the verdict on the same mutant | no red: `error (the clock)` | the same, by the one function |
| UB1 | N | a stand-in case that passes in the suite and fails alone (it needs a state an earlier test sets), its mutant changing nothing it reads | red: `killed` | `error (its case fails unmutated, alone)` |
| UB2 | N | `--reasons` on the same | red: `at an assertion of its own case` | `not at its own assertion (its case fails unmutated, alone)` |
| UB3 | H | an ordinary stand-in mutant | no red: `killed` | the same, its unmutated run made once |
| WH1 | N | a stand-in door one folder down in `evaluation/`, turning its `IndexError` into a value | red: `killed`, the observer walking the top folder alone | an error naming the door's note |
| WH2 | N | a second generic `except` in a stand-in `main` of the kit's `cli.py`, outside the call of `run` | red: not named, the whole function a door | named |
| FR1 | N | the form check on a root whose list targets no file of `tests/`, a generic `except` there | red: not read | named |
| DB1 | N | a stand-in child that puts first on its path a folder holding a `traceback.py` and a `pathlib.py` of its own, as the generator's child puts the generator's folder, its door turning an `IndexError` into a value | red: `killed`, the note not written | an error naming the door's note |

*Amended at 23:58, by `date`, before the red, from the tests as written (`tests/test_af2_identity.py`, `test_af2_keys.py`, `test_af2_product.py`, `test_af2_harness.py`, `test_af2_red.py`, `test_af2_instrument.py`, and C4 in place in `tests/test_reader.py`): AI6 and AI7 read the list in process, through the one helper `caught`, so that their mutants die at the assertion and declare nothing; AI4's empty e-mail, measured on this machine's Git 2.54.0 before the red, is recorded by `git var` as `Name <>`, so the kit follows it and reads such a line, where a name empty or of stripped signs alone Git refuses; the files' run refuses an incoherent summary with `the kit's summary does not agree with its exit and its lines`; WH2's door is the generic `except` whose `try` calls what the observer watches (`run`, in the kit's `cli.py`), never the whole function; and `tests/test_no_red.py::test_the_red_record_s_failures_by_function` (NR2), one of the 39, counts an `ERROR` line by `SystemExit` as a red, which section H's rule turns off, so it changes at H's green and its mutant is made again there.*

*Amended at 00:09, by `date`, at the red: DB1's first form put the shadowing modules beside the stand-in child, which runs with `-I` and so never has its own folder on its path; it passed on the code before. Its row now follows the generator's child, which puts its folder first on its path. And two `no red:` rows failed on the code before by my values, not by the code: AV11 reads the dates as Unix time (`%at %ct`), Git 2.54.0 writing a UTC date as `Z` in its strict ISO form; AM1's summary is `kit: review: 1 file`. Each runs again in the red's second record.*

*Amended at 00:42, by `date`, at the green, the whole suite passing (1,318), and changed after it: in `3f485a5`, with decision 95's AU1 and AU2 (recorded at 00:48) and WR18's why in place of its first reading (the count by commit, 51 against 51); at the close, with the count by git (notes-outputs, 46). Four mutants of section G changed, each because its first form could not die at its case: a hook that drops the author's name alone leaves ID4's outsider off the list by its e-mail, so `hook-drops-author` drops both, and ID5 gets `author-read-as-committer`, while the two planned, each dropping one field, get cases of their own, AU1 and AU2 (decision 95); `brought` is already unique by pair (`src/privacy_kit/cli.py`, line 430, "each pair once"), so a summary counting by pair gives WR18 the same by construction, not for want of data in the case, the deduplication having its own mutant, `history-pairs-twice`: so `repository-files-by-path`, and HR1's `history-summary-pairs` counts the files as the commits, 3 against 5. Four tests changed after the red, each run again on the code before (`docs/method/AF2/red.txt`, its runs 3 to 5): AK7 reads a headers' dict, its value quoted, since `authorization` among the keys cannot reach the command line's `Bearer`, 6 characters; AV6 and AV9 each carry the fields that leave its own check the only one that refuses; NR2 under section H's rule. `tests/test_identities.py::test_a_list_line_git_would_write_otherwise_never_matches` (ID16) deleted, its replacement AI1 to AI3. DR6's and DR7's fixtures (`tests/test_af_forms.py`): a door's `try` calls what its observer wraps (item 14). `reader-same-ignores-outcome` is new: the list held no such mutant. And 18 older mutants whose excerpts the green moved (of `tools/mutants.py`, `tools/broad_except.py`, `src/privacy_kit/identities.py`, `src/privacy_kit/rules.py` and `evaluation/runner.py`), each rewritten to the same mutation on the new code, the whole list's excerpts checked by script; their count, by git ([AF2/notes-outputs.txt](../AF2/notes-outputs.txt), 46).*

*Amended at 01:03, by `date`, after a preview of AF2's 141 new and changed mutants by `--reasons` (00:45 to 01:00; a preview, the tree having changed during it by the cases of decision 95): 135 at their own assertion or their declared fall, six otherwise, each answered at its cause. AR1's two commits were one object (the same tree, parent, message and second), so their messages now differ; AI5b's commit mode listed `Kit Test` too, which the name with its space taken off matched, so it lists its own form alone; the install cases had no configured identity, so `git var` failed where the leak of decision 95 needs it to fall back, and ID4, AU1 and AU2 configure the listed one, as a user's own; the printing detector of G13 (`tests/canary.py`) flushes, so that an output left unmuted shows before the child ends; `repository-identities-optional` is rewritten on the list's bytes, where the first form fell later, at `in_order`; and `identity-crud-nbsp` declares the refusal its rule causes, `Stop at cli.listed_in`. Each changed case run again on the code before (`docs/method/AF2/red.txt`, run 8); then all of AF2's mutants by `--reasons` again, with the tree still.*

### N. AF2's close: the code-review pass's seven points and the worktrees (decision 96)

*Written at 03:03, by `date`, before any red of the block, from decision 96; its one red and the second, last whole list cover every row below, and any error the first whole list shows joins them (decision 96, (1)). The ids skip BK2, which no row, test or record ever held: ten rows, BK1 and BK3 to BK11, each with its red ([AF2/red.txt](../AF2/red.txt), 5).*

| # | Axis | The case | Before | After |
|---|---|---|---|---|
| BK1 | N | a stand-in whose `-m clock` collection fails (its conftest refuses that selection), a slow mutant at a clock's test | red: `killed`, no test read as a clock's | the run stops at its start: `the clock's tests could not be read: no mutant can be judged`, exit 1 |
| BK3 | N | the form check on a stand-in `cli.py` whose `main` holds a generic `except` around `subprocess.run(...)` | red: not named | named |
| BK4 | N | the same around a nested function that calls `run`, never called | red: not named | named |
| BK5 | N | a red record's `ERROR` line by `AssertionError` (a fixture's) | red: a red | no red |
| BK6 | N | `tools/mutants.limited` past its limit, the group's end raising and leaving a grandchild that holds the pipe | red: it waits for the grandchild, which is gone when it returns | `(None, "")`, the grandchild still alive when it returns; the grandchild then ended by its group in the test's `finally`, and checked gone |
| BK7 | N | the runner's `kit`, the same | red: it waits, the grandchild gone | `None`, the grandchild alive when it returns, then ended and checked gone |
| BK8 | N | a stand-in case whose unmutated run alone passes `--case-limit`, its mutant failing fast | red: `error (its case fails unmutated, alone)` | `error (its unmutated case passed its limit)` |
| BK9 | N | a list's line whose name starts with a no-break space and `#` | red: read as a comment, the identity refused | read as the identity, as Git records it |
| BK10 | N | a folded trailer whose continuation line holds a space and a no-break space | red: its span ends at that line | its span takes the line, as Git folds it |
| BK11 | N | `reader.Invalid` copied and pickled | red: `TypeError` | the same message and field |

| Mutant | What it does | Killed by |
|---|---|---|
| `clock-collection-unread` | the clock's collection's exit not read | BK1 |
| `door-call-by-attribute` | a door's call counted by an attribute's name too | BK3 |
| `door-call-nested` | a door's call counted inside a nested function | BK4 |
| `no-red-error-lines` | an `ERROR` line counted as a red | BK5 |
| `limited-no-grace` | `limited` waits for the pipe with no limit after the group's end fails | BK6 |
| `runner-kit-no-grace` | the runner's `kit` the same | BK7 |
| `baseline-limit-as-failure` | an unmutated run past its limit read as a failure | BK8 |
| `identity-comment-unicode` | a comment found after Python's white space | BK9 |
| `trailer-blank-unicode` | a continuation line blank by Python's white space | BK10 |
| `invalid-one-argument` | `Invalid` built on one formatted argument | BK11 |

*Amended at 04:04, by `date`, at the block's green: BK6 and BK7 checked first a time's ceiling, which the None-check found passing for a function giving None (BK7) and which a slow runner would turn red; on the owner's precisions, each now checks the call's result, the grandchild that holds the pipe still alive when the call returns, and ends that grandchild in its own `finally`, by its group with the real `killpg`, checking it gone, so that no process holds a pipe between cases, in the CI or in the whole list's copies. Each form's red on `3f485a5`'s code is in `docs/method/AF2/red.txt`, section 5. The block moved nine older mutants, each rewritten to the same mutation on its code (`identity-comments-strict`, `trailers-fold-first-line`, `reasons-observer-off`, `harness-kills-kit-only`, `clock-by-syntax`, `clock-never`, `clock-always`, `runner-killpg-raw`, `mutants-killpg-raw`).*

*The order of the work (decision 92): the red of every row at once; then the green item by item, in the inner order: G, D, I; J; 5, 13, 16; H's rule; K and 18; the instrument's items; each closed by its rows before the next; past the ceiling, the scope changes from that order's end.*

## The mutants

Each switches off or swaps one rule and names the case that kills it, each killed at an assertion of its own case, its declared death, if any, said; every `no red:` row is named by one.

| Mutant | What it does | Killed by |
|---|---|---|
| `identity-ends-unchecked` | the list's line not compared with its `recorded` form | AI1 |
| `identity-email-unchecked` | the e-mail not compared | AI2 |
| `identity-spaces-allowed` | the spaces before the `<` taken | AI3 |
| `identity-crud-dot` | `.` counted among the stripped characters | AI6 |
| `identity-crud-digit` | a digit counted among them | AI7 |
| `identity-crud-nbsp` | a no-break space counted among them | AI5 |
| `undated-python-strip` | `undated` trims by `str.strip()` | AI5b `[commit]` |
| `trailer-value-python-strip` | a trailer's value trimmed by `str.strip()` | AI5b `[trailer]` |
| `identity-error-prints` | the refusal prints the line | AI8 |
| `redact-keeps-hit` | a path's hit printed before its bracket (`findings.py`, line 76) | PT16 |
| `terms-content-off` | the terms' rule gives no hit in a content | PT1 |
| `terms-path-off` | no hit in a path | PT2 |
| `terms-message-off` | the message mode's engine without the terms' rule | PT3 |
| `hook-drops-author` | the hook drops Git's author's name and e-mail (`install.py`, its `exec` line) | ID4 |
| `author-read-as-committer` | the commit mode reads the committer's identity for the author's | ID5 |
| `hook-drops-author-email` | the hook drops Git's author's e-mail (decision 95) | AU1 |
| `hook-drops-author-name` | the hook drops Git's author's name (decision 95) | AU2 |
| `child-stdout-shown` | the engine's child keeps its standard output | G13 |
| `password-span-whole` | the password's hit spans the key, the sign and the value | AS1 |
| `url-span-whole` | the URL's hit spans the whole URL | AS2 |
| `message-required-off` | the message mode reads the list as not required | AM1 |
| `history-pairs-twice` | the set of pairs taken out (`cli.py`, line 431) | AR1 |
| `repository-identities-optional` | no identities list read as an empty one | WR17 |
| `repository-required-wins` | the whole-repository mode's flag loses to `required` | WR12 |
| `repository-files-by-path` | the summary counts files by path | WR18 |
| `history-summary-pairs` | the summary counts the files as the commits | HR1 |
| `no-red-any-reason` | any reason makes a red | AN1 |
| `no-red-cut-reason` | a cut reason makes a red | AN2 |
| `no-red-no-reason` | a line with no reason makes a red | AN2b |
| `no-red-assertion-off` | `AssertionError` makes no red | AN4 |
| `no-red-by-id` | the red counted by pytest's id | AN5 |
| `keys-hyphen-off` | the separator class without `-` | AK1 `[api-key]` |
| `keys-dot-off` | without `.` | AK1 `[api.key]` |
| `keys-joined-off` | the separator required | AK1 `[secretKey]` |
| `keys-aws-separators-off` | `aws_secret_access_key` with `_` alone | AK1 `[aws-secret-access-key]` |
| `keys-space-separator` | a space taken as an assignment's sign | AK3b |
| `keys-at-start` | a key at a name's start counts | AK4 |
| `keys-reads-off` | an environment read as the value of a new spelling counts | AK5 |
| `keys-authorization` | `authorization` among the keys | AK7 |
| `keys-separator-unbounded` | the separator class repeated without bound | AK8 |
| `keys-underscore-off` | the separator class without `_` | AK9 `[api_key]` |
| `validate-*` (nine: `validate-message-off`, `validate-files-list-off`, `validate-tag-values-off`, `validate-review-paths-empty`, `validate-pass-keys-off`, `validate-outcome-off`, `validate-finding-keys-off`, `validate-types-empty` and `validate-place-off`, in AV1 to AV9's order; their ids spelled out at the close, for the check of the names, which reads an id whole) | each of AV1 to AV9's checks switched off | AV1 to AV9 |
| `reader-date-off` | the fixed date not given | AV11 |
| `reader-same-ignores-outcome` | the outcome not compared (P1b's, now killed by the rewritten case) | C4 |
| `reader-why-by-message` | the reader's why cut from the message at its first `: ` | AY1 |
| `runner-why-by-message` | the runner's, the same | AY2 |
| `counts-measured-open` | measured is any outcome off a list of the bad classes | CU1 |
| `counts-time-measured` | `time` counted as measured | CU3 |
| `counts-review-unmeasured` | `review` taken out of the runner's three | CU4 |
| `run-coherence-off` | the files' run reads no summary | RX1 |
| `coherent-one-without-summary` | an exit 1 with no summary is coherent | RX3 |
| `kit-entry-point-wrong`, `install-folder-local` | rewritten (decision 93): section K | their cases |
| six of section K | each declaring its fall (decision 93) | their cases |
| `warnings-summary-read` | its case moved (decision 94) | WN1 |
| `clock-by-syntax` | the mark read from the test file's syntax tree, as before | CK1 |
| `clock-never` | no test is a clock's | CK2 |
| `clock-always` | every test is a clock's | CK3 |
| `suite-limit-said-failing` | the unmutated suite past its limit said as failing | SL1 |
| `runner-killpg-raw` | the runner's `kit` lets the group's end raise | KG1 |
| `mutants-killpg-raw` | `limited` lets it raise | KG2 |
| `still-copy-off` | every copy taken from the root itself | TS1 |
| `verdicts-at-the-end` | the verdicts printed at the run's end | TS2 |
| `still-copy-everything` | the still copy takes every file of the root, the ignored ones too | TS3 |
| `reasons-clock-skips-falls` | `--reasons` confirms the clock at its own assertion alone | CC1 |
| `verdict-clock-off` | the verdict does not confirm | CC2 |
| `baseline-exit-ignored` | the unmutated run's exit not read | UB1 |
| `baseline-only-on-stray` | the unmutated run made only on a stray line or a note | UB2 |
| `baseline-inverted` | a death counts only when the unmutated run fails | UB3 |
| `watched-top-level-only` | the observed folders' handlers at their top level alone | WH1 |
| `door-whole-function` | a door is its whole function | WH2 |
| `folders-by-list-alone` | the form check reads the list's folders alone | FR1 |
| `door-note-imports` | the door's note imports `traceback` and `pathlib` | DB1 |

**Decision 86's one-time check** (H), by `tools/no_red.py`'s own `touched()` ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 12): of P7's range, 16 tests with no red and no mutant, and 39 whose mutants meet `--reasons` for the first time; of P6's, 37 and 71. Each of the 53 gets a mutant named after its test, switching off what that test checks, written into this table by an amendment at AF2's start, before its red run, with its time; a test that cannot have one leaves, with its reason, in the report; each of the 110 runs through `--reasons`, and a mutant that dies elsewhere is rewritten. P6's `red-ci.txt` lists no failure, so the tool runs P6 with its other three records.

*Amended at AF2's start, 23:20, by `date`: of the 53, ten are section G's cases, each with its mutant above: of P7's sixteen, WR17, WR12, WR18 and HR1; of P6's thirty-seven, PT16, PT1, PT2, PT3, ID4 and ID5. The other 43, twelve of P7's and thirty-one of P6's ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 12), get theirs in one more amendment of this table before the red run, each read against its test and the code it checks, and judged by `--reasons` at the acceptance; `tests/test_identities.py::test_a_list_line_git_would_write_otherwise_never_matches`, which section D turns into a refusal, is rewritten there, its replacement named. *Note of 23:46, by `date`, the owner's, at the designer's launch:* each of the 39 gets a mutant of its own, its `kills` that test, never an existing mutant that names another; and, after the green, before the whole list, the 39, section K's eight and item 18's run again by `--only` with `--reasons` on the final tree, so that an excerpt the green moved shows there and not in the whole list.*

*Amended at 00:06, by `date`, before the red run: the 39 mutants of the one-time check, as the designer agent returned them ([AF2/mutants-launch.txt](../AF2/mutants-launch.txt); its return whole in [AF2/notes-outputs.txt](../AF2/notes-outputs.txt), 11), each checked on the working tree by script before it enters the list (its excerpt once, its text compiling and naming nothing new, its id new, its case collected: 0 problems), its death to be judged by `--reasons` at the acceptance and again on the final tree; of the 43, three left at P7 with their replacements ([P7/report.md](../P7/report.md), lines 29 to 31) and D's rewrite of ID16 is AI1 to AI3; NR2's mutant is made again at H's green, its expectation changing there (the amendment of 23:58).*

| Mutant | What it does (the designer's words) | Killed by |
|---|---|---|
| `trailers-outside-system-config-read` | The trailers' environment stops turning the system's Git configuration off (GIT_CONFIG_NOSYSTEM dropped). | `tests/test_git_view.py::test_the_trailers_are_read_outside_any_repository_with_no_configuration` |
| `clean-history-names-counted-twice` | The clean summary counts every name read, not each distinct name once (the tag at2 is a ref name and a tag name). | `tests/test_history.py::test_a_clean_history_is_clean` |
| `deleted-later-tip-only` | Only the last walked commit's (path, blob) pairs are read, not every commit's in the history. | `tests/test_history.py::test_a_file_deleted_later_is_still_read` |
| `link-target-unsized` | A symbolic link's blob (mode 120000) is left out of the blobs sized and read, so its target is not read as its content. | `tests/test_history.py::test_a_link_s_target_is_read_as_its_content` |
| `missing-tree-diff-tree-unchecked` | The history's diff-tree runs without its exit code checked, so a tree Git cannot read is no Git error. | `tests/test_history.py::test_a_missing_tree_is_a_git_error` |
| `history-path-replaced` | A history path's bytes are decoded with replacement, not kept by surrogateescape, so its byte that is not UTF-8 is no longer shown escaped. | `tests/test_history.py::test_a_path_that_is_not_utf8_prints_on_one_line` |
| `empty-history-in-review` | A history with no commit read ends in review instead of clean. | `tests/test_history.py::test_a_repository_with_no_commit_is_clean` |
| `tag-message-terms-off` | The whole-repository and push modes' engine leaves the terms' rule out when an annotated tag is read, so a tag's message is not judged by the terms. | `tests/test_history.py::test_a_term_in_a_tag_s_message_is_found` |
| `old-trailer-identity-unnamed` | A trailer off the identities list no longer adds the type identity to its line's finding. | `tests/test_history.py::test_an_old_trailer_off_the_list_is_found` |
| `not-a-repository-mode-misnamed` | The refusal outside a repository names the push mode for the whole-repository mode. | `tests/test_history.py::test_not_a_repository` |
| `old-trap-cause-swapped` | A search past its time limit is reviewed under the cause of a failed search. | `tests/test_history.py::test_the_trap_in_an_old_commit_ends_in_review` |
| `red-record-parameters-kept` | A red record's failure is read with its parameters, not by its function. | `tests/test_no_red.py::test_the_red_record_s_failures_by_function` |
| `malformed-file-stop-silent` | A run that stops on a malformed file ends with exit 4 and none of the kit's own lines. | `tests/test_errors.py::test_a_malformed_file_never_ends_in_a_traceback[commit-identities-not-utf8]` |
| `clean-message-in-review` | Every message goes to review as if a trailer Git reads could not be placed. | `tests/test_identities.py::test_a_clean_message_passes` |
| `latin-1-message-binary` | In the message mode, a message that is not UTF-8 is taken for binary instead of read as Latin-1. | `tests/test_identities.py::test_a_latin_1_message_is_read` |
| `listed-pair-dated` | An identity as git var gives it keeps its date and zone, so a listed pair no longer matches the list. | `tests/test_identities.py::test_a_listed_author_and_committer_pass` |
| `listed-trailer-divider-stops` | Git's trailers are read with a line of three hyphens as the message's end, so a trailer after it is not read. | `tests/test_identities.py::test_a_listed_trailer_after_a_line_of_hyphens_passes` |
| `commit-term-exception-lifts` | An exception of the type private_term is accepted, and lifts the term's hit. | `tests/test_identities.py::test_an_exception_never_lifts_a_term_in_the_commit_mode` |
| `four-pairs-first-span-only` | A hit's covering span is always the first one, so of several listed trailers only the first lifts its e-mail. | `tests/test_identities.py::test_claudes_four_pairs_pass_as_trailers` |
| `message-lines-at-cr` | A message's lines are counted at a carriage return too, not at the line feed alone. | `tests/test_identities.py::test_lines_count_at_newlines_only` |
| `message-list-from-head` | The message mode reads the identities list from HEAD, not from the index the commit is made of. | `tests/test_identities.py::test_the_commit_that_adds_a_models_pair_passes` |
| `scan-requires-identities` | The scan mode requires the identities list, read from the current folder, like the commit mode's. (declares `Stop at cli.listed_in`) | `tests/test_identities.py::test_the_scan_mode_reads_no_identity` |
| `attribution-email-not-excepted` | A listed identity's span no longer lifts the e-mail rule's hit. | `tests/test_identities.py::test_the_sessions_attribution_trailer_passes` |
| `pre-push-runs-repository` | The pre-push hook runs the whole-repository mode instead of the push mode. | `tests/test_install.py::test_a_commit_and_a_push_go_through_the_hooks` |
| `linked-worktree-not-a-repository` | A linked worktree, whose .git is a file, is taken for no repository. (declares `Stop at cli.repository`) | `tests/test_install.py::test_a_commit_from_a_linked_worktree_runs_the_kit` |
| `no-identities-list-empty` | A missing identities list is read as an empty one instead of stopping the run. | `tests/test_install.py::test_a_repository_with_no_identities_list_is_refused` |
| `commit-all-index-file-dropped` | The commit mode no longer keeps the GIT_INDEX_FILE Git gives the hook, so it reads the repository's default index. | `tests/test_install.py::test_commit_all_reads_the_change_not_staged` |
| `commit-path-index-file-dropped` | In the commit and message modes, the environment keeps the commit's variables but GIT_INDEX_FILE, so a partial commit's own index is not read. | `tests/test_install.py::test_commit_of_a_path_reads_that_path_only` |
| `terms-crlf-kept` | The terms list is decoded with its CRLFs kept, and a term keeps its carriage return. | `tests/test_lists.py::test_crlf_line_ends_are_read_as_line_feeds[terms]` |
| `url-template-blocks` | A template's {{ }} expression no longer passes as a whole value, a URL's password included. | `tests/test_rules.py::test_a_url_password_that_is_an_expression_passes` |
| `no-list-in-review` | With no list at the default path and none required, the run goes to review instead of turning the check off with its line. | `tests/test_terms.py::test_a_run_with_no_flag_finds_no_list_in_the_suite` |
| `terms-message-unfolded` | In the message's place, the text is not folded before the terms are searched. | `tests/test_terms.py::test_nfc_and_nfd_match_in_the_message` |
| `no-key-requires` | A configuration without the key private_terms requires the terms list. | `tests/test_terms.py::test_no_configuration_leaves_the_list_optional[no key]` |
| `required-never-met` | A required list is never met, even when it is present. | `tests/test_terms.py::test_required_with_a_list_present` |
| `terms-substring-per-line-quadratic` | A substring term's pattern scans lazily to its line's end from every start, so the search is quadratic in a line's length. | `tests/test_terms.py::test_the_terms_rule_ends_at_the_engines_size[_]` |
| `terms-word-backtracks` | A word: term's lookahead gets a nested lazy repetition before the term, which backtracks without end on a long line that does not hold it. | `tests/test_terms.py::test_the_terms_rule_ends_on_hostile_lines[x]` |
| `terms-hits-quadratic` | Each hit is put at the list's front, so collecting the hits is quadratic in their number. | `tests/test_terms.py::test_the_terms_rule_is_linear_in_its_hits` |
| `reasons-own-file-inverted` | --reasons no longer takes a failure at its own test file's assertion as at its own case. | `tests/test_tools.py::test_reasons_names_a_kill_at_its_own_assertion` |
| `reasons-unknown-id-dropped` | With --reasons, an id not on the list is no longer refused by name. | `tests/test_tools.py::test_reasons_refuses_an_id_not_on_the_list` |

**The whole list's own findings** (K; decision 87, (2)): each mutant AF's acceptance named, rewritten to its intent or declaring its death, its case named; the count "N of N" only at AF2's close, on its final tree.

## The size, piece by piece

By script, in decision 32's unit, an estimate ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 16): 572 to 1,237 lines (the kit's reading of an identity 129 to 229, the product's proofs 122 to 242, the keys 73 to 123, the triage's 3.1 82 to 132, the whole list's findings 0 to 80, the generic red's one-time check 106 to 316 and its rule 60 to 115); 1.5 times the top, 1,855, the ceiling (decision 87). Past it, the step stops, and the orchestrator says why.

*Made again at AF2's start, 23:20, by `date`, by decision 92, with every item but 10 ([AF2/notes-outputs.txt](../AF2/notes-outputs.txt), 8): 908 to 1,831 lines (estimate): the split's rows as they were; section K's eight (decision 93) and item 18 (decision 94), 20 to 41, in place of the whole list's 0 to 80; and items 5 to 9 and 11 to 17, sized from their code, 316 to 633. The new top passes 1,237, so the ceiling is 1.5 times it, 2,746 lines, its one rise (decision 92); past it, the scope changes by decision 92's inner order, from its end.*

## The red run

The new and changed tests run on the code before AF2, `107b46d`'s, in a throwaway worktree, with `COLUMNS=500`, so that pytest cuts no reason; each `red:` row fails at its assertion, recorded whole, by function, in `docs/method/AF2/red.txt`; each `no red:` row passes there, or fails for want of a name, and is proved by its mutant at the acceptance. AI4's empty e-mail is decided by the red.

## The acceptance

With the tree still during each run that copies it: the suite green; the None-check, 0; the whole list of mutants on the final tree by AF's instrument, each killed by its case, "N of N"; the reasons of AF2's new and changed mutants; `tools/no_red.py` by decision 86's rule on AF2's range and on AF's (decision 87, (1)), and its one-time run over P7's and P6's ranges; `tools/check_tests.py`; `tools/counts.py --kit`; `tools/ci_steps.py`; and the step's size.

## The close

Written at AF2's start, by the method's close (the code-review pass on AF2's diff, the whole list, the session's checker with the owner's `/usage` before, the pin and the push with the owner's ok).

## What the report checks, number by number

The cases by axis, the red's failures by reason, the suite's count, the None-check, the mutants (the new, the rewritten, the declared, the whole list's count), the tests with no red and their mutants, decision 86's one-time check by step, the size against its estimate and its ceiling, and each finding of the code-review pass and of the checker, with what was done.
