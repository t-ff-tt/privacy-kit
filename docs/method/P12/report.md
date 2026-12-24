# P12's report: the rules

*Written as the step goes, and closed at its end, against [its expectation](../expectations/P12.md), number by number. No time typed (decision 110).*

## The mutants, commit by commit

*Each new one by its name in `tools/mutants.json`. The expectation gave the rehearsals' names, a part of their design each: one that no commit below brings has no place in the code written here, and the close says what proves that part.*

- **a type checker in the CI, over src/ alone (decision 178):** 2 new: `ci-types-out`, `types-with-no-annotation-out`; 11 of before whose line moved, each the same change on today's code: `commit-working-folder`, `commit-symlink-skipped`, `commit-size-read`, `commit-gitlink-read`, `key-span-no-body`, `identity-case-off`, `identity-trailer-any-line`, `identity-author-read-by-rules`, `message-missing-file`, `history-submodule-read`, `message-lines-at-cr`.
