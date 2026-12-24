# Architecture: the choices

*The [README](../README.md#architecture) shows the hooks and the pieces, drawn from the code. This page holds the choices behind them, each with what was discarded (decision 154). The life of a commit and of a push, the failures, the trust and the use in a team come at the end of v1.1, after its rules change (decision 177).*

## The choices, and what was discarded

Each decision is cited by its number; each lives in [docs/DECISIONS.md](DECISIONS.md), with its why and when it is closed.

- **Three native Git hooks, at the commit and at the push** (decision 7): the pre-commit does not see the message, which only the commit-msg sees, and only the pre-push sees everything that leaves the machine. Discarded: one pre-commit hook alone, and the pre-commit framework, one dependency more.
- **The standard library alone at run time** (decision 6): each dependency of a hook that runs on every commit is one more thing to check and to explain. Discarded: mutmut and the pre-commit framework as dependencies.
- **Only what can be real** (decision 10): each rule blocks a valid check digit, a valid area code, a domain that is not reserved, so that invented data, invalid by construction, needs no exception. Discarded: a context word required from the start, which would miss a bare CPF in a CSV column; the ten bare digits of a landline, too close to ids and to dates in seconds.
- **The bare digits with no context word** (decisions 14 and 56): the public corpus's measure, its limit said before it ran, was to pick the branch that asks for a context word past 1 alarm per 1,000 files; it stayed under that limit ([the corpus](how-it-was-measured.md#a-public-corpus)), so that branch is not the one shipped.
- **A blind reserve as the main measure** (decision 16): if the cases came from the code author's own generator, their shape would come from the same head as the detector. Discarded: the earlier attempt's reserve, archived unread, since it had no generator and measured a promise that has changed (decision 17).
- **gitleaks as the baseline** (decision 15): MIT, like the kit, its version pinned by its binary's checksums. Discarded: trufflehog, which verifies a secret with its vendor unless told not to, and so would send the planted values out (the plan's check of 2026-11-21: [the plan's interview](method/plan-interview.md), Q18).
