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
| a step's size | the lines added outside `docs/`, by `git diff --numstat`, tests included, as P0's was counted (decision 32) | lines of code (for this count) |
| the test that cannot fail | a test that would pass with every imported function returning `None` ([AGENTS.md](../AGENTS.md), 3.4); `tools/none_check.py` finds it, in each step's acceptance and in the CI | weak test |
| expectation | the record written before the code of a step: what changes and why, the cases on the four axes with their results before and after, the mutants and the predicted size (3.1) | spec, test plan |
| red run | the new tests run on the code before the change, failing for the right reason, with the output kept (3.2) | failing build |
| mutant | a rule switched off or swapped on purpose; a test has to fail with it (3.4) | fault injection |
| unmutated run | a mutant's case run alone, with no mutant, in an observed copy of the still tree, once a run of `tools/mutants.py` (its `unmutated()`): a death counts only when the case passes there, and a note or a failure line it gives there does not count against the mutant (AF2's item 12); P9 renamed the code's names and comments that said baseline in this sense (its expectation's C; the constant is now `UNMUTATED_RUNS`), and the word stays only in gitleaks' sense and in the corpus's secrets baseline (C-13) | baseline (that is gitleaks: the baseline scanner) |
| brief | what an agent receives: the sources, the piece and its model, what to look for, the limits and what to return (4.2) | prompt, ticket |
| finding | a claim of a skeptic or a reviewer, with the literal excerpt of its source | issue, comment |
| to be validated | the marker of a claim without a literal excerpt, or not checked yet | unverified, TBD |
| citation | what a claim points to as its source, of one of five types: a line of the repository, an outside page, a downloaded file by its sha256 (decision 38), a data record or a calculated number (4.7) | reference, quote |
| check of citations | `tools/citations.py`: each citation checked by its type, where an empty result fails (4.7; decision 31) | link check, citation lint |
| edit by script | a change to a text applied by a script: each starting excerpt checked to occur once, against the starting text's sha256 (4.4) | manual edit |
| status | `docs/STATUS.md`: where we are, the next step and what is waiting for the owner | state, progress |
| start page | `docs/START-HERE.md`: one screen to start a session | index, landing page |
| close of a session | the end of a session, by the list in 11.6: the records, the final check, the start page and the status, the next session's prompt | wrap-up |

## The kit

| Term | What it is | Avoid |
|---|---|---|
| gate | the kit's check, which blocks secrets and personal data; it is never bypassed | filter, scanner, hook (in running text) |
| hook | one of the three Git hooks that run the gate (pre-commit, commit-msg and pre-push), installed by `kit install` | (only in this sense) |
| provisional hook | the `commit-msg` hook, outside the repository, that runs the manual leak check on the index and the message (decision 29); from P3, a configured hook beside the kit's hooks, until P6 (decision 49); never called the hook alone | temporary gate |
| configured hook | a hook set in the repository's Git configuration (`hook.<name>.event` and `hook.<name>.command`), which Git runs besides the hooks folder's one (decision 49) | extra hook, chained hook |
| "not yet" mark | a hook's line, fixed in the code per hook, that says the hook checks nothing yet and why, and lets the commit or the push pass; it leaves with the step that brings its mode, never taken from an empty list of rules (decision 50) | stub, placeholder hook |
| pin script | the session notes' script, the only one that makes or updates the pinned installation, whose destination is its only constant (decision 48) | installer (that is `kit install`) |
| mode | what the gate reads and when: commit (the pre-commit), message (the commit-msg), push (the pre-push) and whole repository (the tree and the history, before publishing and in the CI) ([PLAN.md](PLAN.md), 2.6) | scan type |
| identity check | the check of the pair of name and e-mail of each commit's author and committer, of each annotated tag's tagger and of each identity trailer, against the identities list | author e-mail check (narrower; the earlier term) |
| identities list | `.privacy-kit/identities`: the exact `Name <e-mail>` pairs that the identity check accepts, one per line | allowlist (it reads as the exceptions list), whitelist |
| effective identity | the author and the committer that Git is about to write, as `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT` give them | configured identity (it may differ) |
| identity trailer | a `Signed-off-by:` or `Co-authored-by:` line at the end of a commit message | footer, signature |
| exceptions list | `.privacy-kit/exceptions.json`: the narrow ways out of a false alarm or of a file in review, each with its path, type, the sha256 of one excerpt (or of the whole file) and its reason; never for a private term | ignore list, allowlist |
| planted data | the secrets and personal data placed on purpose in the evaluation files, generated at test time and never stored | fake data (it looks real) |
| masked value | the type that carries each planted value in the tests: it does not inherit from `str`, and gives the value only through one explicit method | redacted string |
| clean set | the synthetic files that must not alarm, generated by code from a seed and frozen before any detector | negative set |
| canary's line | the line with a fabricated token that gitleaks' side writes after a file's own bytes and a line of one sign: a finding on it shows that gitleaks read that file, in the same run that judges it, and is never the case's (P11) | probe (P8's second run, which it replaced) |
| measured record | `evaluation/measured.sha256`: the sha256 of each file of the kit, the runner and the reader whose measures the README gives, taken at the tag v1.0.0; a later one reads the version's own line as v1.0.0's, so that a version's number alone is no other kit; the README of a later version is refused while its files differ from it (P11) | freeze file (that is `evaluation/frozen.sha256`, the planted and the clean sets') |
| planted set | the planted generator's cases, in the blind reserve's interface, every value in a masked value, generated at test time from a seed and frozen before any detector | test cases (the suite's cases are something else) |
| trap | a value in the clean set that must pass by a line of [PLAN.md](PLAN.md), 2.2, such as a timestamp of 14 digits with a valid CNPJ check digit; a hit on one is a defect | negative example |
| false alarm | a hit of the gate on something that is neither a secret nor a personal datum: on the synthetic clean set, every hit is one by construction; in a repository, the person who looks at the hit knows | false positive (only in the metrics table) |
| public corpus | three public Python repositories, pinned by commit and only read, on which the gate's alarms are counted per 1,000 files | real data (it is public code) |
| public batch | public code or text already on the machine, apart from the public corpus, on which the kit before a change and the kit after it run side by side, so that the alarms that come and those that go are counted, by file and by type, against a limit written before; counts only, never a value (decisions 164, 166 and 172) | corpus (that one runs once more, at P14), sample |
| corpus folder | `~/portfolio-corpus/privacy-kit/`, outside the machine folder: the corpus's archives and one folder per repository, extracted with no link, no path that leaves it and no execution bit (decision 39) | corpus cache |
| corpus's manifest | `evaluation/corpus.json`: each repository of the corpus with its commit, its license, its archive's sha256 and its content's sha256, written by `tools/corpus.py download` | lock file |
| reserve's reader | `evaluation/reader.py`: it loads a generator of the blind reserve's interface in a child process, checks each case against that interface, turns it into the planted set's form and makes its commit and tag; tested only on stand-ins until P9 | loader, adapter |
| stand-in | a generator of the reserve's interface that a test writes, holding no planted value, on which the reserve's reader is tested | mock reserve, fake reserve |
| alarm | a hit of the gate on the public corpus, where nobody looks at the value, so that a real person's datum and a false alarm count together | false alarm (there, it may not be false) |
| context word | a word near bare digits, such as "cpf" or "tel", that the gate requires only if the alarm limit is passed ([PLAN.md](PLAN.md), 2.2) | keyword |
| branch | one of the two versions of the rules of bare digits, without the context word and with it; P5 picks the one that holds, by the alarm count on the public corpus, and the choice freezes before P9 | variant, mode (the gate's modes are something else) |
| near miss | a case one detail from a rule's edge, on either side, with its expected result: an address at example.com.br, which blocks, next to one at example.com, which passes | edge case (the method's axis is wider) |
| own name (of a shell's variable) | a key's word that ends the name of a variable between braces, as in `${DB_PASSWORD:-app}`: the variable is read whole, and its default counts alone ([PLAN.md](PLAN.md), 2.2; decision 190) | inner key |
| value's place (of a template) | where a text inside a template's expression, `{{ }}` or `${{ }}`, is the value itself: standing by itself, as an alternative, or given to a function that gives it back; there it counts as a literal ([PLAN.md](PLAN.md), 2.2; decision 189) | default (that is one of them) |
| second reading | the lines of a text that hold a written escape, as `\n` in JSON or `%20` in a link, read again by every rule with each escape in blanks; its hits are joined to the first reading's, which all stand ([PLAN.md](PLAN.md), 2.2; decisions 167 and 168) | second pass, unescaping |
| review | the gate's third outcome, besides blocking and passing: a file it could not read in time, too big, binary, unreadable or in conflict, or one that it read and that stands for more than a search sees, a PDF or a Git LFS pointer (P13b) (and, until P2, one whose bytes are not valid UTF-8); it blocks, with the exit code 3, and a finding wins over it | skipped, undetermined |
| trap file | a file built to stall the search; it has to end in review within 5 s | ReDoS file |
| baseline scanner | gitleaks, the open-source secret scanner the kit is measured against, on the same sets | competitor |
| private terms list | the owner's terms that must never reach a repository, read from a file outside every repository, matched as a substring ignoring case and accents, and, from P13c, written another common way too (decision 186) | blocklist |
| gap (of a private term) | what the rule takes for a term's space: a run of blanks, one line's break with a comment's or a quotation's mark after it, a link's `+`, one `_` or one `-` ([PLAN.md](PLAN.md), 2.5; decisions 186 and 189) | separator |
| put whole | said of a character that a text writes by an escape, by its bytes or by an entity: in the terms' own second reading it stands at the start of its signs, whose places stay (decision 186) | decoded, unescaped |
| blind reserve | the evaluation cases and their generator, written before any code by an agent that never sees the code, frozen by sha256, kept outside the repository until its one run, and in [reserve/](../reserve/) since | reserve 2 (the interview's working name), test set, holdout |
| earlier reserve | the reserve of the attempt of 2026-11-17, archived there, unread and uncopied | reserve 1 |
| divergence | a case of the blind reserve where the kit's outcome differs from the expected result; the owner writes its reason | failure, miss |
| after seeing the reserve | the mark on any run of the blind reserve made after its divergences were looked at | rerun |
| freeze | recording a set of files' sha256, with a test that fails if they change; the generators freeze in P1, the blind reserve in R and the code in P9 | lock, snapshot |
| machine folder | `~/.local/share/privacy-kit/`, outside every repository: the provisional hook's source and test, and the blind reserve; the pinned installation, the baseline's binary, the public corpus and the session notes live outside it, so that nothing of theirs passes through the reserve (decisions 37, 39 and 48) | cache |
| tools folder | `~/portfolio-tools/privacy-kit/`, outside the machine folder, on this machine only: the pinned installation, `venv/`, with its pinned commit's sha beside it, and the baseline's binary, `gitleaks/` (decision 48) | install folder |
| pinned installation | the kit installed from a fixed commit, not editable, which the hooks run by the path of its Python; the kit has no default folder for it, and on this machine it is in the tools folder (decision 48) | global install |
| scaffolding | what serves the making and not the product: the internal tools, the guards and the rounds of fixes; what the owner may cut, never the checking of what the kit promises (decision 46) | overhead |
| seed | the number that makes a generator produce the same values every time | — |
| doubt | a question about a rule that the blind reserve's agent returned, in words, with no value and no example; each is a line of [PLAN.md](PLAN.md), 4.4, answered in its step | issue |
| hit | what a detector returns: where in a text, and of which type; the hits on one line of one place make one finding | match |
| finding (of the gate) | what the gate reports: a place, the path as shown, a line and the set of its types, never the value ([PLAN.md](PLAN.md), 2.4); the method's "finding" is a skeptic's or a reviewer's claim | alert, match |
| place | where a finding is: a file's content or its path, and, from their steps, the message, a trailer, an identity and a tag's message | location |
| test detector | the detector that lives only in the tests, of a test type that holds no real data; it proves the chain end to end and never goes into the kit (decision 24) | fake rule, dummy |
| control run | the masked value's proof's run with the value as a plain `str`, whose output must carry it, so that the proof can see a leak | baseline run |
| re-freeze | a recorded step that changes a frozen generator before the detector it would favour, with its why, the old cases shown to build the same bytes, and the new freeze file's sha256 (decision 14, its notes) | refreeze, regenerate |
| documentation marker | a value that documentation writes in a secret's place, which passes: for a password or a URL's password, the whole value is a run of x's, `changeme`, `change-me` or the "your ... password" family; for a token, its body holds `EXAMPLE` or a run of 8 of one character (decision 53) | placeholder, dummy |
| configuration file (of the password rule) | a file whose name starts with `.env` or ends in `.ini`, `.yaml`, `.yml`, `.toml`, `.properties` or `.conf`, and from P13c in `.npmrc` or `.pypirc`, where an unquoted value counts as a literal; a shell script counts the same (decisions 53 and 183) | config |
| connection string | a text that holds a server, a user and a password as fields, as a database's `Server=...;Password=...;`, a JDBC address or Postgres's own `host=... password=...` (decision 183) | DSN |
| runner | `evaluation/runner.py`: it runs the kit once, as a process, over many cases' files and reads its output back into each case's outcome, never printing it; the planted, the clean and, in P9, the blind sets share it | harness, driver |
| session's points | the share of the week's usage a session took, read on the owner's `/usage` from its opening to the next session's opening, nothing else running on the account between them; information, not a limit (decisions 55, its note of 2026-11-25, and 59) | the close's reading, the session's usage |
| growth | a measure's time at 4n hits over its time at n, which a rule linear in its hits keeps near 4 and a quadratic one near 16 (PF6, P5's expectation, its note of 20:26) | slope, complexity |
| outbox | a step's folder in the session notes, outside the repository, where every notes script whose number goes into a record writes its output, masked, at once; the close brings it whole into `docs/method/<step>/notes-outputs.txt`, one numbered section an output, before the session's checker, and a record cites the file and the section (decision 80) | the notes' outputs, scratch outputs |
| known false alarm | a false alarm that a rule takes by construction, kept as designed and measured, which [false-alarms.md](false-alarms.md) lists with its shape, its rate and its way out as a ready command, its rates checked against their records (decisions 81 and 154); the first, a CI run's id read as a phone | accepted alarm, tolerated hit |
| AF | the audit's fixes: the step between P7 and P8 that fixes what the audit of P7's close and its triage found, before P8 measures with the runner and P9 freezes the code (decision 82) | P7b, P7c (P7a and P7b are the owner's names for P7's two sessions) |
| AF2 | the audit's fixes' second step, after AF and before P8 (decision 90): the parts of decision 82's scope that P8's measure does not need, split from AF so that no ceiling rises a second time (decision 87) | AF part two, P8b |
| the build | a case's repository made by Git's plumbing with no filter (`git hash-object -w --no-filters`, `git update-index --add --cacheinfo`; for the reader, `git commit-tree`), one function for the reader and the runner, so that no exclude and no attribute applies (decision 82) | the commit of the cases, git add |
| the read-back | after each build, what Git recorded (the paths and the bytes, the identities, the commit's and the tag's objects) read and compared byte by byte with the case, refused otherwise, naming the field and never the value: the guarantee (decisions 82 and 85) | the check |
| not measured | a case of P9's run that the harness decides without the kit, in its first phase (it breaks the interface, Git records it otherwise, or its build fails), counted apart by type and class, never a pass or a miss of the kit (decision 84) | skipped, excluded, error |
| the observer | the code that `tools/mutants.py` appends to a throwaway copy's `cli.py` and `engine.py`, noting each error that escapes a mode and each search that fails, so that a death by the kit's stop counts as an error, not a kill (AF) | the crash check |
| the generic red | a red line whose reason is not `AssertionError` (a missing subcommand's `SystemExit`, a missing module, function or file, or a reason pytest cut): it proves that a test can fail, not that it fails by what it checks; it counts as no red (decision 86) | the red |
| drawn value | 8 letters and digits in a row or more, whose case, or whose letters and digits, change three times, a capital going with the small letters after it: what a generator's password is, and a name seldom; the rules count it where a name or words would pass, between the braces of a URL's field, as a default or inside a command, where the changes are counted over a manager's signs too (decisions 165 and 181) | random string, high entropy |
| field (of a URL or of a text) | a place that a program fills when it runs, as `{name}`, `%s` or `#{name}`; the name of a URL's holds letters, digits, `_` and `.`, with a call or an index after it (P12) | placeholder (that is `<...>`), variable (that is a shell's) |
| Meta's user id | the id that Meta gives a WhatsApp user of a business (its page says "business-scoped user ID"), the type `meta_user_id`: a country's two letters, a period and digits, with `ENT.` between them in a parent's (decision 164) | BSUID, WhatsApp id (that is `wa_id`, the phone number) |
| destination (of a push) | the address that a push sends to, as Git gives it to the pre-push hook, after its own rewriting: a remote's `pushurl` may make it another than the one a fetch reads (decision 79) | the remote's address (that is the fetch side's), URL |
| mute remote | a remote that takes the connection and never answers: the kit waits for it 60 s in all, the first 2 in silence, and then it is one that does not answer (decision 182) | hung remote, dead remote |
| partial clone | a clone that leaves files' contents, or folders' lists too, at its remote until something asks for them, as `git clone --filter=blob:none` makes (P13a) | shallow clone (that one lacks the older commits), sparse checkout |
| unreadable | said of a list or a file that the kit looks for, when the system does not give it for any reason but that it is not there: no permission, a link that leads nowhere or to itself, a file where a folder should stand; it goes to review or stops the run (decision 174) | missing (that is what is not there, and only that) |
| pointer (of Git LFS) | the small text that Git keeps in the place of a file that Git LFS keeps elsewhere; the kit takes for one what Git LFS's own reader takes (decisions 170 and 187) | stub |
| a branch that this clone follows | a branch of a remote that a fetch brought, which this clone keeps as a remote-tracking ref, at the object of that fetch (P13a) | tracking branch (that is a local one, set to follow) |
