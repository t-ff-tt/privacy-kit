# P1b: the reserve's reader, the corpus and the `download` type

*Written on 2026-11-23, from 10:32, by `date`, before any of its code ([AGENTS.md](../../../AGENTS.md), 3.1). The step is the row P1b of [PLAN.md](../../PLAN.md), 3; decision 32 gives its unit, decision 30 the corpus's criterion, decision 38 and its note the `download` type, and decision 39 the corpus's folder and how it is extracted. The reader's interface is [PLAN.md](../../PLAN.md), 4.1, made concrete in [briefs/reserve.md](../briefs/reserve.md), lines 52 to 84; 4.4's paragraph for P9 asks the reader to compare findings by their pairs. No doubt of [PLAN.md](../../PLAN.md), 4.4 is P1b's to answer: the reader applies no rule, and its stand-ins keep away from every edge. None of the five frozen files of `evaluation/` changes, so the freeze holds.*

## What changes, and why

- `evaluation/reader.py`, new: the blind reserve's reader. It loads a generator of the reserve's interface, checks each case against that interface, turns it into the planted set's form, so that one runner serves both sets (P1's expectation), and makes each case's commit and tag.
- `tools/corpus.py`, new: the public corpus's choice, by the criterion of decision 30 read mechanically below, its download into `~/portfolio-corpus/privacy-kit/` (decision 39), and a check that the extracted corpus is still what was downloaded.
- `evaluation/corpus.json`, new, written by `tools/corpus.py download`: the manifest, each repository with its commit, its license and its archive's sha256 (the row's "done when").
- `docs/method/P1b/corpus-choice.json`, new, written by `tools/corpus.py choose`: decision 30's record, each kind's queries, their time, the first 30 results and each verdict.
- `tools/citations.py`: the fifth type, `download` (decision 38). The download loop of `page` moves into one function, `fetch`, which the `download` type and the corpus share, as decision 38 asks ("the same code"); `page`'s verdicts do not change, and P1c's 14 page cases pin them, passing the same before and after ([AGENTS.md](../../../AGENTS.md), 3.2, the change with no red). The loop keeps its chunks in a list, joined once, since a bytes object that grows by `+=` is copied at each chunk, which on an archive of tens of MB is quadratic.
- `tests/test_reader.py` and `tests/test_corpus.py`, new; `tests/test_citations.py`, the `download` cases.
- `tools/mutants.json`: 75 new mutants, added to the 106.

## The reader

### What it promises

- **`load(folder, wrapper=())`** gives `(seed, cases)`. It runs the generator, `reserve.py` at the root of `folder`, which may import its own packages beside it, in a child process: `wrapper`, then this Python with `-I -B`, a short stub, `folder` and an output file in the parent's own temporary folder. The child's working folder is a new, empty temporary folder; its output and its errors are captured and never printed. The stub imports the standard library it needs before it puts `folder` on its path, so that a file of the generator named like a standard module is not loaded in its place. It writes the seed, then one JSON line per case, in the order of `cases()`, with each `bytes` as base64; the parent checks each case (`validate`), turns it into the planted form (`normalize`) and deletes the file. A generator that fails gives `ReaderError("the generator failed: <the exception's class>")`, never its message nor its traceback; one that runs past the limit, `ReaderError("the generator ran past its limit of <N> s")` (600 s; the tests lower it). `wrapper` is where P9 puts R's sandbox wrapper (4.1).
- **`validate(case_id, raw)`**, the brief's interface, key by key; a refusal is `Invalid("<id>: <where>")`, naming the field, never its value:
  - exactly the ten keys of the brief (`its keys are not the interface's`); `id`, the case's own (`its id is not its own`); `rule`, one of the 14 rules or `review` (`rule`); `near_miss`, a `bool` (`near_miss`);
  - `files`, a list of `{"path": str, "data": bytes}`, exactly those keys (`files[<n>]`); each path safe (below; `files[<n>].path`); no two paths equal ignoring case, since macOS's file system would write one over the other (`files: a path repeats`);
  - `message`, `None` or a `str` (`message`); `author` and `committer`, `None` or `Name <e-mail>`, the name with no space at either end and no `<`, `>` or line break, the e-mail with none of those nor a space (`author`, `committer`); `tag`, `None` or exactly `{"name", "tagger", "message"}`, all `str`, the tagger as an identity (`tag`); `terms`, `None` or a `str` with a line that is neither blank nor a comment (`terms`);
  - `expected`, exactly the two branches (`expected`), each an OUTCOME (`expected.<branch>`): `{"outcome": "pass"}`; `{"outcome": "review", "paths": [...]}`, not empty, each one of the files' paths; `{"outcome": "block", "findings": [...]}`, not empty; each FINDING (`expected.<branch>.findings[<n>]`) exactly `{"types", "place", "path", "line"}`, its types not empty, sorted, with no repeat, each one of the 13 types; its place one of the eight; its path one of the files' paths for `content` and `path`, else `None`; its line an `int` of 1 or more for `content`, `message`, `trailer` and `tag_message`, else `None`, and never a `bool`.
- **A safe path** (for `validate` and for `commit`, one function): a non-empty `str` with no NUL, not starting with `/`, whose parts, split at `/`, are never empty, `.` or `..`, nor `.git` in any case. (The note of 10:53, below, narrows it to three rules, as the code has it.)
- **`normalize(raw)`**: every field that can hold a value in a masked value, of the planted set's kinds (`path`, `data`, `message`, `author`, `committer`, `terms`, `tag_name`, `tag_tagger`, `tag_message`); the expected result names each file by its index in `files`, as the planted set does: a finding's `path` becomes `file`, a review's `paths` become `files`.
- **`outcome(case, branch)`**: the OUTCOME of `without_word` or `with_word`, the branch that P5 decides; any other is a `ValueError`.
- **`same(expected, actual)`**: two OUTCOMEs are the same when their outcome is, and their pairs: for a block, the set of (place, file, line, type) over every type of every finding; for a review, the set of its files. How the hits of one line group into findings (doubt 14) moves no case.
- **`commit(case, folder)`**: the case as one commit, with its tag, in a new repository at `folder`, from either set's form:
  - `git init` with an empty template, so that the repository has no hook; every Git call with no global nor system configuration (`GIT_CONFIG_GLOBAL` at the null device, `GIT_CONFIG_NOSYSTEM`), with no `GIT_*` variable of the caller's environment, and with `core.autocrlf` off, so that the owner's configuration (a hook path, a signing key, a template) and a hook's `GIT_DIR` change nothing;
  - each file written by its path, checked safe again, with its bytes as they are; when the case has no `.privacy-kit/identities`, one that holds only the default identity; a case's own file is never changed;
  - the commit with `--cleanup=verbatim`, its message from standard input, its author and its committer the case's or the default; the tag, when there is one, annotated, with `--cleanup=verbatim`, its tagger as the identity Git records;
  - every commit and tag dated `2026-01-01T00:00:00+00:00`, so that the same case gives the same commit;
  - the terms list, when there is one, written to a file beside `folder`, never inside it; `commit` returns that file's path, or `None`.
- **The defaults:** the identity `Kasu Tozi <kasu.tozi@example.org>`, its name of syllables and its e-mail in a reserved domain (the brief, line 73), with consonants that neither the filler nor the fake terms use; the message `Kasu tozi pake sute`, with a line break.

### What it protects against

A malformed case measured as if it were sound; a planted value in a printed line or a test's report; the generator changing the reader's own process (a module of its own named like a standard one); bytecode or a file written into the reserve's folder, which P9's sandbox would deny; a case's file written into `.git`, where a hook would run, or outside the folder; Git's cleanup moving the lines of a message; and the owner's Git configuration or a hook's environment changing the commit.

### What stays out

- Running the kit on the commit: the kit's modes come in P3 and later. The matching of a path shown with `[<types>]` to its raw path (2.4) needs the kit's output, so it waits for the first runner that reads it, in P4; the flag that points the kit at a terms file is P6's (2.5), so the reader writes the file and gives its path.
- The blind reserve itself: nothing loads it until P9. The tests load only stand-ins that they write; the acceptance checks, by a search, that no file of the repository names the reserve's folder.
- P9's isolation: the reader takes R's sandbox wrapper as `wrapper`, and P9 brings it in (4.1).

## The corpus

### Decision 30, read mechanically (fixed here, before the choice)

The date of the choice is this session's, 2026-11-23; "the 12 months before" begin on 2025-11-23.

1. **The kind**, in decision 30's order: `agents` (`ai-agents`, `llm-agent`), `api-or-sdk` (`rest-api`, `api`, `sdk`) and `data` (`data-engineering`, `etl`, `analytics`). "A repository counts for one kind only" is read as: a repository with a topic of an earlier kind is not a candidate of a later one.
2. **Python:** by GitHub's count of bytes per language, Python over half the total, strictly.
3. **The license:** the first file at the root of the pinned commit, by name, named `LICENSE`, `LICENCE` or `COPYING`, with no extension or `.md`, `.txt` or `.rst`, in any case, holds the text of one of the three: MIT, "Permission is hereby granted, free of charge"; BSD, "Redistribution and use in source and binary forms"; Apache-2.0, "Apache License" and "Version 2.0". With no such file, or with none of the three, it fails.
4. **In use:** 1,000 stars or more; the last commit of its default branch, by its committer's date, on or after 2025-11-23.
5. **No data dumps:** none of its topics is `dataset` or `datasets` (its purpose is not data); and its data files, by the extension in lowercase (`.csv`, `.tsv`, `.json`, `.jsonl`, `.parquet`, `.xlsx`, `.sql`), under 10% of its files, strictly.
6. **Not about personal documents:** its name, description and topics, in lowercase and split into words at anything but letters and digits, hold none of `cpf`, `cnpj`, `phone`, `phones`, `phonenumbers` and `faker`, nor the words `public records` in a row; and no path of its tree holds `cpf` or `cnpj`, in lowercase.
7. **Its size:** its files are the tree's blobs at the pinned commit, a link not counted, and number 3,400 to 6,000, both included; a truncated tree fails. For the three together: 10,200 files or more, none over 47% of them, and under 400,000,000 bytes unpacked, the sum of the files' sizes in the tree; past any of the three, the question goes back to the owner. The first two follow from the band of each, so they are checked, not expected to fail.
8. **The search:** for each topic of the kind, `topic:<topic> language:Python stars:>=1000 pushed:>=2025-11-23`, sorted by stars, the first 30; the topics' results merged, each repository once, sorted by stars (and by name, on a tie), and cut at 30. Each in that order is judged by points 1 to 7, by its metadata and the counts of its tree, until the first that passes; the record keeps the 30 and each verdict. None of the 30 passes: the question goes back to the owner (decision 30). The search's `language:Python` and `pushed:` narrow it; points 2 and 4 are judged again on each candidate, exactly.

### What it promises

- **`choose`**, from GitHub's API (a token from `GITHUB_TOKEN` when it is set, never printed nor written), writes the record, `docs/method/P1b/corpus-choice.json`: per kind, its topics, its queries, the time of the search, by the clock, the first 30 results with their stars, each verdict, and the chosen repository with its commit, the commit's date, its files, its data files, its unpacked bytes, its share of Python, its license and its license file; and the three together. It prints one line per kind and one for the three; it exits 0 only with one repository per kind and the three within point 7.
- **The verdicts**, the first point that fails, in this order: `point 1: of an earlier kind`; `point 4: under 1000 stars`; `point 5: its topics say it is data`; `point 6: it is about personal documents` (by the words); `point 4: no commit since 2025-11-23`; `point 7: its tree is truncated`; `point 7: <N> files`; `point 5: data files are 10% or more of its files`; `point 6: it is about personal documents` (by the paths); `point 2: Python is not over half its bytes`; `point 3: no MIT, BSD or Apache-2.0 license file`; or `passes`.
- **`download`** reads the record and, for each chosen repository, downloads its archive at the pinned commit through `fetch`, the function the `download` type uses, with one time limit for the whole download (900 s) and a size limit (400,000,000 bytes), into `~/portfolio-corpus/privacy-kit/archives/`; then extracts it into a folder of its own, with `tarfile`'s `filter="data"` and one more rule: every link, symbolic or hard, is skipped, and no extracted file keeps an execution bit. A member the filter refuses is skipped and counted. Before extracting, it sums the members' sizes, and over 400,000,000 bytes it refuses the archive. It writes the manifest, `evaluation/corpus.json`, a list with each repository's kind, address, commit, license, archive address, archive sha256 and bytes, files extracted, links skipped, members refused, the sha256 of its content (each file's path and sha256, in order) and the time of the download. It prints only counts, the repository's name and the archive's sha256: never a path or a value of the corpus.
- **`download`'s refusals:** a folder that is the machine folder, holds it or lies inside it (`~/.local/share/privacy-kit/`, where the blind reserve is): `the folder is by the blind reserve: refused`; a repository already extracted there: `<repository>: already in the folder`; an archive whose sha256 differs from the one the manifest already has: `<repository>: another file downloaded: its sha256 is <sha256>`; members over the limit: `<repository>: unpacks to over 400000000 bytes`; a download that fails: `<repository>: not downloaded: <the reason>`. Each exits 1.
- **`check`** recomputes each repository's content sha256 from the extracted folder and prints `corpus: <n> repositories; <N> files; all match` (`repository`, for one), or `<repository>: changed` and exits 1; an empty manifest fails: `no repository to check: an empty manifest is a failure`.
- **Nothing of the corpus runs:** it is only read, as bytes, by the check.

### What it protects against

A choice moved by its own results, since each reading is written before the search; a dump of data or a repository about Brazilian documents, whose hits would be the rules' own targets; a path or a link of an archive that leaves its folder, a device file, an executable file, an archive that unpacks to more than its limit; a scan of the corpus that passes through the reserve; the token in a record or an output; and a corpus that changed between its download and its measure.

### What stays out

- The measure on the corpus: P5.
- An archive downloaded again later: GitHub makes its archives on request, so whether an archive's sha256 holds over time is to be validated. The commit pins the content and the manifest's content sha256 pins what is scanned; the step that needs the corpus again (P5, if the folder is lost) says what it does with an archive of another sha256 and the same content.
- Printing any path, line or value of the corpus.

## The `download` type

`{"type": "download", "url": "https://...", "sha256": "<64 hexadecimal digits, in lowercase>"}`: the address downloaded now through `fetch`, with the same limits as a page (10,000,000 bytes, 60 seconds for the whole download), and its sha256 compared with the cited one. Its two failures, as decision 38's note asks: `not downloaded: <the reason>` (the network or the address: an HTTP code, the error's class, the limit of time or of size, or a scheme other than http or https); and `another file downloaded: its sha256 is <the new sha256>`, which the rule of that note follows. A sha256 that is not 64 hexadecimal digits in lowercase fails: `the sha256 is not 64 hexadecimal digits in lowercase`. The report's two K7 sources go in by this type.

## The cases, on the four axes

Before: `evaluation/reader.py` and `tools/corpus.py` do not exist, so `tests/test_reader.py` and `tests/test_corpus.py` fail at their import (an `ImportError` or a `ModuleNotFoundError`); the `download` cases of `tests/test_citations.py` give `FAIL (unknown type: download)`; the 120 tests of today pass, apart. After: the column below. The test's id is in brackets, or its function's name.

**The reader's load** (stand-ins written by each test into a temporary folder, with a `lib/` package of their own; no planted value):

| # | Axis | The case | After |
|---|---|---|---|
| L1 | happy | `test_load_reads_the_stand_in`: four cases, of the content, the path, a tag and a terms list | the stand-in's seed; the four ids in order; each value field a masked value; each expected result, literal, with the files by index |
| L2 | adversarial | `test_load_prints_nothing_and_writes_nothing_beside_it`: the stand-in prints to its output and its errors and writes a file into its working folder | nothing printed; the stand-in's folder and the repository's root hold the same files as before, with no `__pycache__` |
| L3 | adversarial | `test_load_imports_the_standard_library_before_the_generator`: the stand-in's folder holds a `json.py` that raises | it loads |
| L4 | negative | `test_load_says_how_the_generator_failed[raises]`: `build` raises a `ZeroDivisionError`; `[missing]`: no `reserve.py` | `ReaderError`: `the generator failed: ZeroDivisionError`; `the generator failed: ModuleNotFoundError` |
| L5 | negative | `test_load_refuses_repeated_ids` | `Invalid`: `the ids repeat` |
| L6 | edge | `test_load_runs_through_a_wrapper`: a wrapper script that marks that it ran and runs the rest | the mark, and the cases |
| L7 | edge | `test_load_past_its_time`: the limit lowered to 1 s, a stand-in that sleeps 3 | `ReaderError`: `the generator ran past its limit of 1 s` |

**The reader's check** (`test_validate_refuses`; a valid raw case of the content, `c`, changed in one field per case, so that each is refused for one reason only, and the shared messages mask no mutant; the message after `c: `):

| # | Axis | The case | After |
|---|---|---|---|
| V1 | negative | `[extra-key]`: one more key | `its keys are not the interface's` |
| V2 | negative | `[missing-key]`: no `terms` | `its keys are not the interface's` |
| V3 | negative | `[other-id]` | `its id is not its own` |
| V4 | negative | `[unknown-rule]` | `rule` |
| V5 | edge | `[near-miss-not-bool]`: `1` | `near_miss` |
| V6 | negative | `[data-as-text]` | `files[0]` |
| V7 | adversarial | `[path-into-git]` | `files[0].path` |
| V8 | adversarial | `[path-repeats-by-case]`: two paths equal ignoring case | `files: a path repeats` |
| V9 | negative | `[author-shape]`: no angle brackets | `author` |
| V10 | negative | `[tag-keys]`: no tagger | `tag` |
| V11 | edge | `[terms-comments-only]` | `terms` |
| V12 | negative | `[one-branch]` | `expected` |
| V13 | negative | `[review-unknown-path]` | `expected.with_word` |
| V14 | edge | `[empty-findings]` | `expected.without_word` |
| V15 | edge | `[types-unsorted]` | `expected.without_word.findings[0]` |
| V16 | negative | `[unknown-type]` | `expected.without_word.findings[0]` |
| V17 | edge | `[line-on-a-path]`: the place `path` with a line | `expected.without_word.findings[0]` |
| V18 | edge | `[line-zero]` | `expected.without_word.findings[0]` |
| V19 | edge | `[line-bool]`: `True` | `expected.without_word.findings[0]` |
| V20 | negative | `[path-of-no-file]` | `expected.without_word.findings[0]` |
| V21 | happy | `test_validate_accepts_each_place`: a valid case of each of the eight places | no refusal |

**The reader's form and comparison:**

| # | Axis | The case | After |
|---|---|---|---|
| F1 | happy | `test_normalize_masks_every_value`: a case whose fields hold marked strings | no marked string in the normalized case's `repr`; each field's kind, literal |
| F2 | edge | `test_outcome_follows_the_branch` | each branch its own literal OUTCOME; `neither` a `ValueError` |
| C1 | happy | `test_same[grouping]`: one finding with two types against two findings with one each, on one line | the same |
| C2 | negative | `[other-line]` | not the same |
| C3 | negative | `[a-type-missing]` | not the same |
| C4 | negative | `[other-outcome]`: a block against a review of the same file | not the same |
| C5 | edge | `[review-files]`: a review of file 0 against one of file 1 | not the same |
| C6 | negative | `[one-more-finding]` | not the same |

**The reader's commit** (each in a temporary folder; the bytes compared by `git cat-file`):

| # | Axis | The case | After |
|---|---|---|---|
| K1 | happy | `test_commit_keeps_the_message_verbatim`: two blank lines in a row and a space at a line's end, which Git's default cleanup changes | the commit's message, byte for byte |
| K2 | happy | `test_commit_keeps_the_tag_and_its_tagger`: a tag message like K1's, and a tagger other than the committer | the tag's message, byte for byte; the tagger's name and e-mail |
| K3 | happy | `test_commit_sets_the_author_and_the_committer`: two different identities | each where it belongs |
| K4 | edge | `test_commit_defaults`: no author, committer, message nor identities file | the default identity twice, the default message, and `.privacy-kit/identities` holding only the default identity |
| K5 | edge | `test_commit_never_adds_to_the_case_identities`: the case brings its own file | that file's bytes, unchanged |
| K6 | edge | `test_commit_keeps_the_bytes`: a file with CRLF and no final line break, in a subfolder | its bytes |
| K7 | adversarial | `test_commit_refuses_an_unsafe_path[absolute]`, `[up]`, `[into-git]`, `[into-git-capitals]`, `[empty-part]` | `Invalid` (`<id>: files[0].path`); nothing written outside the folder nor into `.git` |
| K8 | happy | `test_commit_writes_the_terms_outside_the_repository`: a terms list, and none | a path beside the folder, with the list's bytes; `None` |
| K9 | adversarial | `test_commit_ignores_the_caller_git[global-config]`: a global configuration with a hook path whose hook marks, a template with that hook and signing on; `[git-dir]`: `GIT_DIR` pointing at another repository | the commit, with no mark; the other repository untouched |
| K10 | happy | `test_commit_runs_planted_cases`: four cases of the planted set, of the content, the path, the message and a tag's message | each file's bytes, the message and the tag's message, as the case holds them |

**The corpus's choice** (a fake of GitHub's API served from 127.0.0.1, with its search, commits, trees, languages, blobs and archives; the trees built by the test):

| # | Axis | The case | After |
|---|---|---|---|
| S1 | happy | `test_choose_takes_the_first_that_passes_by_stars`: `zeta` (9,000 stars, 7,000 files), `beta` (5,000, passes), `alpha` (4,000, passes) | `beta`; `zeta`'s verdict `point 7: 7000 files`; `alpha` not judged |
| S2 | happy | `test_choose_merges_the_topics_of_a_kind`: the second topic's repository has more stars | it is judged first, and chosen |
| S3 | negative and edge | `test_choose_judges_each_point`, a candidate failing one point each: `[point-1-earlier-kind]`, `[point-2-half]` (exactly 50%), `[point-3-other-license]`, `[point-3-no-file]`, `[point-4-stars]` (999), `[point-4-old]` (2025-11-22), `[point-5-topic]`, `[point-5-tenth]` (exactly 10%), `[point-6-word]`, `[point-6-path]`, `[point-7-small]` (3,399), `[point-7-big]` (6,001), `[point-7-truncated]` | its verdict, literal, as listed above |
| S4 | edge | `test_choose_size_edges[3400]`, `[6000]` | `passes` |
| S5 | edge | `test_choose_counts_no_link_as_a_file`: 3,400 blobs, one a link | `point 7: 3399 files` |
| S6 | negative | `test_choose_stops_at_thirty`: only the 31st passes | exit 1; `agents: no repository passes in its first 30: back to the owner (decision 30)`; 30 results in the record |
| S7 | adversarial | `test_choose_never_writes_the_token` | the fake saw the token in its header; neither the record nor the output holds it |
| S8 | happy | `test_choose_record`: three kinds, each passing | the record's fields, literal; exit 0 |
| S9 | negative | `test_choose_three_over_400_mb` | exit 1; `all three: over 400000000 bytes unpacked: back to the owner` |
| S10 | negative | `test_choose_fails_on_an_api_error`: a 403 | exit 1; `the API refused: HTTP 403`; no record |

**The corpus's download and check** (archives built by the test, served by the fake):

| # | Axis | The case | After |
|---|---|---|---|
| D1 | happy | `test_download_extracts_and_writes_the_manifest`: three files, one in a subfolder | the three, with their bytes; the manifest's archive sha256 and content sha256, each computed apart by the test; `files: 3` |
| D2 | adversarial | `test_download_refuses_unsafe_members[up]` (`../`), `[absolute]`, `[link-out]`, `[link-in]`, `[hardlink]`, `[device]` | nothing written outside the folder; no link in it; the counts, literal; the regular file extracted |
| D3 | adversarial | `test_download_extracts_no_executable` | the file's mode with no execution bit |
| D4 | negative | `test_download_refuses_another_archive`: the manifest already holds another sha256 | exit 1; `another file downloaded`, with the new sha256; nothing extracted |
| D5 | edge | `test_download_past_its_size`: the limit lowered | exit 1; `not downloaded: over <N> bytes` |
| D6 | edge | `test_download_unpacks_under_its_cap`: the members' limit lowered | exit 1; `unpacks to over <N> bytes`; nothing extracted |
| D7 | adversarial | `test_download_refuses_a_folder_by_the_reserve[inside]`, `[above]` (the home folder) | exit 1; `the folder is by the blind reserve: refused` |
| D8 | negative | `test_download_refuses_a_repository_already_there` | exit 1; `already in the folder` |
| H1 | happy | `test_check_matches` | exit 0; `corpus: 1 repository; 3 files; all match` |
| H2 | negative | `test_check_finds_a_change`: one byte changed | exit 1; `<repository>: changed` |
| H3 | negative | `test_check_refuses_an_empty_manifest` | exit 1; `no repository to check: an empty manifest is a failure` |

**The `download` type** (`test_download`, on P1c's site; each sha256 computed by the test, apart, with `hashlib`):

| # | Axis | The case | After |
|---|---|---|---|
| W1 | happy | `[same]`: the PDF's bytes and their sha256 | `ok` |
| W2 | negative | `[other-file]`: 64 zeros | `FAIL (another file downloaded: its sha256 is <the PDF's>)` |
| W3 | negative | `[missing]`: a 404 | `FAIL (not downloaded: HTTP 404)` |
| W4 | negative | `[no-server]`: a port where nothing listens | `FAIL (not downloaded: URLError)` |
| W5 | edge | `test_download_past_its_time`: the slow page, the limit at 1 s | `FAIL (not downloaded: the download ran past its limit of 1 s)` |
| W6 | edge | `test_download_past_its_size`: the limit at 1,000 bytes | `FAIL (not downloaded: over 1000 bytes)` |
| W7 | adversarial | `test_download_refuses_other_schemes`: a `file:` address | `FAIL (not downloaded: only an http or https address)` |
| W8 | edge | `[capitals]`: the right sha256 in capitals; `[short]`: 63 digits | `FAIL (the sha256 is not 64 hexadecimal digits in lowercase)` |
| W9 | negative | `[empty]` | `FAIL (missing or empty field: sha256)` |

## The mutants, each with the case that kills it

**The reader (44):**

| Mutant | What it does | Killed by |
|---|---|---|
| `reader-stdlib-after-folder` | the stub puts the folder on its path before its imports | L3 |
| `reader-shows-the-generator` | the child's output is not captured | L2 |
| `reader-writes-bytecode` | no `-B` | L2 |
| `reader-cwd-is-folder` | the child works in the generator's folder | L2 |
| `reader-error-without-class` | the failure says only the exit code | L4 `[raises]` |
| `reader-repeated-ids-pass` | repeated ids are taken | L5 |
| `reader-ignores-wrapper` | the wrapper is dropped | L6 |
| `reader-no-time` | no time limit | L7 |
| `reader-keys-subset` | the interface's keys only need to be there | V1 |
| `reader-id-any` | any id | V3 |
| `reader-rule-any` | any rule | V4 |
| `reader-near-miss-any` | any `near_miss` | V5 |
| `reader-data-any` | any data | V6 |
| `reader-validate-skips-paths` | the check leaves the paths to `commit` | V7 |
| `reader-repeat-by-case` | repeats compared with case | V8 |
| `reader-identity-any` | any author | V9 |
| `reader-tag-any` | any tag | V10 |
| `reader-terms-comments-pass` | a list of comments is a list | V11 |
| `reader-one-branch-passes` | one branch is enough | V12 |
| `reader-review-any-path` | a review of any path | V13 |
| `reader-empty-findings-pass` | a block with no finding | V14 |
| `reader-unsorted-types` | the types need not be sorted | V15 |
| `reader-type-any` | any type | V16 |
| `reader-line-anywhere` | a line on any place | V17 |
| `reader-line-from-zero` | a line of 0 | V18 |
| `reader-line-bool` | a `bool` as a line | V19 |
| `reader-finding-path-any` | a finding's path need not be a file's | V20 |
| `reader-unmasked-data` | the data stays raw bytes | F1 |
| `reader-branch-fixed` | every branch gives `without_word` | F2 |
| `reader-same-by-findings` | the findings compared as written | C1 |
| `reader-same-ignores-outcome` | the outcome not compared | C4 |
| `reader-default-cleanup` | the commit with Git's default cleanup | K1 |
| `reader-tag-default-cleanup` | the tag with Git's default cleanup | K2 |
| `reader-tagger-is-committer` | the tag made by the committer | K2 |
| `reader-committer-is-author` | the committer set to the author | K3 |
| `reader-no-default-identities` | no identities file added | K4 |
| `reader-default-identities-always` | the default file written over the case's | K5 |
| `reader-autocrlf` | `core.autocrlf` on | K6 |
| `reader-path-leaves` | `..` allowed | K7 `[up]` |
| `reader-path-into-git` | `.git` allowed | K7 `[into-git]` |
| `reader-path-into-git-case` | only `.git` in lowercase refused | K7 `[into-git-capitals]` |
| `reader-terms-inside` | the terms file inside the folder | K8 |
| `reader-reads-global-config` | the global configuration read | K9 `[global-config]` |
| `reader-keeps-git-dir` | the caller's `GIT_*` kept | K9 `[git-dir]` |

**The corpus (28):**

| Mutant | What it does | Killed by |
|---|---|---|
| `corpus-by-name` | the candidates sorted by name | S1 |
| `corpus-one-topic` | only the kind's first topic searched | S2 |
| `corpus-any-kind` | no check of an earlier kind | S3 `[point-1-earlier-kind]` |
| `corpus-python-at-half` | half is enough | S3 `[point-2-half]` |
| `corpus-any-license` | any license file | S3 `[point-3-other-license]` |
| `corpus-stars-any` | no check of the stars | S3 `[point-4-stars]` |
| `corpus-any-date` | no check of the date | S3 `[point-4-old]` |
| `corpus-data-topic-passes` | the topic `dataset` passes | S3 `[point-5-topic]` |
| `corpus-data-at-tenth` | 10% passes | S3 `[point-5-tenth]` |
| `corpus-words-pass` | no check of the words | S3 `[point-6-word]` |
| `corpus-paths-pass` | no check of the paths | S3 `[point-6-path]` |
| `corpus-size-any` | no check of the size | S3 `[point-7-small]` |
| `corpus-truncated-passes` | a truncated tree is counted | S3 `[point-7-truncated]` |
| `corpus-band-open-below` | 3,400 fails | S4 `[3400]` |
| `corpus-band-open-above` | 6,000 fails | S4 `[6000]` |
| `corpus-links-are-files` | a link counts | S5 |
| `corpus-past-thirty` | no cut at 30 | S6 |
| `corpus-three-any-size` | no check of the three's bytes | S9 |
| `corpus-no-filter` | no extraction filter | D2 `[up]` |
| `corpus-links-extracted` | the links left to the filter | D2 `[link-in]` |
| `corpus-keeps-modes` | the modes kept | D3 |
| `corpus-other-archive-passes` | no comparison with the manifest | D4 |
| `corpus-no-unpack-cap` | no limit on the members | D6 |
| `corpus-by-the-reserve` | no check of the folder | D7 `[inside]` |
| `corpus-only-inside` | only a folder inside the machine folder refused | D7 `[above]` |
| `corpus-merges-into-old` | a repository already there extracted again | D8 |
| `corpus-check-ignores-change` | the check compares nothing | H2 |
| `corpus-check-empty-passes` | an empty manifest passes | H3 |

**The `download` type (3):**

| Mutant | What it does | Killed by |
|---|---|---|
| `download-any-sha` | the sha256 not compared | W2 |
| `download-sha-any-case` | the sha256's format not checked | W8 `[capitals]` |
| `download-failure-unnamed` | a failure to download without its `not downloaded:` | W3 |

The limits of time, of size and of the scheme are one rule, in `fetch`, for a page, a citation's download and the corpus's archive: their mutants stay P1c's `page-no-time`, `page-no-size` and `page-any-scheme`, killed by their own page cases, and W5, W6 and W7 check that the `download` type goes through that rule. If moving the loop into `fetch` changes the excerpt of a P1c mutant, the mutant changes with it, recorded in the report, and its case stays the same.

75 new mutants, 181 in all. Each kills at an assertion of its own case, checked by code as in P1c.

*Note of 10:53, by `date`, after the tests were written and before the red run's record: two changes to the reader's list, the count unchanged. `reader-same-ignores-outcome` is an equivalent mutant: a block's pairs are tuples and a review's are file indexes, and neither is ever empty, so the outcome's own comparison tells no case apart that the pairs do not; it goes out, and C4 stays a case that pins the behaviour. And the safe path's rule that no part is empty had no mutant: `reader-path-empty-part`, the rule switched off, killed by K7 `[empty-part]`. A part `.`, and a NUL, which the first design also refused, are left to the file system (a `.` names the same folder; Python refuses a NUL), so the rule is the three of K7: no empty part, no `..`, no `.git` in any case; an absolute path is refused by its empty first part. The tests compare each refusal as one string, the exception's class and its message, so that a wrong exception fails at the test's own assertion.*

## The size

Outside `docs/`, by `git diff --numstat`, lines added (decision 32), piece by piece and summed by script: `evaluation/reader.py`, 175 to 215; `tests/test_reader.py`, 240 to 300; `tools/corpus.py`, 185 to 235; `tests/test_corpus.py`, 220 to 280; `tools/citations.py`, 25 to 40; `tests/test_citations.py`, 25 to 35; `tools/mutants.json`, 140 to 160 (70 to 80 mutants, 2 lines each); `evaluation/corpus.json`, 30 to 45. In all, **1,040 to 1,310** (estimate); the ceiling, 1.5 times the top, 1,965. This passes the plan's 574 to 825 lines, with the 30 to 40 of the new type 604 to 865, by up to 445 lines at the top (51%), and the ceiling of 1,297. The plan's estimate came before the design, with no case listed, as P1c's did. The part that makes the commits (the reader's 50 to 60 lines, the tests' 80 to 95 and 13 mutants, 156 to 181 in all) could move to P4, the first step whose runner reads a commit: without it, 859 to 1,154 lines, with a ceiling of 1,731 (estimate, by script). It goes to the owner now, before the red run.

*Note of 10:43, by `date`, before the red run: the owner kept the whole design, 1,040 to 1,310 lines, with a ceiling of 1,965, and read decision 30's "one kind only" as this expectation does; and asked why the design passes the plan's top by 51%, answered by a script worked backwards from decision 32 (decision 40), and for the same check on P2 to P10 at the close.*

## The acceptance

The whole suite; `tools/none_check.py`; the proof (`tools/masked_proof.py`); the whole list of mutants, 181, each killed by its own case, and the kill's reason of the 75 new by code; `python tools/freeze.py --check`; `tools/check_tests.py` from `0431153`, with no test deleted or weakened; the size by `git diff --numstat`; a search that no file of the repository names the reserve's folder; `tools/corpus.py check` on the downloaded corpus; and the tool on this step's report: its citations in [P1b/citations.json](../P1b/citations.json), the two K7 sources by the `download` type included, all `ok`.

*Note of 11:32, by `date`, after the acceptance: S11, at the choice's first real run, which stopped at "the API refused: over 10000000 bytes", a large repository's tree past a page's size limit. Its case, `test_choose_reads_a_tree_past_a_page_size` (edge: a page's limit lowered to 1,000 bytes, a tree of 4,000 files; before, the API's refusal; after, `agents: owner/one at one-sha, 4000 files, MIT`), red first ([P1b/red-s11.txt](../P1b/red-s11.txt)), and its mutant `corpus-api-page-cap`: the API's calls take their own limit, `API_BYTES`, 100,000,000 bytes, so that a large tree is judged by point 7. With it: 77 cases, 76 new mutants, 182 in all. The size measured, 1,421 lines, passes this expectation's top of 1,310 by 111 and stays within its ceiling of 1,965 ([P1b/report.md](../P1b/report.md)). The 76 cases of this expectation's tables, counted by a script, run as 109 tests; the note of 10:43 and decision 40 said 108 cases, a number not taken from a script (decision 40, its note of 11:32).*

*Note of 11:45, by `date`, at the step's first commit, which the provisional hook refused: the cases of the corpus's download take the letter D, with the same numbers, since a label of that table matched a term of the owner's list; and the hook's other refusals, runs of 11 digits inside hashes, led to decision 41. `tools/corpus.py` names the token's variable `credential`, since the manual check reads an assignment to `token` as a password assignment; the acceptance runs again on the final tree.*

## What may go wrong, and the answer ready

- **No repository of a kind passes in its first 30, or the three pass 400,000,000 bytes:** the tool says so and exits 1; the record is kept; the question goes back to the owner (decisions 14 and 30), and the step stops before the download.
- **The API refuses** (a rate limit, a network failure): the tool writes no record; one more run, later; a second refusal stops the choice, and the owner hears it.
- **Before the download,** the owner hears what goes down, from where and of what size (the record's unpacked bytes; the archives' own size is known only after the download), and gives the ok.
- **A K7 source with another sha256:** decision 38's note: the new sha256 and its date go beside the old one in [the record of the facts](../facts-before-reserve.md); the 0b script reads the text of now; the step stops, and asks the owner, only if the example is not in it.
- **A K7 source not downloaded:** one more run, later; if it still fails, the report says so, and the citation stays failed, in view, for the owner at the close.
