# P12's report: the rules

*Written as the step goes, and closed at its end, against [its expectation](../expectations/P12.md), number by number. No time typed (decision 110).*

## The mutants, commit by commit

*Each new one by its name in `tools/mutants.json`. The expectation gave the rehearsals' names, a part of their design each: one that no commit below brings has no place in the code written here, and the close says what proves that part.*

- **a type checker in the CI, over src/ alone (decision 178):** 2 new: `ci-types-out`, `types-with-no-annotation-out`; 11 of before whose line moved, each the same change on today's code: `commit-working-folder`, `commit-symlink-skipped`, `commit-size-read`, `commit-gitlink-read`, `key-span-no-body`, `identity-case-off`, `identity-trailer-any-line`, `identity-author-read-by-rules`, `message-missing-file`, `history-submodule-read`, `message-lines-at-cr`.
- **the planted and the clean sets frozen again, before any rule:** 7 new: `planted-shape-no-key`, `planted-password-a-word`, `planted-address-class-dropped`, `planted-app-token-no-jwt`, `planted-meta-no-country`, `clean-form-with-its-marks`, `clean-retina-name-plain`; 0 of before whose line moved, each the same change on today's code: none.
- **Git asked for a message's trailers only when a key is there, and two new times:** 4 new: `trailers-always-asked`, `trailers-key-in-its-case`, `timing-no-coauthor`, `timing-whole-commit-no-hooks`; 3 of before whose line moved, each the same change on today's code: `timing-hook-exit-ignored`, `identity-trailers-off`, `timing-history-limit-off`.
