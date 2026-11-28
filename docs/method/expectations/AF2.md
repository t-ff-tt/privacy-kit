# AF2: the audit's fixes, after AF and before P8 (decision 90)

**The price of the worst case without this piece** ([AGENTS.md](../../../AGENTS.md), 1; decision 45): without AF2, a line of `.privacy-kit/identities` that Git records otherwise blocks its author with no word of why, and a name that starts with a space Git keeps is blocked the same way; a key written `api-key` passes; the leak's promises and four of the whole-repository mode's stand with no mutant of their own; a red that proves only a missing subcommand counts as a proof, over 53 tests of P7 and P6; and the score's comparator and the reserve's interface keep checks with no case. AF2's ceiling (below) is spent before P9 freezes the code.

*Drafted on 2026-11-28, at 07:57, by `date`, by decision 87, before any code: every row moved whole, by its id, from AF's revised expectation (its revision of 07:29, before the split, kept in the session notes; its first version is `f68084e`); read again at AF2's start, after AF and before P8 (decision 90), before its red run, with the whole list's findings AF's acceptance names.*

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

Each with its axis (H happy, E edge, N negative, A adversarial within the model) and its result before AF's code and after it. Every value is built at run time, by the planted generator's own functions or by letters at run time; no key's spelling and no value is written whole in a test's text.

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

*Added on 2026-11-28, at 17:33, by `date`: the owner's pre-flight of the whole list, nine items, each with its root, their cases written at AF2's start.* (9) The tree still by construction: the instrument takes a still copy at its start and makes it the root of every copy, baseline and confirmation (`own_files` already takes `.kit-files`, decision 77), and writes each verdict as it comes. (10) Moved to AF's close by decision 91: the child's environment by an allow-list, from one function; `--color=no` measured as telling nothing apart once the list holds. (11) The clock's confirmation inside the one function: `verdict` confirms on every exit 1 it accepts, `reason` only at its own assertion, and a declared fall leaves as `at its declared fall` with no clock; latent, since no clock's test declares anything and the list runs `verdict`, but against decision 89's letter; the root: the confirmation enters the function, and `verdict` and `reason` only translate what it returns. (12) No case runs alone with no mutant, and the unmutated run's exit is discarded (before decision 89); the root: a death counts only if the same case, alone and with no mutant, passes; the cheap guard, an unmutated run whose exit is not 0 is an error. (13) `counts.unmeasured()` decides by an open list of the bad classes, copied from the runner, tied to `ORDER` by no test; the root: measured is an outcome in block, review and pass, read from the runner, and the rest leaves named. (14) The door the form check allows is a whole function (`main`, `serve`), and `evaluation/` passes by its prefix, while `observe()` walks `evaluation/*.py` alone; the root: one function returns the watched handlers, and the form check and the observer read the same return. (15) `tests/` is read only because 7 mutants target it, so that without them decision 88's rule falls silent; the root: `tests/`, `src/`, `tools/` and `evaluation/` enter by rule, and the list only adds. (16) The runner's `run()` takes an exit 1 with no summary line and gives every case `pass` (in `run_places` it is `incoherent`); the root: an exit 1 with no coherent summary is never `pass`, in both; by decision 87, (4), should it move P8's table, the table is made again. (17) The generator child's door note imports `traceback` and `pathlib` after the folder's `sys.path.insert`; the root: the note walks `__traceback__` with builtins alone. (18) From the whole list of AF's close ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 53): `warnings-summary-read` survives, since decision 89 reads a crash line at a line's start alone and the warnings summary's lines are indented, so that `-p no:warnings` is now a second guard of the same fact; with item 10, either the guard goes and the mutant leaves with its reason, or a case tells them apart; AO14 keeps its red ([AF/red.txt](../AF/red.txt), 9) and a second mutant that the whole list killed, `capture-read`.

*Note of 2026-11-28, at 18:51, by `date` (decision 92): the ceiling rises once, at AF2's start, with every item sized by script; past 1.5 times the new top, the scope changes, by the inner order: the product (G, D, I), the runner's proofs (J), the three items of measure (5, 13, 16), the rule of the red (H), the count of "N of N" (K and item 18), and the instrument's items last.*

## The mutants

Each switches off or swaps one rule and names the case that kills it, each killed at an assertion of its own case, its declared death, if any, said; every `no red:` row is named by one.

| Mutant | What it does | Killed by |
|---|---|---|
| `identity-ends-unchecked` | the list's line not compared with its `recorded` form | AI1 |
| `identity-email-unchecked` | the e-mail not compared | AI2 |
| `identity-spaces-allowed` | the spaces before the `<` taken | AI3 |
| `identity-crud-dot` | `.` counted among the stripped characters (declares `Stop at cli.<function>`) | AI6 |
| `identity-crud-digit` | a digit counted among them (declares the same) | AI7 |
| `identity-crud-nbsp` | a no-break space counted among them | AI5 |
| `undated-python-strip` | `undated` trims by `str.strip()` | AI5b `[commit]` |
| `trailer-value-python-strip` | a trailer's value trimmed by `str.strip()` | AI5b `[trailer]` |
| `identity-error-prints` | the refusal prints the line | AI8 |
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
| `validate-*` (nine) | each of AV1 to AV9's checks switched off | AV1 to AV9 |
| `reader-date-off` | the fixed date not given | AV11 |
| `reader-same-ignores-outcome` | the outcome not compared (P1b's, now killed by the rewritten case) | C4 |

**Decision 86's one-time check** (H), by `tools/no_red.py`'s own `touched()` ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 12): of P7's range, 16 tests with no red and no mutant, and 39 whose mutants meet `--reasons` for the first time; of P6's, 37 and 71. Each of the 53 gets a mutant named after its test, switching off what that test checks, written into this table by an amendment at AF2's start, before its red run, with its time; a test that cannot have one leaves, with its reason, in the report; each of the 110 runs through `--reasons`, and a mutant that dies elsewhere is rewritten. P6's `red-ci.txt` lists no failure, so the tool runs P6 with its other three records.

**The whole list's own findings** (K; decision 87, (2)): each mutant AF's acceptance named, rewritten to its intent or declaring its death, its case named; the count "N of N" only at AF2's close, on its final tree.

## The size, piece by piece

By script, in decision 32's unit, an estimate ([AF/notes-outputs.txt](../AF/notes-outputs.txt), 16): 572 to 1,237 lines (the kit's reading of an identity 129 to 229, the product's proofs 122 to 242, the keys 73 to 123, the triage's 3.1 82 to 132, the whole list's findings 0 to 80, the generic red's one-time check 106 to 316 and its rule 60 to 115); 1.5 times the top, 1,855, the ceiling (decision 87). Past it, the step stops, and the orchestrator says why.

## The red run

The new and changed tests run on the code before AF, with `COLUMNS=500`, so that pytest cuts no reason; each `red:` row fails at its assertion, recorded whole, by function, in `docs/method/AF/red.txt`; each `no red:` row passes there, or fails for want of a name, and is proved by its mutant at the acceptance. AI4's empty e-mail is decided by the red.

## The acceptance

With the tree still during each run that copies it: the suite green; the None-check, 0; the whole list of mutants on the final tree by AF's instrument, each killed by its case, "N of N"; the reasons of AF2's new and changed mutants; `tools/no_red.py` by decision 86's rule on AF2's range and on AF's (decision 87, (1)), and its one-time run over P7's and P6's ranges; `tools/check_tests.py`; `tools/counts.py --kit`; `tools/ci_steps.py`; and the step's size.

## The close

Written at AF2's start, by the method's close (the code-review pass on AF2's diff, the whole list, the session's checker with the owner's `/usage` before, the pin and the push with the owner's ok).

## What the report checks, number by number

The cases by axis, the red's failures by reason, the suite's count, the None-check, the mutants (the new, the rewritten, the declared, the whole list's count), the tests with no red and their mutants, decision 86's one-time check by step, the size against its estimate and its ceiling, and each finding of the code-review pass and of the checker, with what was done.
