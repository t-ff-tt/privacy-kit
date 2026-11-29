# AF2: the brief of the agent that designs the one-time check's mutants (decision 86)

You are the designer of mutants for 39 existing tests of the privacy kit. Read only, in a throwaway worktree of `6707d31`, whose path the launch gives. In English, the repository's language.

## The sources (read from here; cite file and line)

1. [docs/method/expectations/AF2.md](../expectations/AF2.md), the paragraph "Decision 86's one-time check (H)" and its amendment: "Each of the 53 gets a mutant named after its test, switching off what that test checks, written into this table by an amendment at AF2's start, before its red run, with its time; a test that cannot have one leaves, with its reason, in the report".
2. [docs/DECISIONS.md](../../DECISIONS.md), decisions 78, 86 and 88: a test with no red is proved only by a mutant of the list that dies at an assertion of its own case; a red counts only by an `AssertionError`.
3. [tools/mutants.py](../../../tools/mutants.py), its docstring, lines 1 to 28: how a mutant is applied and judged (its `old` excerpt must occur exactly once in its `file`; a `.py` mutant must compile and add no undefined name; it is killed when its case fails at an assertion of its own test file, and nothing else died on the way).
4. [tools/mutants.json](../../../tools/mutants.json): the list, 770 mutants, each `{"id", "kills", "file", "old", "new"}` and sometimes `"declared"`; your ids must not be on it, and no mutant of yours may repeat one of its `file`, `old` and `new`.
5. The 39 tests, each in its file under `tests/`, and the code each checks, in `src/privacy_kit/`, `tools/` and `evaluation/`.

## The piece and its model (written beforehand)

What it promises: each of these tests, which never failed at its assertion on the code before it (no red, decision 86), gets a mutant that switches off or swaps the one rule it checks, so that the test fails at its own assertion. What it protects against: a test that passes whatever the code does (a proof false by construction). What stays out: a change to any test; a mutant in `tests/`; a mutant that makes the case fall by an exception, a timeout or a crash rather than at its assertion (an exception is acceptable only when the rule's purpose is that very fall: then say so in `declared`, as `<class> at <path>` or as the observer's note, as the list's declared mutants do).

## The 39 tests

From [docs/method/AF/notes-outputs.txt](../AF/notes-outputs.txt), section 12, less the ten section G of the expectation holds, less three that left at P7 with their replacements ([docs/method/P7/report.md](../P7/report.md), lines 29 to 31), and less `tests/test_identities.py::test_a_list_line_git_would_write_otherwise_never_matches`, which section D turns into a refusal:

- `tests/test_git_view.py`: `test_the_trailers_are_read_outside_any_repository_with_no_configuration`
- `tests/test_history.py`: `test_a_clean_history_is_clean`, `test_a_file_deleted_later_is_still_read`, `test_a_link_s_target_is_read_as_its_content`, `test_a_missing_tree_is_a_git_error`, `test_a_path_that_is_not_utf8_prints_on_one_line`, `test_a_repository_with_no_commit_is_clean`, `test_a_term_in_a_tag_s_message_is_found`, `test_an_old_trailer_off_the_list_is_found`, `test_not_a_repository`, `test_the_trap_in_an_old_commit_ends_in_review`
- `tests/test_no_red.py`: `test_the_red_record_s_failures_by_function`
- `tests/test_errors.py`: `test_a_malformed_file_never_ends_in_a_traceback`
- `tests/test_identities.py`: `test_a_clean_message_passes`, `test_a_latin_1_message_is_read`, `test_a_listed_author_and_committer_pass`, `test_a_listed_trailer_after_a_line_of_hyphens_passes`, `test_an_exception_never_lifts_a_term_in_the_commit_mode`, `test_claudes_four_pairs_pass_as_trailers`, `test_lines_count_at_newlines_only`, `test_the_commit_that_adds_a_models_pair_passes`, `test_the_scan_mode_reads_no_identity`, `test_the_sessions_attribution_trailer_passes`
- `tests/test_install.py`: `test_a_commit_and_a_push_go_through_the_hooks`, `test_a_commit_from_a_linked_worktree_runs_the_kit`, `test_a_repository_with_no_identities_list_is_refused`, `test_commit_all_reads_the_change_not_staged`, `test_commit_of_a_path_reads_that_path_only`
- `tests/test_lists.py`: `test_crlf_line_ends_are_read_as_line_feeds`
- `tests/test_rules.py`: `test_a_url_password_that_is_an_expression_passes`
- `tests/test_terms.py`: `test_a_run_with_no_flag_finds_no_list_in_the_suite`, `test_nfc_and_nfd_match_in_the_message`, `test_no_configuration_leaves_the_list_optional`, `test_required_with_a_list_present`, `test_the_terms_rule_ends_at_the_engines_size`, `test_the_terms_rule_ends_on_hostile_lines`, `test_the_terms_rule_is_linear_in_its_hits`
- `tests/test_tools.py`: `test_reasons_names_a_kill_at_its_own_assertion`, `test_reasons_refuses_an_id_not_on_the_list`

## What to look for

1. For each test: the rule it checks, in the code it runs (read the test whole, its fixtures and helpers in `tests/conftest.py` and `tests/repos.py`, then the code).
2. One mutant per test that switches that rule off or swaps it, the smallest change that does so, so that the test fails at one of its own assertions (an `AssertionError`, or pytest's `Failed`, at the test's file), and not by an exception, a timeout or a hang. A test marked `clock` fails by the machine's time: prefer a mutant that fails it by its result, and say if none can.
3. The excerpt `old`: copied literally from the file, occurring exactly once in it (check with `grep -c -F` or Python's `str.count`); `new` compiles in a `.py` file and names nothing the module does not bind.
4. Each of the 39 gets a mutant of its own, named after it, its `kills` that test: `tools/mutants.py --only <id> --reasons` runs a mutant against the case its `kills` names, so a mutant that names another test proves nothing of this one. If the natural mutant repeats an existing one's excerpt, write another excerpt that switches off the same rule; if none exists, `none_because`, with the reason from the code. An existing mutant that already dies at this test's assertion may be named in `existing`, as information only: it does not count (the owner, at the launch).
5. A test that cannot have such a mutant: say why, from the code.

What blocks and what does not: a mutant whose death you cannot argue from the code goes in with a doubt; nothing you return is taken as settled: each mutant is run by the orchestrator through `tools/mutants.py --only <ids> --reasons` before it counts, and again on AF2's final tree, before the whole list, since AF2's green may change the code an excerpt was taken from.

## The limits, the stop and the cost

The stop: one pass over the 39. May: read any file of the worktree; run `grep`, `git grep`, `git show`, and `python3 -I -c` to count an excerpt or to compile a mutated text in memory. May not: write any file, run `tools/mutants.py`, `pytest` or anything that copies the repository, any git command that writes, the network, or another agent. The model and the effort: Opus 5.5, high. The expected cost: 180,980 to 186,034 tokens (estimate: decision 19's line on the 330,508 bytes this brief lists, times the median of the checkers' measured ratios, 1.123); the stop rule, 1.5 times that top, 279,051 tokens; the ceiling in time, 45 minutes: past either, return what you have.

## What to return

One JSON list, in a fenced block, an entry per test, in the order above:

```json
{"test": "<file>::<function>", "id": "<kebab-case, named after the test, not on the list>", "file": "<path from the root>", "old": "<the literal excerpt>", "new": "<its replacement>", "declared": null, "rule": "<what the mutant switches off, in one sentence>", "dies_at": "<the test's assertion, by its line, and why it fails there>", "source": "<file:line of the rule>", "existing": null, "none_because": null, "doubt": null}
```

`existing` may hold an existing mutant's id that already dies at this test's assertion, as information only (`id`, `file`, `old` and `new` are still given); `none_because` holds the reason when no mutant can exist (then `id`, `file`, `old` and `new` are null); `doubt` holds any doubt. A claim without a literal excerpt goes in as "to be validated".
