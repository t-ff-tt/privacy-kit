# P12's report: the rules

*Written as the step goes, against [its expectation](../expectations/P12.md), number by number. No time typed (decision 110). P12, the third step of v1.1: its base is `4a6694b`. Each number cites [its outputs](notes-outputs.txt) by section, unless another record is named. Its acceptance is of the push's last commit, so its outputs, and the two reviews', come after this text.*

## The result

**The forms that v1.0.0 lets through and the expectation names block now, and no secret nor personal datum that v1.0.0 stops passes, but for the three forms that the owner accepted by name. The common reads that taught `--no-verify` pass.**

- **What blocks besides:** a typed password, or one behind a prefix, a parenthesis, three quotes, a backtick or an escaped quote; a URL whose host is a field, a variable or none; an address whose sign is an escape, or after a site with no slash; GitHub's stateless token; Meta's id of a WhatsApp user; and any value right after a written escape.
- **What passes besides:** a command, a variable or a template that holds no literal; the quote that ends a text right after a key; a URL of fields alone; an image's density and digest; a decorator in a diff; words after `sk-`.
- **By this step's own grammars, v1.0.0 beside the new rules:** 806,400 texts of an assignment, 219,996 lines with a literal inside a read, 63,360 URLs, 58,752 addresses and 29,172 texts after a written escape: nothing that v1.0.0 stops passes outside the classes that the owner accepted (47; and 40).

## Against the expectation, number by number

| What the expectation asks | What came out |
|---|---|
| its cases, each with its "After" | every one as written, but for two of PA14, which come out better (below) |
| the red run | 316 failures in ten sections, each by its `AssertionError`, and every "no red" row passes on the code before ([red.txt](red.txt)); ES13's function is new, so its two mutants prove it |
| the frozen sets | 66 cases more, 257, and 14 clean files more, 40, where it had about 67 and 15; the 191 cases and 26 files of before, byte by byte the same |
| the four tokens' marks | out, with no page of AWS's nor of OpenAI's that writes them (decision 174, its note) |
| what waits in `tests/test_counts.py` | nothing: its names left at the last rule's commit |
| the type checker | 20 errors out, in 56 lines, where it had 40 to 70 |
| the mutants | 276 new, where it named 179, and 58 of before moved; each dies at an assertion of its own case, by a quick judge of the notes; `tools/mutants.py --reasons` is the acceptance's |
| the older tests | none deleted; those it lists changed, and two more by the owner's word: RN1 of `test_p10b_pages.py` and VS8 of `test_p10_readme.py`, whose numbers and set gain the whole commit's line |
| HR1, the whole repository after each commit of a rule | clean after the URL's, the e-mail's and Meta's; one finding after the password's, the expectation's own example, now this repository's first exception (decision 181, its note); clean after the escape's and after the last: 228 commits and 1,944 files (42) |
| the size | 1,906 lines added outside `docs/`, against 1,594 to 1,724 foreseen and a ceiling of 2,586 (48): the expectation's count in the README 1; the version 4; the type checker 56; the sets 235; the shortcut and the times 127; the URL and the tokens 328; the e-mail 169; Meta's id 83; the password 591; the escape 236; the prefixes 76 |

Nothing of the order of a cut was used: at its second point the sum was 1,652, under 1,724.

## What came out otherwise

- **PA14, better than written:** a one-line `if` inside a text, or after a log's date, no longer alarms when its body's name is in small letters. With a capital it does, a line of [false-alarms.md](../../false-alarms.md).
- **A fourth exception of today stops being enough,** beside PA15, UR2 and EA7: a key inside the value of another, on an `if`'s line (decision 165, its note).
- **What an `sk-` name silences** is at most 1 key in 1,000,000 in each of nine common shapes (30), where the rehearsal had up to 24.
- **ES12** asks for two readings of 0.6 s under a limit of 1 s, where the expectation wrote 0.5 s: the same question, with room for a busy machine.
- **A whole `git commit`** took 1.076 s at its first measure, past its 1 s: macOS checks a new executable the first time it runs, and both hooks had just been written (28 and 29). The tool now runs each hook once before it times; a repository's first commit still takes about 1.1 s, and [how-it-was-measured.md](../../how-it-was-measured.md) says so.
- **A silent form that no list said,** a value right after a terminal's colour code, is a line of [not-caught.md](../../not-caught.md) alone (decision 181, its note).

## What the step caught in itself, before each commit

*None of these reached a commit but the last two, which the escape's commit mends.*

| What | How it showed |
|---|---|
| a one-line `if`, `elif`, `while`, `for`, `with`, `except`, `class` or `case` whose body starts with a capital read as a typed key: a new alarm, against the expectation's own design | the expectation read again, whole, at the owner's word; an outside reader found the same class at the same time |
| a literal in words with a key's name right before it, inside a command, as a JSON body given to `curl`, let through where v1.0.0 stops it | a mutant that lived, and the question of which line would kill it; this step's grammar had no such form, and with 55 more, 97, it shows none left |
| two common script lines, `<K>="$(grep '^<K>=' .env \| cut -d'=' -f2)"` and its sister with `awk`, stopped where v1.0.0 passes them | the same question, asked of the other side: 97 common lines that hold no secret, of which v1.0.0 stops 53 and the new rules 4 |
| 1 MiB of spaces after a sign, more than a square, past the 2 s | an older test, PF5's |
| a reader that asked for a bracket's place, and two conditions, that no case needed | mutants that lived: taken out |
| a key right after a text that ends in one, `{"msg": "set the <K>: ", "<K>": "..."}`, silent, as in v1.0.0 | an outside reader, after the password's commit |
| the expectation's own example, stopped by the rule it asks for | HR1 |

## The alarms in public code

Files with an alarm that v1.0.0 does not give, on the landed code (45 and 46). Each limit was written before any measure.

| Rule | On the five lots, 26,977 files | Its limit | On the typed code | Its limit |
|---|---|---|---|---|
| the password | 4 | 5 | code: 5 of 14,841, 0.34 in each 1,000; translations: 123 of 43,791, 2.81 in each 1,000 | 3 in each 1,000, each apart |
| the e-mail | 2, each a real address in a manual | 6, and 2 that are no address | 0 | 1 in each 1,000 |
| Meta's id | 0 | 1 | 0 | 1 |
| the URL | 0 | 1 | 0 | 2 |
| the tokens | 0 | 1 | 0 | 2 |
| the second reading, over every rule | 0 | 1 | 0 | 2 |

The typed lot's translations are near their limit, and all but one of the new findings there are one language's, the Serbian label of an API's key, whose text opens with an escaped quote: v1.0.0 read the value up to that quote. It is the translated label's false alarm, which [false-alarms.md](../../false-alarms.md) already says. No search went to review.

## The times

*On the owner's machine, at rest, by `tools/timing.py` (43), beside v1.0.0's (27).*

| Measure | v1.0.0 | now | limit |
|---|---|---|---|
| the commit mode, 10 files | 0.537 s | 0.615 s | 1 s |
| the commit mode, 1,000 files | 7.463 s | 7.857 s | 10 s |
| the trap, to review | 2.180 s | 2.198 s | 5 s |
| the slowest search of the own files | 0.311 s | 0.294 s | 2 s |
| a dense file, 17,000 findings | 0.687 s | 0.668 s | 10 s |
| a history of 1,000 commits | 48.856 s | 41.924 s | 60 s |
| the same, a co-author in each | 49.899 s | 51.953 s | 60 s |
| the pre-commit hook, 10 files | 0.563 s | 0.589 s | 1 s |
| a whole `git commit`, 10 files | 0.668 s | 0.699 s | 1 s |

**The co-author's history, the narrowest limit, after each commit of a rule,** by itself (41): v1.0.0's rules 49.899 s; after the URL and the tokens 52.5 s; after the e-mail 51.7 s; after Meta's id 52.6 s; after the password 55.3 s; after the escape 57.2 s. A single run varies by about 1 s. At 57.2 s the owner chose to ask for the tokens' prefixes before their expressions (decision 168, its note), one commit more than the expectation has, and the line above is the history after it. **1 MiB of each hostile text,** 48 of them (44): 0.22 to 0.98 s, 0.48 s in the middle, against v1.0.0's 0.23 to 0.56 s and 0.32 s in the middle (25); the lock of 1.5 s was not reached.

## The mutants that the expectation names and this code has no place for

Nineteen of the 179. Four fell with the tokens' marks and with two lines of the sets written another way: `planted-aws-any-digit`, `planted-openai-no-middle`, `clean-ignored-env-ends`, `clean-55-any-number`. The other fifteen name a part that is written otherwise here, and what proves it:

- `password-type-to-any-sign` and `password-type-is-a-key`: a type stands right before its sign by the expression itself; `password-type-any-name` and `password-body-key-lost`.
- `password-body-colon-off`: `password-body-off`, `password-body-past-a-colon` and one a word that opens a statement.
- `password-wrap-off`: `password-wrap-go-off` and `password-wrap-rust-off`. `password-backtick-anywhere-2`: `password-backtick-in-configuration`.
- `password-closing-quote-opens` and `password-apostrophe-opens`: `password-text-end-at-any-quote` and `password-given-at-a-closing-quote`.
- `password-code-value-consumed`: in code only a quoted value is read; `password-short-value-hides-a-key`. `password-line-each-key`: `password-line-walked-again`. `password-read-not-passed`: `password-passing-value-searched` and `password-passing-read-searched`.
- `url-user-ruby-off`: Ruby's `#{}` in a URL's user stays as in v1.0.0, a line of [not-caught.md](../../not-caught.md).
- `escaped-edge-no-bar` and `escaped-edge-any-bar`: the user starts where the escape before it ends, by one expression; `escaped-edge-no-break`, `escaped-edge-no-character` and `escaped-edge-no-link`. `diff-mark-plain-alone`: `diff-mark-once` and `diff-mark-any-user`. `escape-link-ends-at-its-own`: `escape-link-off` and `escape-link-past-ascii-off`.

## For the release's note

*P14's note copies these (decision 176).*

**An exception recorded under v1.0.0 stops being enough, in four forms:** a password with an escaped quote past its eighth character, whose excerpt is now whole; a URL whose user has a default, whose excerpt is now the password alone; a URL whose user is an address written with an escape, which gains the type `email`; and a line whose `if` asks for a key and whose body gives another key a command with a third key's own literal in it, whose excerpt is now the outer value.

**What starts to block:** what "What blocks besides" says above, each form with its case in [the expectation](../expectations/P12.md), PA1 to PA7, UR1 and UR3, ML1, EA1, EA5, TN1, MI1 to MI3 and MI6, ES1, ES2, ES4, ES5 and ES10; and a key right after a text that ends in one.

**What stops blocking:** [the list](what-stops-being-blocked.md), class by class.

## The mutants, commit by commit

*Each new one by its name in `tools/mutants.json`. The expectation gave the rehearsals' names, a part of their design each: one that no commit below brings has no place in the code written here, and the close says what proves that part.*

- **a type checker in the CI, over src/ alone (decision 178):** 2 new: `ci-types-out`, `types-with-no-annotation-out`; 11 of before whose line moved, each the same change on today's code: `commit-working-folder`, `commit-symlink-skipped`, `commit-size-read`, `commit-gitlink-read`, `key-span-no-body`, `identity-case-off`, `identity-trailer-any-line`, `identity-author-read-by-rules`, `message-missing-file`, `history-submodule-read`, `message-lines-at-cr`.
- **the planted and the clean sets frozen again, before any rule:** 7 new: `planted-shape-no-key`, `planted-password-a-word`, `planted-address-class-dropped`, `planted-app-token-no-jwt`, `planted-meta-no-country`, `clean-form-with-its-marks`, `clean-retina-name-plain`; 0 of before whose line moved, each the same change on today's code: none.
- **Git asked for a message's trailers only when a key is there, and two new times:** 4 new: `trailers-always-asked`, `trailers-key-in-its-case`, `timing-no-coauthor`, `timing-whole-commit-no-hooks`; 3 of before whose line moved, each the same change on today's code: `timing-hook-exit-ignored`, `identity-trailers-off`, `timing-history-limit-off`.
- **the URL's and the tokens' rules:** 53 new: `url-host-no-brace`, `url-host-no-placeholder`, `url-host-no-underscore`, `url-host-no-percent`, `url-host-no-variable`, `url-host-no-command`, `url-host-no-ruby`, `url-host-no-swift`, `url-host-no-socket`, `url-host-no-port`, `url-host-no-query`, `url-host-no-join`, `url-host-no-join-by-a-period`, `url-host-no-join-in-a-shell`, `url-host-any-end`, `url-last-at-any-host`, `url-user-field-split`, `url-user-read-twice`, `url-user-alone-any-host`, `url-user-default-passes`, `url-fields-off`, `url-fields-inside`, `url-fields-one`, `url-fields-no-position`, `url-fields-no-swift`, `url-fields-no-call`, `url-fields-no-php`, `url-fields-no-php-name`, `url-field-any-text`, `url-closed-with-no-host-counts`, `url-closed-anywhere`, `url-digest-off`, `url-name-off`, `url-name-passes-anywhere`, `url-field-drawn-passes`, `url-default-drawn-passes`, `url-default-passes`, `url-default-with-no-host`, `url-default-named`, `url-default-of-the-url`, `drawn-in-three`, `drawn-not-atomic`, `token-github-stateless-off`, `token-github-stateless-digits`, `token-github-stateless-any`, `token-github-stateless-cut`, `sk-name-off`, `sk-name-any-vendor`, `sk-name-inside`, `sk-name-no-digits`, `sk-name-any-number`, `sk-name-no-capitals`, `rules-name-twice`; 14 of before whose line moved, each the same change on today's code: `password-key-case`, `url-off`, `url-empty-user-off`, `url-empty-password-counts`, `url-markers-off`, `url-marker-inside`, `url-span-whole`, `keys-at-start`, `url-password-no-at`, `url-password-into-query`, `url-password-into-fragment`, `url-password-across-spaces`, `url-host-no-digit`, `url-host-no-bracket`.
- **the e-mail's rule:** 27 new: `email-user-any`, `email-user-no-variable`, `email-user-no-password`, `email-user-no-escaped-sign`, `retina-off`, `retina-any-image`, `retina-any-name`, `retina-no-fraction`, `retina-no-system`, `retina-case`, `escaped-link-off`, `escaped-json-off`, `escaped-json-once`, `escaped-html-off`, `escaped-edge-no-break`, `escaped-edge-no-character`, `escaped-edge-no-link`, `escaped-edge-plus`, `escaped-user-no-plus`, `escaped-twice`, `diff-mark-off`, `diff-mark-no-minus`, `diff-mark-once`, `diff-mark-any-user`, `git-escaped-off`, `ssh-link-colon-off`, `runner-escaped-sign-off`; 14 of before whose line moved, each the same change on today's code: `email-reserved-off`, `email-ssh-off`, `email-ssh-any-user`, `email-ssh-space`, `email-dotless`, `home-windows-names-off`, `email-url-user-past-authority`, `email-no-underscore`, `email-no-hyphen`, `email-no-plus`, `email-no-percent`, `email-user-no-digit`, `email-user-no-capital`, `windows-default-off`.
- **Meta's id of a WhatsApp user, a type of its own:** 11 new: `meta-off`, `meta-no-parent`, `meta-16`, `meta-14`, `meta-127`, `meta-no-cap`, `meta-any-country`, `meta-left-off`, `meta-right-off`, `meta-no-brazil`, `runner-meta-shape-off`; 0 of before whose line moved, each the same change on today's code: none.
- **the password assignment, designed again (decision 165):** 125 new: `password-type-colon-off`, `password-type-union-off`, `password-type-question-off`, `password-type-space-off`, `password-type-nested-off`, `password-type-slice-off`, `password-type-reference-off`, `password-type-go-off`, `password-type-sql-off`, `password-type-visual-basic-off`, `password-type-accessor-off`, `password-type-array-off`, `password-type-array-of-anything`, `password-type-in-configuration`, `password-type-any-name`, `password-type-a-constant`, `password-body-if-off`, `password-body-elif-off`, `password-body-while-off`, `password-body-for-off`, `password-body-with-off`, `password-body-except-off`, `password-body-class-off`, `password-body-case-off`, `password-body-a-capital-case-off`, `password-body-async-off`, `password-body-after-a-colon-off`, `password-body-off`, `password-body-mark-off`, `password-body-notebook-off`, `password-body-switch-off`, `password-body-nested-off`, `password-body-past-a-colon`, `password-body-brace`, `password-body-parameter`, `password-body-declared`, `password-body-after-a-bracket`, `password-body-any-length`, `password-body-key-lost`, `password-spaces-walked-twice`, `password-spaces-walked-twice-in-configuration`, `password-prefix-bytes-off`, `password-prefix-raw-off`, `password-prefix-text-off`, `password-prefix-n-off`, `password-prefix-l-off`, `password-prefix-at-off`, `password-prefix-dollar-off`, `password-prefix-hash-off`, `password-parenthesis-off`, `password-wrap-go-off`, `password-wrap-rust-off`, `password-three-quotes-off`, `password-backtick-off`, `password-backtick-go-off`, `password-backtick-anywhere`, `password-backtick-in-configuration`, `password-escape-once-off`, `password-escape-twice-off`, `password-escaped-key-off`, `password-closing-any`, `password-closing-last-backslash`, `password-escaped-quote-closes`, `password-field-off`, `password-field-backtick-off`, `password-field-any`, `password-typed-read-counts`, `password-line-walked-again`, `password-quotes-recounted`, `password-cut-off`, `password-cut-nested-off`, `password-cut-message-off`, `password-cut-template-off`, `password-unquoted-read-off`, `password-backtick-read-off`, `password-cut-backtick-off`, `password-open-command-off`, `password-open-command-any`, `password-read-end-break-off`, `password-space-first-passes`, `password-text-end-at-any-quote`, `password-text-end-any-words`, `password-text-end-counts`, `password-read-past-its-quote`, `password-read-end-any`, `password-program-any-word`, `password-backtick-in-a-comment`, `password-backtick-in-single-quotes`, `password-printed-passes`, `password-hashed-passes`, `password-printed-variable-counts`, `password-pair-passes`, `password-bearer-passes`, `password-drawn-in-a-command-passes`, `password-named-option-passes`, `password-named-variable-passes`, `password-given-colon-passes`, `password-given-tag-passes`, `password-given-comma-passes`, `password-given-argument-passes`, `password-given-at-a-closing-quote`, `password-given-placeholder-counts`, `password-given-file-counts`, `password-given-path-counts`, `password-given-in-a-text-passes`, `password-given-pattern-counts`, `password-given-outside-a-text-counts`, `password-given-glued-passes`, `password-passing-value-searched`, `password-passing-read-searched`, `password-open-read-passes`, `password-shell-default-passes`, `password-default-passes`, `password-or-passes`, `password-condition-passes`, `password-coalesce-passes`, `password-try-passes`, `password-lookup-passes`, `password-lookup-any-argument`, `password-typed-own-name-off`, `password-own-name-untyped`, `password-own-name-end-any-type`, `password-own-name-end-inside-a-word`, `password-second-key-hidden`, `password-raw-pattern-counts`; 9 of before whose line moved, each the same change on today's code: `password-key-case`, `password-key-whole-name`, `password-key-at-start`, `password-key-quotes-off`, `password-quoted-passes-off`, `password-angle-off`, `password-name-unbounded`, `password-span-whole`, `keys-at-start`.
- **the value right after a written escape:** 32 new: `password-short-value-hides-a-key`, `password-long-value-searched`, `escape-second-reading-off`, `escape-break-off`, `escape-tab-off`, `escape-carriage-return-off`, `escape-vertical-tab-off`, `escape-form-feed-off`, `escape-hex-off`, `escape-character-off`, `escape-link-off`, `escape-link-past-ascii-off`, `escape-gap-unit-separator`, `escape-gap-one-bar`, `escape-gap-no-white-space`, `escape-gap-a-space`, `escape-link-past-ascii-a-space`, `escape-letter-blanked`, `escape-link-letter-blanked`, `escape-user-folder-off`, `escape-user-folder-doubled-off`, `escape-user-folder-its-case`, `escape-hit-twice`, `escape-first-reading-dropped`, `escape-overlap-of-any-type`, `escape-place-not-moved`, `escape-line-end-not-counted`, `escape-header-left-out`, `escape-second-failure-passes`, `escape-map-a-hit`, `engine-limit-a-reading`, `email-user-blank-off`; 5 of before whose line moved, each the same change on today's code: `email-url-user-past-authority`, `email-user-any`, `email-user-no-variable`, `email-user-no-password`, `email-user-no-escaped-sign`.
- **the tokens' prefixes asked for first, for the history's time:** 15 new: `token-prefix-not-asked`, `token-prefix-ghp-left-out`, `token-prefix-gho-left-out`, `token-prefix-ghu-left-out`, `token-prefix-ghs-left-out`, `token-prefix-ghr-left-out`, `token-prefix-stateless-left-out`, `token-prefix-github-pat-left-out`, `token-prefix-sk-left-out`, `token-prefix-akia-left-out`, `token-prefix-asia-left-out`, `token-prefix-xoxb-left-out`, `token-prefix-xoxp-left-out`, `token-prefix-xapp-left-out`, `token-prefix-pat-left-out`; 13 of before whose line moved, each the same change on today's code: `token-github-off`, `token-github-pat-off`, `token-sk-off`, `token-aws-off`, `token-slack-off`, `token-xapp-off`, `token-hubspot-off`, `token-github-21`, `token-case-ignored`, `token-github-stateless-off`, `token-github-stateless-digits`, `token-github-stateless-any`, `token-github-stateless-cut`.
