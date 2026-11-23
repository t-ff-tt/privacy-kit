# P1c: the check of citations

*Written on 2026-11-23, from 06:59, by `date`, before any of its code ([AGENTS.md](../../../AGENTS.md), 3.1). The step is the row P1c of [PLAN.md](../../PLAN.md), 3, and "the check of citations" in the layout of 2.11; decision 31 says why it is a step of its own and what this expectation says; decision 32 gives its unit; [AGENTS.md](../../../AGENTS.md), 4.7 is the rule it turns into code. No doubt of [PLAN.md](../../PLAN.md), 4.4 is P1c's: the tool reads no planted value and no file of the blind reserve.*

## What changes, and why

Until now each close checked its citations with the orchestrator's own scripts, outside the repository ([P1/close-checks.txt](../P1/close-checks.txt)), and the rule of [AGENTS.md](../../../AGENTS.md), 4.7 lived only in prose. P1c adds three files and changes nothing in `src/` nor in `evaluation/`, so the freeze holds:

- `tools/citations.py`: reads a JSON list of citations, or an object whose `citations` is that list, and checks each by its type; prints one verdict per citation and the counts; exits 1 on any failure;
- `tests/test_citations.py`: the cases below;
- `tools/mutants.json`: the mutants below, added to the 79.

## The piece and its model

- **What it promises:** each citation checked by its type, as 4.7 says.
  - `repository`: the excerpt, letter by letter, at the cited line of the cited file (an excerpt of several lines starts at that line). Found on another line, it fails, and the verdict says where it is.
  - `page`: the excerpt in the body of the page downloaded now from the cited address: its `<main>` element when it has one, else its `<body>`; never the head and its title, a `nav` menu, a `header`, a `footer`, an `aside`, a script or a style, at any depth. Whitespace is squashed on both sides, as HTML renders it. A `text/plain` page is its whole text.
  - `record`: a JSON file of the repository that is a list of records, exactly one record selected by the cited fields (`where`), and its cited field with the cited value.
  - `number`: the cited tool, a file under `tools/`, run again from the repository's root, exits 0, and the cited pattern, with one group, matches its output exactly once, with the cited value.
- **An empty result fails:** an empty list, a file that is not a list of citations, a type it does not know, a missing or empty field (an empty excerpt is in every line), and a citation that finds nothing.
- **What it protects against:** a citation that supports nothing and passes, the guide's "false by construction" (the excerpt found in the title, the menu or another line; the number of a loose pattern; a record picked from several); and a citation that makes the tool read outside the repository. Every cited file, the tool of a `number` included, resolves inside the repository, through any symbolic link; a page is fetched only over http or https, never `file:`; so no citation can make it read the blind reserve or the owner's private terms.
- **What stays out:**
  - a PDF, whose text needs an extractor outside the standard library (decision 6): a page of any type but HTML and plain text fails, never passes, and the orchestrator reads a PDF through macOS's PDFKit, as in this session's step 0b ([P1c/k7-sources.txt](../P1c/k7-sources.txt));
  - a page whose body is written by scripts in the browser: the tool finds no body, so it fails;
  - whether the excerpt supports the claim: that is the checker's reading of the sentence (decision 34);
  - running it in the CI: a page needs the network; the CI runs its tests, which serve their pages from 127.0.0.1.
- **What it prints:** one line per citation, with its id (or its position) and its type, then `ok` or `FAIL (the reason)`, and the counts. Never an excerpt, a page's text nor a record's value; a number's verdict may say the number its tool gave, a count about the code.
- **Its limits:** a page is cut at 10,000,000 bytes and 60 seconds, and a tool at 60 seconds; past either, it fails.

## The citation's format

```json
[
  {"id": "C-01", "type": "repository", "file": "docs/method/P1/acceptance.txt", "line": 12, "excerpt": "72 passed"},
  {"id": "C-02", "type": "page", "url": "https://example.org/terms", "excerpt": "the cited sentence"},
  {"id": "C-03", "type": "record", "file": "tools/mutants.json", "where": {"id": "freeze-skips-a-file"}, "field": "kills", "value": "tests/test_freeze.py::..."},
  {"id": "C-04", "type": "number", "script": "tools/counts.py", "args": [], "pattern": "cases: (\\d+)", "value": "185"}
]
```

The fields each type needs: `repository`, `file`, `line` and `excerpt`; `page`, `url` and `excerpt`; `record`, `file`, `where`, `field` and `value`; `number`, `script`, `pattern` and `value`, and `args` when the tool takes any. The `id` is optional.

## The cases, on the four axes

Before: `tools/citations.py` does not exist, so `tests/test_citations.py` fails at its import (`ModuleNotFoundError`), and the 73 tests of today pass, apart. After: the verdict below. The tests call the tool's `verdict` on a repository built in a temporary folder, with its pages served from 127.0.0.1 by the standard library's server; the command's cases run it as a process. The test's id is in brackets.

**The repository** (`test_repository`; a file of four lines, the second with two spaces between two words; beside the repository, a file with the same text):

| # | Axis | The case | After |
|---|---|---|---|
| R1 | happy | `[at-line]`: an excerpt of line 3, cited at 3 | `ok` |
| R2 | happy | `[two-lines]`: an excerpt from line 2 into line 3, cited at 2 | `ok` |
| R3 | negative | `[elsewhere]`: the excerpt of line 3, cited at 1 | `FAIL (not at line 1; it is at line 3)` |
| R4 | edge | `[next-line]`: the excerpt of line 3, cited at 2 | `FAIL (not at line 2; it is at line 3)` |
| R5 | edge | `[whitespace]`: line 2 with one space where the file has two | `FAIL (not at line 2)` |
| R6 | negative | `[past-the-end]`: cited at line 9 | `FAIL (not at line 9; it is at line 3)` |
| R7 | negative | `[empty-excerpt]` | `FAIL (missing or empty field: excerpt)` |
| R8 | negative | `[missing-file]` | `FAIL (not a file of the repository)` |
| R9 | adversarial | `[outside]`: `../` and the file beside the repository, at the right line | `FAIL (not a file of the repository)` |
| R10 | adversarial | `[link]`: a symbolic link inside the repository to that file | `FAIL (not a file of the repository)` |
| R11 | adversarial | `test_repository_refuses_an_absolute_path`: that file's absolute path | `FAIL (not a file of the repository)` |

**The page** (`test_page`; a page with a title, a menu, a `<main>` whose excerpt runs across a tag and a line break, an `<article>` beside `<main>`, and a footer; a page with no `<main>`, with a header, a paragraph and a menu inside a menu; a plain text; and a PDF's bytes that hold the excerpt as plain bytes):

| # | Axis | The case | After |
|---|---|---|---|
| P1 | happy | `[across-tags]` | `ok` |
| P2 | happy | `[plain-text]` | `ok` |
| P3 | edge | `[no-main]`: the paragraph of the page with no `<main>` | `ok` |
| P4 | negative | `[title]` | `FAIL (not in the page's body)` |
| P5 | negative | `[menu]` | `FAIL (not in the page's body)` |
| P6 | negative | `[footer]` | `FAIL (not in the page's body)` |
| P7 | negative | `[beside-main]` | `FAIL (not in the page's body)` |
| P8 | negative | `[header]` | `FAIL (not in the page's body)` |
| P9 | edge | `[nested-menu]`: the text after the inner menu, inside the outer | `FAIL (not in the page's body)` |
| P10 | negative | `[pdf]` | `FAIL (a page of type application/pdf, which this tool cannot read)` |
| P11 | negative | `[missing]`: an address that gives 404 | `FAIL (HTTP 404)` |
| P12 | adversarial | `test_page_refuses_other_schemes`: a `file:` address of a file holding the excerpt | `FAIL (only an http or https address)` |
| P13 | edge | `test_page_past_its_size`: the limit lowered to 1,000 bytes, a page of 2,000 | `FAIL (over 1000 bytes)` |

**The record** (`test_record`; a list of three records, `a` once and `b` twice, each with a field `kills`; beside the repository, a file with the same records):

| # | Axis | The case | After |
|---|---|---|---|
| D1 | happy | `[match]`: `a`, its value | `ok` |
| D2 | negative | `[other-value]`: `a`, `b`'s value | `FAIL (the field has another value, or none)` |
| D3 | negative | `[no-record]`: a `c` | `FAIL (0 records match)` |
| D4 | edge | `[two-records]`: `b`, the first `b`'s value | `FAIL (2 records match)` |
| D5 | negative | `[no-field]`: `a`, a field it does not have | `FAIL (the field has another value, or none)` |
| D6 | edge | `[empty-where]`: no field to select by | `FAIL (missing or empty field: where)` |
| D7 | adversarial | `[outside]`: the file beside the repository | `FAIL (not a file of the repository)` |

**The number** (`test_number`; `tools/count.py` prints `cases: 185` and `traps: 288`; `tools/fails.py` prints `cases: 185` and exits 1; `evaluation/count.py` prints `cases: 185`):

| # | Axis | The case | After |
|---|---|---|---|
| N1 | happy | `[match]`: `cases: (\d+)`, `185` | `ok` |
| N2 | negative | `[other-value]`: `186` | `FAIL (it gives 185)` |
| N3 | negative | `[no-match]`: a pattern found nowhere | `FAIL (the pattern matches 0 times)` |
| N4 | edge | `[twice]`: `: (\d+)` | `FAIL (the pattern matches 2 times)` |
| N5 | adversarial | `[no-group]`: the pattern `185`, `185` | `FAIL (the pattern needs one group)` |
| N6 | negative | `[exit]`: `tools/fails.py` | `FAIL (the tool exited 1)` |
| N7 | adversarial | `[outside-tools]`: `evaluation/count.py` | `FAIL (not a file of tools)` |
| N8 | edge | `test_number_past_its_time`: the limit lowered to 1 second, a tool that sleeps 3 | `FAIL (the tool ran past its limit of 1 s)` |

**The empties and the command:**

| # | Axis | The case | After |
|---|---|---|---|
| E1 | negative | `test_unknown_type`: the type `pdf`, and no type | `FAIL (unknown type: pdf)`, `FAIL (unknown type: None)` |
| E2 | negative | `test_command_refuses_an_empty_list`: `[]`, `{"citations": []}` and a file that is not JSON | exit 1, `no citation to check: an empty list is a failure`, each |
| E3 | happy | `test_command_prints_verdicts_and_counts_never_an_excerpt`: one citation that holds and one that does not | exit 1; the lines `C-01 (repository): ok`, `#2 (repository): FAIL (not at line 1; it is at line 3)` and `citations: 2; ok: 1; failed: 1`; no excerpt in the output |
| E4 | happy | `test_command_passes_when_every_citation_holds` | exit 0; `citations: 1; ok: 1; failed: 0` |

## The mutants, each with the case that kills it

| Mutant | What it does | Killed by |
|---|---|---|
| `citations-empty-list-passes` | the empty list exits 0 | E2 |
| `citations-exit-ignores-a-fail` | the command exits 0 with a citation failing | E3 |
| `citations-unknown-type-passes` | a type it does not know gives `ok` | E1 |
| `citations-empty-field-passes` | an empty string counts as a field | R7 |
| `citations-empty-where-passes` | an empty object counts as a field | D6 |
| `citations-unconfined` | the check that a file is inside the repository is switched off | R9 |
| `citations-no-resolve` | the path is made absolute but not resolved, so `..` and links stay inside by name | R10 |
| `repository-anywhere` | the excerpt anywhere in the file | R3 |
| `repository-window-wide` | the window reaches one line past the excerpt | R4 |
| `repository-squashed` | whitespace squashed before the comparison | R5 |
| `page-whole-document` | nothing skipped: the head, the menus, the footers count | P5 |
| `page-beside-main` | the text beside `<main>` counts too | P7 |
| `page-needs-main` | a page with no `<main>` has no body | P3 |
| `page-flat-skip` | a closing tag ends every skip, so the outer menu's rest counts | P9 |
| `page-any-type` | any type is read as text | P10 |
| `page-any-scheme` | the check of the address's scheme is switched off | P12 |
| `page-no-size` | no size limit | P13 |
| `page-whitespace-exact` | the page's whitespace is not squashed | P1 |
| `record-first-match` | the first of the records that match | D4 |
| `record-unconfined` | the record's file is read without the check of where it is | D7 |
| `number-first-match` | the first match of the pattern | N4 |
| `number-ignores-exit` | the tool's exit is not checked | N6 |
| `number-any-tool` | any file of the repository is a tool | N7 |
| `number-any-groups` | a pattern with no group is taken | N5 |
| `number-no-time` | no time limit on the tool | N8 |

25 mutants. Each kills at an assertion of its own case, checked by code as in P1: a script applies each in a throwaway copy and runs its case with `--tb=line`.

*Note of 07:12, by `date`, after the first acceptance: this expectation promises that a missing field fails, but its cases had only empty ones (R7, D6) and a missing type (E1); the guard against a missing field of any type, the record's `value`, was written before the first green run, found by reading the code, with no case. Its case is D8, `test_record_without_its_value` (negative: a record citation with no `value`; after, `FAIL (missing or empty field: value)`), and its mutant `citations-missing-value-passes`, the guard switched off, which is the code before it: the case fails, but at a `KeyError` of the tool, not at its assertion, since without the guard the tool stops with an error instead of a verdict. With them: 44 cases, 26 mutants, 105 in all; about 6 lines more (estimate), within the ceiling.*

## The size

Outside `docs/`, by `git diff --numstat`, lines added (decision 32), piece by piece and summed by script: `tools/citations.py`, 160 to 195; `tests/test_citations.py`, 165 to 210; `tools/mutants.json`, 46 to 54 (23 to 27 mutants, 2 lines each). In all, **371 to 459** (estimate); the ceiling, 1.5 times the top, 688. This passes the plan's 160 to 240 and its ceiling of 360: the plan's estimate came before the design, with no case listed, and the prompt of this session asks that a count past it be said before the red run. It goes to the owner now, before the red run, with the option of cutting the cases beyond the guide's text to hold the plan's ceiling.

*Note of 07:03, by `date`, before the red run: the owner kept the whole design, 371 to 459 lines, with a ceiling of 688 (decision 35), against cutting the five protections beyond 4.7's text, 325 to 409 with a ceiling of 613 (estimate, by script).*

## The acceptance

The whole suite; `tools/none_check.py`; the proof (`tools/masked_proof.py`); the whole list of mutants, 104, each killed by its own case, and the kill's reason of the 25 new by code; `python tools/freeze.py --check`; `tools/check_tests.py` from `36a2ffb`, with no test deleted or weakened; the size by `git diff --numstat`; and the tool on this step's own report: its citations in [P1c/citations.json](../P1c/citations.json), all `ok`.

*Note of 09:15, by `date`, after the session's checker ([skeptic/session-p1c-checker.json](../skeptic/session-p1c-checker.json)): S-01, the page's time limit, which this expectation says cuts a page at 60 seconds, was a limit on each wait for its bytes, not on the whole download, so a page that sends a byte at a time is never cut. Fixed at its root, red first ([P1c/red-s01.txt](../P1c/red-s01.txt)): one limit for the whole download, counted from before the connection. Its case is P14, `test_page_past_its_time` (edge: the limit lowered to 1 second, a page of 6 bytes sent one every 0.4 seconds, so that no single wait reaches the limit; before, `ok`; after, `FAIL (the page ran past its limit of 1 s)`), and its mutant `page-no-time`, the limit switched off. S-03: with the note of 07:12 and this one, the whole list above is 106 mutants, and the new ones 27, with 45 cases.*
