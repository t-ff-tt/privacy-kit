# Glossary

*The chosen term and the synonyms to avoid ([AGENTS.md](../AGENTS.md), section 5). A new term goes in right away. The method's terms are the ones of `AGENTS.md`, the English version of the method guide.*

## The method

| Term | What it is | Avoid |
|---|---|---|
| owner | you, the project owner: the person who decides | client, user |
| orchestrator | the main session, which runs the agents and talks to the owner | lead (a sales lead is something else), main agent |
| author | the agent that makes a change in its own worktree and delivers the patch, the expectation, the red run, the acceptance and the report (4.3) | owner (that is the person) |
| reviewer | the agent that applies the author's patch in another worktree and reviews it blind (4.3) | auditor |
| skeptic | the agent that checks each claim of a delivery against the literal excerpt of its source (4.4) | critic, validator |
| checker | an agent that checks without being the skeptic or the reviewer: the single one for a session's small changes, at the end (4.4), or the read-only one of the pre-flight (4.5) | reviewer (that is the role in 4.3) |
| pre-flight | the read-only check, before a long run (30 min or more) or a workflow with a ceiling of 1 h of agent time or more, of where the round could stop for the wrong reason, come out inconclusive or be false by construction (4.5) | dry run (that is a run without effects) |
| pre-mortem | imagining that a step that depends on several pieces, or that is expensive to redo, has already gone wrong, and writing the ready answers before it (4.5) | risk review |
| rehearsal merge | a merge done first in a throwaway worktree, so that the conflicts and the suite show up there, and not in the real one (4.5) | test merge (the suite is something else) |
| piece | anything delivered with a promise: a module, a document, a page | component (only code), artifact |
| threat model | what a piece promises, what it protects against and what stays out of it, written before and quoted in every brief | scope (narrower) |
| round | one pass of work by one or more agents, with a stopping point, an expected cost and a ceiling | iteration, loop |
| run | one execution of something long: an evaluation, whose numbers go to the README, or a long job (4.5, 9) | round (that is a pass of work) |
| step | a unit of the plan, closed by one commit | phase, task |
| expectation | the record written before the code of a step: what changes and why, the cases on the four axes with their results before and after, the mutants and the predicted size (3.1) | spec, test plan |
| red run | the new tests run on the code before the change, failing for the right reason, with the output kept (3.2) | failing build |
| mutant | a rule switched off or swapped on purpose; a test has to fail with it (3.4) | fault injection |
| brief | what an agent receives: the sources, the piece and its model, what to look for, the limits and what to return (4.2) | prompt, ticket |
| finding | a claim of a skeptic or a reviewer, with the literal excerpt of its source | issue, comment |
| to be validated | the marker of a claim without a literal excerpt, or not checked yet | unverified, TBD |
| edit by script | a change to a text applied by a script: each starting excerpt checked to occur once, against the starting text's sha256 (4.4) | manual edit |
| status | `docs/STATUS.md`: where we are, the next step and what is waiting for the owner | state, progress |
| start page | `docs/START-HERE.md`: one screen to start a session | index, landing page |
| close of a session | the end of a session, by the list in 11.6: the records, the final check, the start page and the status, the next session's prompt | wrap-up |

## The kit

| Term | What it is | Avoid |
|---|---|---|
| gate | the kit's pre-commit check, which blocks secrets and personal data; it is never bypassed | filter, scanner, hook (in running text) |
| hook | the Git pre-commit hook that runs the gate, installed by `kit install` | (only in this sense) |
| author e-mail check | the check of each commit's author e-mail against an allowlist | identity check |
| allowlist | the list of author e-mails the gate accepts | whitelist |
| planted data | the secrets and personal data placed on purpose in the evaluation files, generated at test time and never stored | fake data (it looks real) |
| false alarm | a clean file that the gate blocks | false positive (only in the metrics table) |
| review | the gate's third outcome, besides blocking and passing: a file it could not read in time; it never passes | skipped, undetermined |
| trap file | a file built to stall the search; it has to end in review within the timeout | ReDoS file |
| baseline scanner | the open-source secret scanner the kit is measured against, on the same planted set | competitor |
| private terms list | the owner's terms that must never reach a repository, read from a file outside every repository | blocklist |
| reserve | the part of the evaluation set written blind, before the rules, and frozen by its sha256; it keeps the type, the place and the seed of each case, never the value | test set (the suite is something else), holdout |
| seed | the number that makes the generator produce the same planted values every time | — |
