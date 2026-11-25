# Plan

*Written on 2026-11-21, from 17:49, by `date`, after the plan's interview with the owner ([its record](method/plan-interview.md)). Before the owner saw it, its skeptic checked it, item by item, against that record, and its findings were taken at 18:06, by `date` ([skeptic/plan.md](method/skeptic/plan.md); [AGENTS.md](../AGENTS.md), 4.4). Approved by the owner on 2026-11-21, at about 18:15, by `date`, with four adjustments that went in before the blind reserve, at 18:22, and the facts checked before it, at 18:31 ([decision 25](DECISIONS.md); [the facts' record](method/facts-before-reserve.md)). The session's checker read the changes made after the skeptic ([skeptic/plan-checker.md](method/skeptic/plan-checker.md)). Before the reserve, on 2026-11-21, at 20:37, by `date`, the owner swapped the Time Machine backup for a compressed copy in iCloud Drive (4.1, 4.3 and 7). After R's pre-flight, at 21:42, the owner's answers and the pre-flight's findings went into 2.2, 2.3, 4.1 and 4.3 ([skeptic/reserve-preflight.md](method/skeptic/reserve-preflight.md)). The reserve froze at 22:29, its agent's doubts went into 4.4, and R's cost into 5, at 22:45 ([method/R/report.md](method/R/report.md)). On 2026-11-22, at 19:12, by `date`, P9's run got R's isolation (4.1).*

The decisions, with the why, are in [DECISIONS.md](DECISIONS.md), from decision 6 on; this plan cites them by number and does not repeat their why. The terms are the [glossary's](GLOSSARY.md).

## 1. The problem and the measure

Whoever works with agents and publishes repositories decides, at each commit and each push, whether what leaves the machine is safe. The kit turns that decision into a rule that the code applies: it blocks what may be a secret or a personal datum, Brazilian documents included, before it reaches a repository.

The numbers the README carries, each from a script and from one deterministic run, with the seed and the code's sha256 said (decision 14):
- the blind reserve's count by type, from its single run, such as "9 of 10" (decision 16);
- on the blind reserve's secrets, in the same single run, what the kit catches, what gitleaks catches, and both together: the README's main comparison; and the same on the planted set, said to be that of a set written by whoever wrote the rules (decision 15);
- the false alarms on the synthetic clean set, where every trap that passes has to give 0;
- the alarms per 1,000 files on a public corpus;
- the mutants killed, out of how many;
- the trap file's outcome and time, and the time per commit and per file, measured on the kit's repository.

The baseline is gitleaks, on the same sets. What the kit adds is the Brazilian personal data, the identity check and the owner's private terms. The kit has no AI model: the deletion test and the average of 5 runs ([AGENTS.md](../AGENTS.md), 7) do not apply, and the README says so.

## 2. The pieces and the model of each one

### 2.1 The gate

- **What it promises:** to block the secrets and the personal data of the types in 2.2: in the content that goes into a commit (the index, not the working folder), in the commit message and in the file paths; at push time, in everything that leaves the machine; and, in the whole-repository mode, in every file of the tree and of the history, on every branch and tag, because a deleted file stays in the history.
- **What it protects against:** a leak by carelessness, of a person or of an agent.
- **What stays out:** section 6.
- **What it cannot be asked for:** to stop `--no-verify`, which skips all three hooks. The hooks are a net against carelessness; the gate that counts is the whole-repository mode, before publishing (2.6); the CI catches, after a push, what came without the hooks (2.10).

### 2.2 The rules, type by type (decision 10)

Each rule reads the content, the commit message and the file paths; 2.6 says which mode reads what. "Bare" digits have no digit right before or after them.

**The secrets** (step P4):

| Type | It blocks | It passes |
|---|---|---|
| private key | a private-key block: a PEM, OpenSSH or PGP private-key header | — |
| token | the prefixes that each vendor's own documentation gives ([the record](method/facts-before-reserve.md), 2), plus two the kit adds on its own and the record does not confirm, OpenAI's plain `sk-` and HubSpot's regions other than `na1` (they stay out of the reserve's cases, 4.1), with a body by the kit's own rule, since no vendor but Slack states its length: GitHub's `ghp_`, `gho_`, `ghu_`, `ghs_` and `ghr_`, with 20 or more letters and digits, and `github_pat_`, with 20 or more letters, digits and `_`; Anthropic's `sk-ant-`, OpenAI's `sk-proj-` and the plain `sk-`, with 20 or more letters, digits, `-` and `_`; AWS's `AKIA` and `ASIA`, with 16 capitals and digits; Slack's `xoxb-`, `xoxp-` and `xapp-`, with 10 or more letters, digits and `-`; HubSpot's `pat-`, a region such as `na1` and `-`, with 30 or more hexadecimal digits and `-` | the publishable key, made for the browser; the vendor's documentation marker |
| password assignment | the keys `senha`, `password`, `passwd`, `pwd`, `token`, `secret`, `api_key`/`apikey`, `client_secret`, `aws_secret_access_key` and `secret_key` (decision 53), with `=` or `:`, and a literal value of 8 characters or more; a literal value is one between quotes, or one without quotes in a configuration file (`.env*`, `.ini`, `.yaml`/`.yml`, `.toml`, `.properties`, `.conf`) | an environment read (`os.environ`, `getenv`, `$VAR`, `${VAR}`); `<...>`; one repeated character; a bare name in code, which is a variable; the documentation markers: `changeme`, `change-me`, the `your-password-here` family ("your", a separator, and password, token, key or secret), a run of x's and a run of asterisks |
| URL with credentials | a URL with a user and a password before its host | the same markers, as the password |
| `.env` file | a file named `.env` or `.env.<anything>` | `.env.example`, `.env.sample` and `.env.template` |

**The secrets' edges** (the reserve agent's doubts 5, 6, 7, 9 and the `.env` part of 12, answered at P4's start; decision 53):
- **password assignment:** a key matches ignoring case, at the end of a longer name too (`DB_PASSWORD`, `stripeApiKey`), never only at its start (`password_hash` passes), and between quotes, as a JSON key; an unquoted value is a literal in a configuration file and in a shell script (`.sh`, `.bash`, `.zsh`), and a configuration file's `.env*` is every name that starts with `.env`, `.envrc` included; elsewhere (Markdown, plain text, JSON, a commit message) only a quoted value counts; an environment read and a marker pass only as the whole value, quoted or not, the markers ignoring case; in code, a read such as `os.environ[...]` or `getenv(...)` is an unquoted name, which code never counts; the "your" family's words are letters and digits, so each value splits one way (the session's checker, its first doubt);
- **URL with credentials:** its password passes by the password assignment's list (`<...>`, an environment read, one repeated character, the markers), as the whole password; an empty user counts, an empty password passes;
- **token:** a prefix matches in its vendor's case, and only with no letter, digit, `_` or `-` right before it; no listed prefix is a publishable key; the documentation marker is a body that holds `EXAMPLE`, in any case, or a run of 8 or more of one character, as AWS's documentation writes its example access key ID;
- **private key:** one finding per block, on its header's line, the header blocking anywhere in a line (a JSON value with `\n` escapes) and with no footer; a footer alone and the header's words without its five dashes pass; the case is exact; PGP's header ends in `PRIVATE KEY BLOCK`;
- **`.env` file:** a finding in the path, with no line, its `[env_file]` over the file's name only, the path's last part, matched ignoring case (`.ENV` blocks, `.ENV.EXAMPLE` passes); a folder named `.env` passes this rule.

**The personal data** (step P5):

| Type | It blocks | It passes |
|---|---|---|
| CPF | formatted (`NNN.NNN.NNN-NN`) or 11 bare digits, only with a valid check digit: module 11, each digit of the base times 9, 8, 7, 6, 5, 4, 3, 2, 1 and 0, from the units digit, the digit being the sum's remainder by 11, with a remainder of 10 counted as 0, and the second digit's base taking in the first, as the Receita Federal's manual writes it ([the record](method/facts-before-reserve.md), 4) | the CPF of all-equal digits; a wrong check digit |
| CNPJ, numeric | formatted (`NN.NNN.NNN/NNNN-NN`) or 14 bare digits, only with a valid check digit | equal digits; 14 bare digits that form a valid date and time (`YYYYMMDDhhmmss`, from 1970 to 2099), even with a valid check digit: the accepted loss of section 6; a wrong check digit |
| CNPJ, alphanumeric | formatted, with letters, or 14 bare characters with at least one letter and the last two numeric, only with a valid check digit: module 11, each character worth its ASCII code minus 48, with the weights 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2 for the first digit and 6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2 for the second, the numeric CNPJ's own, and a digit of 0 when the remainder by 11 is 0 or 1, else 11 minus the remainder; the letters are the 26 capitals, A to Z ([the record](method/facts-before-reserve.md), 1) | a wrong check digit; a lowercase letter |
| the 11 bare digits | the label `cpf`, with a valid CPF check digit; the label `phone`, with a valid DDD followed by 9; one finding with both labels, when both hold | neither; eleven equal digits, under both labels |
| phone, formatted | with parentheses, a space, a hyphen or +55, and a valid DDD: a number of eight digits whose first is 2 to 6, or of nine digits whose first is 6 to 9, which together cover Anatel's rule in force (Resolution 749/2022) and the one that replaces it on 2027-03-01 (Resolution 777/2025) ([the record](method/facts-before-reserve.md), 3) | equal digits; a DDD outside the 67; another first digit; 10 bare digits, shaped like a landline |
| e-mail | any address | the reserved domains of RFC 2606 and RFC 6761: the top-level `.test`, `.example`, `.invalid` and `.localhost`, and `example.com`, `example.net` and `example.org`, with any subdomain of them; the exact strings of the identities list, in its own file and on identity trailer lines (2.8) |
| home path | `/Users/<x>`, `/home/<x>` and a Windows drive's `Users\<x>` | the forms `<...>` and `$VAR`; the non-personal names `Shared` under `/Users/`, and `ubuntu`, `node`, `vscode` and `runner` under `/home/`, by a fixed list in the code |

The DDDs are the 67 of Anatel's page of local areas: 11–19, 21, 22, 24, 27, 28, 31–35, 37, 38, 41–49, 51, 53–55, 61–69, 71, 73–75, 77, 79, 81–89 and 91–99. The portfolio's invented data are invalid by construction (a wrong check digit, a reserved domain, a DDD outside the list, such as 20, 23, 25, 26 or 29), so they need no exception. A real company's CNPJ that has to be in a repository goes to the exceptions list (2.7).

**Equal digits pass in every digit rule,** bare and formatted, because they are classic markers: the CPF, the CNPJ and the phone written with one repeated digit, such as the CNPJ of fourteen zeros, which passes the check digit, or the mobile of nines; the eleven bare digits of one repeated digit pass under both labels (decision 10, its note).

**The context word** (its limit said beforehand, its words fixed at the plan's approval; decisions 14 and 16). No context word is required at first. By the orchestrator's estimate, about 8 in 100 random 11-digit ids would be flagged, nearly all as phone numbers. If the rules of bare digits (11 and 14 digits), summed, give more than 1 alarm per 1,000 files on the public corpus (2.12), the bare digits start requiring a context word near them; formatted values never do. With commits of about 10 files, that limit is close to 1 commit in 100 blocked by mistake (estimate). The words: `cpf`, for the label `cpf`; `cnpj`, for 14 bare digits or characters; and `tel`, `telefone`, `fone`, `celular`, `cel`, `whatsapp`, `whats`, `zap`, `phone`, `mobile` and `cell`, for the label `phone`. A word counts as a whole word, ignoring case and accents, on the same line and at most 40 characters before or after the digits, or as the header of the digits' column in a CSV or TSV file. Which branch holds, without the word or with it, P5 decides by the corpus's number, and the choice freezes before P9; the blind reserve carries the expected result of each case of bare digits in both branches (4.1). The alphanumeric CNPJ's 14 bare characters go with the 14 bare digits: their alarms count in the same sum, and in the branch with the word they too require `cnpj` near them (the owner, 2026-11-21, at R's pre-flight).

**The personal data's edges** (the reserve agent's doubts 1, 2, 3, 4, 8, 11 and P5's part of 10, answered at P5's start; decision 56):
- **the context word:** its 40 characters are those strictly between the word and the value, on the same line, every character counting, the word's letters and the value's not; a word counts whole when no letter goes on past either end, after folding accents and ignoring case, a camelCase step and an acronym's end (two capitals, the second followed by a lowercase letter) ending a word too; the edge is checked only at the word's two ends, never inside it; the words hold no plural;
- **a CSV's or a TSV's header:** the file's first line, the extension ignoring case; a `.tsv` splits by tab, a `.csv` by `,` or `;`, whichever that line holds more of, a tie going to `,`; a separator between quotes does not split; the cell over the value's column counts when it holds a word whole; a word over another column counts only by the 40 characters; in the commit mode, the first line of the whole file the commit holds;
- **bare:** a run of 11 or 14 digits, or the alphanumeric CNPJ's 14 characters, with no letter, digit or `_` right before or after it, and no `.` beside it with a digit beyond; a hyphen, a comma, a slash and a space separate; the formatted values take the same edges;
- **the numeric CNPJ's date and time:** only 14 bare digits are excepted, never a formatted CNPJ; a second of 60 is no time; the word `cnpj` near the digits lifts the exception, in both branches;
- **the formatted phone:** a valid DDD between parentheses, followed by a space or not, or followed by a space or a hyphen; `+55` before it, followed by a space, a hyphen or nothing; a hyphen, a space or nothing before the number's last four digits, and, in nine digits, a space after the first; and `55` glued with no `+`, as 13 digits (`55`, a valid DDD, `9` and eight digits) or 12 (`55`, a valid DDD, and eight digits starting 2 to 6), outside the bare digits' sum and the branch with the word; equal digits are the number's after the DDD, in every phone, the 11 bare digits' label included;
- **the e-mail:** a reserved domain matches ignoring case, as the whole domain or after a `.`; a domain with no dot is no address; a URL's user, between a scheme's `://` and the `@` before its host, with a password or without, is no e-mail, nor Git's SSH remote, the user `git` with `:` glued to its path; `mailto:` is;
- **the home path:** only where an absolute path starts, not after a letter, a digit, `.`, `_`, `-`, `~` or `/`, except after `file://`; `/Users/` and `/home/` in their case; Windows' `Users` ignoring case, after a drive letter and `\`, a doubled `\` or `/`, or where its drive shows as a folder (WSL's `/mnt/`, Git Bash's `/`, Cygwin's `/cygdrive/`, each with the letter); the fixed list whole and in its case, with `runner` under `/Users/` too; under Windows' `Users`, `Public`, `Default`, `Default User`, `All Users` and `runneradmin` pass, ignoring case; a name that starts with `<`, `$`, `%` or `{` passes as a placeholder.

**The corpus measure** (decision 56): an alarm is a file with a finding of the bare digits, in its path or its content, over the files the rules read; more than 1 per 1,000 picks the branch with the word; the forms with `55` glued are printed apart, and past 1 per 1,000 alone they stop the step for the owner's question.

**The owner's terms** (step P6): 2.5. **The identities** (step P6): 2.8.

### 2.3 The engine (decision 8)

- One child process lasts the whole scan and is reused from file to file, so that each file does not pay the start of Python. When a file passes its timeout of 2 s (an estimate, like the 1 MiB below; P2 measures both on the kit's repository), the parent kills that child, sends the file to review and starts another child for the rest. The patterns have no catastrophic backtracking.
- A file over 1 MiB, a binary file (a NUL byte in its first 8000 bytes, Git's own rule) and an unreadable file go to review too; whatever P2 measures, a file of 16 MiB or more goes to review (the owner, 2026-11-21, at R's pre-flight: the blind reserve's too-big cases rest on it). Review blocks, with a message that says which limit was hit and what to do; the legitimate way out is an exception by the whole file's sha256 (2.7).
- A path is read whole, relative to the repository's root, as one string, so a value that holds a slash is found across a folder's slash (doubt 12). Bytes that are not valid UTF-8 are read as Latin-1, unless the file holds a NUL anywhere, which makes it binary, so a UTF-16 or UTF-32 file never reaches Latin-1. A file in review is not read by the rules; its path is (doubt 13; decision 43).
- The time limits, said beforehand (estimate): a commit of 10 files within 1 s; one of 1,000 files within 10 s; the scan of a generated history of 1,000 commits within 60 s, reading each content once, by its hash; the trap file ends in review within 5 s. P2 measures the commits and the trap; P7 measures the history. If a limit is passed, the step stops, and the design goes back to the owner.

### 2.4 The output and the exit codes (decision 9)

- Each finding shows the file, the line and the type, never the value, and not even a masked excerpt.
- A finding inside a file path shows the path with each hit replaced by `[<types>]`, overlapping hits merged into one bracket.
- A private term is never printed, nor its length.
- The exit codes: 0 clean; 1 blocked; 2 usage error (argparse's own); 3 review; 4 configuration error. Every hook blocks on any code other than 0.
- A finding wins over review: a run with any finding exits 1, even with files in review, and exits 3 only when nothing blocks and something is in review; the output lists both (the owner, 2026-11-22, the reserve agent's doubt 13; decision 9, its note).
- All the hits on one line of one place make one finding, with the set of their types; a file's path is one place, with no line (the owner, 2026-11-22, doubt 14; decision 9, its note).
- The tests check the type, the line and the count of each finding, never only the exit code ([AGENTS.md](../AGENTS.md), 3.4).

### 2.5 The private terms (decision 11)

- Read from `~/.config/privacy-kit/private-terms.txt`, outside every repository. The tests point the kit at a fake list, by a flag, and never touch the owner's (section 9).
- Matched as a substring, ignoring case and accents ("São Paulo" and "sao paulo" are the same term). A line that starts with `word:` matches only the whole word, from P6 on; until P6, no term carries the mark, because the manual check reads each line literally. Comment lines (`#`) and blank lines are ignored. The fold that ignores accents is the same on the term and on the text: decomposed, the combining marks dropped, the case folded, so a name that macOS writes decomposed (NFD) matches as its composed form (NFC) does, in a path, a content and a message; the engine hands each text as it is (decision 43; P6 tests it).
- Read in the content, the commit message and the file paths.
- The list missing: the check is off, and every run prints a line saying so. Present but empty or unreadable: review, which blocks. In a repository whose `.privacy-kit/config.toml` says `private_terms = "required"`, as every repository of the portfolio does, a missing list blocks too, and does not only warn. The CI runs with `--no-private-terms`, explicit and in view in the workflow file.
- The only exception: the exact strings of the identities list pass inside the identities file and on identity trailer lines (2.8); anywhere else, a term blocks. The exceptions list never applies to a private term, because the hash of a short term breaks by dictionary, and the exception would expose the term; a term's hit goes away only by changing the text.

### 2.6 The modes

| Mode | When | What it reads |
|---|---|---|
| commit | the pre-commit hook | the index's content and paths; the effective identity (2.8) |
| message | the commit-msg hook | the message, by every rule of 2.2 and by the terms; the identity trailers, by the identities list |
| push | the pre-push hook | every commit that leaves the machine (its contents, paths, message, author and committer) and every annotated tag (its tagger and message) |
| whole repository | by hand, before publishing, and in the CI | the tree and the history, on every branch and tag, each content once, by its hash; locally with the terms, in the CI without them |

The commit mode reads the entries that the commit adds, copies, modifies or retypes, a rename whole under its new name, from the index and never from the working folder; a file the commit does not touch was read when it came in, and the push and whole-repository modes read it again (P2's reviewer, its first doubt; [method/P2/review.md](method/P2/review.md)).

The push mode, which no step of section 3 held, comes in P7, beside the whole-repository mode, which already walks the history; until then, the pre-push hook says the mode is not there yet, and the leak check of everything a push sends, at each close, covers it (decision 46).

### 2.7 The exceptions list (decision 13)

`.privacy-kit/exceptions.json`, in the repository: each exception with the path, the type, the sha256 of the matched excerpt (of the whole file, for a binary or oversize one) and the reason. It is narrow by construction: an exception matches one excerpt of one file. The CI reads it, and the whole-repository mode prints it whole, with the identities list, for the leak skeptic. It never applies to a private term. Without a way out like this, the only door left would be `--no-verify`. Each exception is an object with exactly four keys, each a non-empty string: `path`, as the mode names it; `type`, a rule's type, or `review` for a whole file; `sha256`, 64 lowercase hexadecimal digits; and `reason`. The matched excerpt is the hit's span as its rule returns it, and its sha256 is that of its UTF-8 bytes; a `review` exception's is the whole file's, and it lifts only the file's review (never unreadable). Anything malformed, an unknown key included, is a configuration error, exit 4 (doubt 18; decision 43).

### 2.8 The identity check (decision 12)

- **What it promises:** to refuse a commit, a push or a tag whose author, committer, tagger or identity trailer (`Signed-off-by:`, `Co-authored-by:`) is not an exact pair of name and e-mail on `.privacy-kit/identities`, one `Name <e-mail>` per line, in Git's format. Claude's pair is one more line; a new model in a trailer is a new line, in view in the diff.
- **What it protects against:** a personal address in the history. A machine's global Git identity may hold a personal address: on this machine it has been the noreply address since about 17:00 of 2026-11-21, but on another machine, or after a change, it may be personal again (decision 12, its note).
- **How:** the pre-commit checks the effective identity, `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT`; how `--author` and `--amend` show to it is checked by a test in P6's expectation (to be validated). The commit-msg checks the trailers. The pre-push checks the author and the committer of every commit that leaves, and the tagger of every annotated tag; it is the last barrier.
- The exact strings of the identities file pass the e-mail rule and the private terms only in that file and on identity trailer lines.
- **What stays out:** GitHub's own block, on in the owner's account since 2026-11-21, looks only at the author of a push's most recent commit; it is a partial layer (decision 21).

### 2.9 The installer and the other repositories (decisions 7 and 23)

- `kit install` installs the pre-commit, the commit-msg and the pre-push hooks. It refuses, with a clear message, when a hook already exists or `core.hooksPath` is set, and it never overwrites.
- The hooks run the pinned installation (a non-editable install of a fixed commit), by the path of its Python, written into the hook: the Python that runs `kit install` itself, so the kit has no default folder, and `kit install` refuses when the kit runs from the repository's own working tree; on this machine, the pinned installation lives in the tools folder, `~/portfolio-tools/privacy-kit/venv/`, made and updated by one script of the session notes, and each session's checks compare each hook's Python path and the pinned commit's sha (decision 48). `.git/hooks` is not versioned, so the path does not leak. A hook that ran the working tree would block the commit of its own fix. The installation is updated by an explicit step, at the end of each closed step. If that Python is gone, the hook blocks with a clear message.
- `kit status` fails if any of the three hooks is not the kit's.
- The commits that agents make in worktrees go through the same hooks, which Git keeps in the repository's common folder (validated in P3 by its case I10, `tests/test_install.py::test_the_worktrees_share_the_hooks`; [method/P3/report.md](method/P3/report.md)).
- The other repositories: on this machine, the same pinned installation serves them all; each repository's CI installs the kit from its public repository, by a tag (v1.0.0, in P10), checked by the commit's sha. Until the kit opens, no other repository of the portfolio exists.

### 2.10 The CI

GitHub Actions, on Ubuntu, with Python 3.13: the tests, run with `pytest --assert=plain --tb=short` and without `--showlocals`, and the whole-repository mode, with `--no-private-terms`, on every push. It catches, after the push, what came without the hooks; with the repository public, what it catches is already out. While the repository is private, it draws from the $12 of monthly compute that GitHub Free includes, and on a public repository the standard runners are free (GitHub's page on the billing of Actions, checked on 2026-11-21). No macOS runner while the repository is private (its rate: to be validated); this is revisited when it opens. What stays out: the private terms.

### 2.11 The stack (decision 6)

Python 3.13 or newer: the floor is the version tested, and it goes down only with a CI that tests the lower one. Only the standard library at run time; pytest, at an exact version, in development. Tested on macOS (this machine) and on Linux (the CI); Windows stays out, because no test runs there.

The layout: `src/privacy_kit/` (the kit), `tests/`, `evaluation/` (the generators, the reserve's reader, the corpus's manifest and the freeze file), `tools/` (the mutants, the check of deleted tests and the check of citations), `.privacy-kit/` (the identities, the exceptions and the configuration), `.github/workflows/` and `docs/`.

### 2.12 The measure (decision 14; the support piece)

- **What it promises:** to measure honestly. Every number of the README comes out of a script, and no planted value is ever printed or stored.
- **What it protects against:** the false by construction, a 100% on a set written by whoever wrote the rules; and a valid CPF in a public log.
- **The masked value** (decision 9): the type that carries each planted value in the tests. It does not inherit from `str`. The value comes out only through one explicit method, easy to find by a search. The assertions compare the type, the line and the count, never the text. The proof, in P0: a test that fails on purpose, run apart in a subprocess, and a script that checks that its output does not carry the planted value.
- **The planted generator** (P1): per type, its values in the masked value, with the check digits computed by its own code, not by the detector's. It freezes by sha256 before any detector.
- **The clean generator** (P1): from a seed, the files that must not alarm: ids, hashes, dates, UUIDs, base64, lock files, 14-digit timestamps, 14-character ids in capitals and digits, the container user folders and the documentation markers. It freezes with the planted one. Its report prints only counts and positions, never a value. Every trap that this plan says passes has to give 0 hits: a hit there is a defect, not a rate.
- **As P1 built them** (2026-11-23, at 04:48, by `date`; [method/P1/report.md](method/P1/report.md)): the planted set is 185 cases in the blind reserve's interface (4.1), with every field that can hold a value masked and the expected result naming files by index, so that one runner serves both sets; the clean set is 26 files with 288 traps. Both keep away from the edges of the doubts of 4.4, as the reserve did. The freeze is `evaluation/frozen.sha256`, over `evaluation/clean.py`, `digits.py`, `filler.py`, `masked.py` and `planted.py`, written by `python tools/freeze.py` and checked by the suite; `tools/counts.py` prints what the sets hold, with the seed and the freeze's sha256. A re-freeze is a recorded step of its own, with its why, before any detector it would favour: the first one planned is P4's, which adds the private key written over several lines once doubt 9 is answered. *Note of 2026-11-25, at 04:26, by `date`: P4's re-freeze, before its rules, added six private keys, five over several lines and one in a service account's JSON shape, so the planted set is 191 cases; P1's 185 build the same bytes (decision 14, its note of this date; [method/P4/refreeze.txt](method/P4/refreeze.txt)).*
- **The public corpus** (P1b chooses it, P5 measures it): three public Python repositories, of the same kind as the portfolio's projects, with no data dumps. The criterion was fixed before the choice, one repository of each kind, by a mechanical rule (decision 30). Each is pinned by commit, with its license and the downloaded archive's sha256. Together they hold at least about 10,000 files (estimate), so that the limit of 1 per 1,000 falls near 10 alarms, and not near 1 or 2, which jump by chance. They are downloaded as untrusted data into `~/portfolio-corpus/privacy-kit/`, outside the machine folder, extracted with no link nor path that leaves it (`tarfile`'s `filter='data'`), and only read: nothing of the corpus runs (decision 39). Only counts are printed, never a position or a value: a hit there may be a real person's datum, so the count is of alarms, not of false alarms.
- **As P1b chose it** (2026-11-23, at 11:32, by `date`; [method/P1b/report.md](method/P1b/report.md)): bytedance/deer-flow, frappe/frappe and PrefectHQ/prefect, 16,268 files together, each kind's first of its 30 results to pass decision 30's points, read mechanically in P1b's expectation; the record of the choice is [method/P1b/corpus-choice.json](method/P1b/corpus-choice.json), and the manifest, [evaluation/corpus.json](../evaluation/corpus.json); `tools/corpus.py check` says whether the extracted corpus is still what was downloaded.
- **The baseline** (P8 and P9; decision 15): gitleaks v8.30.1, the binary from its releases page, checked against that release's checksums file, in the tools folder (`gitleaks/`; decision 48), with the owner's ok at the time. It runs on the generated sets in P8 and, in P9's single run, on the blind reserve's cases of the types that both cover (the secrets), always in a temporary folder, with `--redact`, and a script checks that its report carries no value, since its README says "redact secrets from logs and stdout", not from the report. The reserve's comparison is the README's main one; the planted set's is said to be that of a set written by whoever wrote the rules, which favors the kit by construction.
- **The mutants:** a list written by hand, in `tools/`. Each mutant switches off or swaps one rule and names the case that kills it; a script applies each one as a patch to a throwaway copy and checks that its case fails; a mutant killed by another case is a finding. No mutant in the production code, and no mutmut. The whole list runs once on the final tree (P9).
- **The blind reserve:** section 4.

### 2.13 The README (decision 18)

- It claims only what runs; what is only described waits for the flagship or goes marked as planned.
- "The kit with agents" ships with the kit: what runs (the gate on the commits made by agents, and the CI), and the four steps of the script (minimal access per agent, a read-only token where reading is enough, a log of the calls, a quick shutdown) in one line, marked as planned, pointing to the flagship.
- The numbers come out of a script; the reserve's go as counts ("9 of 10"), not as percentages, which would make 10 cases look like more than they are.
- The comparison with gitleaks: the blind reserve's is the main one; the planted set's goes said as that of a set written by whoever wrote the rules.
- What it does not catch: section 6.
- Each example is written so that the gate passes it: a wrong check digit, a reserved domain, a DDD outside the list, `/home/<user>`, `<password>` or `changeme`; a migration name and equal digits pass.
- "How it was made" tells why the earlier attempt's reserve was archived (4.2).
- A claim about a third party (the MEI, the regulator's lists, GitHub's layers) is checked at its source before it goes in.

## 3. The steps (decision 24)

Each step follows the cycle of [AGENTS.md](../AGENTS.md), 3: the expectation, in `docs/method/expectations/<step>.md`, with the clock's time; the red run; the minimum to green; the mutants; the whole suite green; one commit on `main`, whose message says why; and the report. The outputs go in `docs/method/<step>/`: `red.txt` (the red run), `acceptance.txt` (the suite and the mutants) and `report.md`, and a reviewer's findings in `review.md`. They pass through the gate like any file. No push without the owner's ok.

The estimates are the orchestrator's. Each step's ceiling is 1.5 times the top of its estimate, in lines, in sessions or in agent tokens: a step that passes it stops, and the orchestrator says why (decision 19).

| Step | What it delivers | Done when | Estimate | Agents |
|---|---|---|---|---|
| R | the three facts checked at their sources, then the blind reserve (section 4) | the coverage in PASS; the sha256 and the backup's date in DECISIONS.md; the agent's doubts turned into lines of this plan | half a session | the pre-flight; the reserve's agent; a second one, if the first is cut |
| P0 | the skeleton: the `pyproject` (floor 3.13, pytest pinned); the `kit` command; the finding and the exit codes (2.4); the masked value and its proof; pytest with `--assert=plain`; the CI workflow, with the tests only; the mutants' script and the check of deleted tests; one detector that lives only in the tests, which proves the chain end to end and does not go into the kit | the suite green; the proof's script passes; the test detector's mutants killed | 300 to 450 lines; half a session to one | the checker |
| P1 | step 0 (the test that cannot fail, decision 28, and the mutants' cache); the check digits; the two generators; the counts' script; the freeze (a sha256 file and a test that fails when a frozen file changes) | the generators frozen before any detector's code | 977 to 1,394 lines; 1 session | the checker |
| P1c | the check of citations ([AGENTS.md](../AGENTS.md), 4.7; decision 31) | each citation checked by its type; an empty result fails | 160 to 240 lines; half a session | the checker |
| P1b | the reserve's reader, by the interface of 4.1, tested on a stand-in generator; the corpus's choice, by the criterion of decision 30, and its download | the corpus's manifest with its sha256 | 574 to 825 lines; half a session to 1 | the checker |
| P2 | the engine (2.3), the exceptions list (2.7) and the trap file | the limits of 2.3 met, on a commit of 10 and of 1,000 files | 400 to 600 lines; 1 session | the reviewer |
| P3 | `kit install`, its refusals and `kit status` (2.9); the pinned installation; the hooks installed in this repository | every commit from here on goes through the hooks; the manual check goes on until P6 | 300 to 500 lines; 1 session | the reviewer |
| P4 | the secrets of 2.2, the private key included | each rule with its cases and mutants, by the formats checked before R | 400 to 600 lines; 1 session | the checker |
| P5 | the personal data of 2.2; the corpus's measure, which picks the context word's branch (2.2), frozen before P9 | each rule with its cases and mutants; the alarm count on the corpus | 600 to 900 lines; 1.5 to 2 sessions | the reviewer |
| P6 | the identity check (2.8); the private terms (2.5); the message mode; the manual check retired | the `--author` and `--amend` test; this repository with `private_terms = "required"` | 500 to 700 lines; 1 to 1.5 sessions | the reviewer |
| P7 | the whole-repository mode (2.6); the CI running it without the terms; the push mode (2.6; decision 46) | the generated history's limit met | 300 to 500 lines, and 100 to 200 for the push mode; 1 to 1.5 sessions, one with P8 if it fits 11 points of the week (decision 46) | the reviewer |
| P8 | the baseline on the generated sets (2.12), with the owner's ok for the binary | the planted set's table, by script; the report checked to carry no value | 200 to 300 lines; half a session | the checker |
| P9 | the code freeze: the whole list of mutants on the final tree, the check of deleted tests over the whole range, the code's sha256; the check that every doubt of 4.4 is answered; then the reserve's single run (4.1), with gitleaks on its secrets | the results by type, as counts; each divergence with the owner's reason | 150 to 300 lines; 1 session | the reviewer |
| P10 | the README; the whole-repository mode, locally, with the terms; the leak skeptic; with the owner's ok, the earlier repository renamed as an archive and this one opened; the tag v1.0.0; the reserve brought into the repository, through the gate; `kit status` in the portfolio's repositories | the definition of done of [AGENTS.md](../AGENTS.md), 12: each number of section 1 in the README, from a script and the single run, and the push mode running (decision 57) | 200 to 400 lines; 1 to 1.5 sessions | the leak skeptic; the checker |

P0's estimate rose to 600 to 800 lines, with a ceiling of 1,200, at its expectation, before any code (the owner, 2026-11-22, at 19:43; decision 19, its note); the sum below becomes 4,250 to 6,500 lines. P1 split into P1, P1c and P1b, in that order, and a step's size is now counted as P0's was, the lines added outside `docs/`, tests included (the owner, 2026-11-22, at 22:21; decisions 31 and 32): the other steps' estimates are read again in that unit at each one's expectation, and the sum is redone at each close.

The sum (estimate): 3,950 to 6,150 lines and 11.5 to 13.5 sessions, within the 10 to 14 sessions of decision 19 and the ceiling of about 4 weeks. *Note of 2026-11-22, at 22:39, by `date`, at the close of P1's first session (the session's checker, its first doubt): this line was not redone when P0's note above changed the sum, nor when P1 split. The sessions, summed by script from the table: 12.0 to 14.5, past decision 19's 10 to 14 at the top by half a session; and P1's first session went to its step 0 and the owner's four answers, so P1 takes about 2 sessions, not 1 (estimate). The lines are not summed again until each step's estimate is read in decision 32's unit, at its expectation. It goes to the owner at this close, with the week's `/usage`.* *Note of 22:57, by `date`: the owner decided (decision 33) that this session, P1's step 0 and the four answers, counts as a session of its own, outside P1, which keeps 1 session, with a ceiling of 1.5, from its expectation; with it, the sessions are 13.0 to 15.5 (estimate), within the ceiling of about 4 weeks.* *Note of 2026-11-23, at 04:48, by `date`: P1 measured 1,390 lines added outside `docs/`, within its 977 to 1,394, in its 1 session ([method/P1/report.md](method/P1/report.md)). After the session's checker, 1,401, with its case F6 and one mutant: past the top by 7, within the ceiling of 2,091.* *Note of 2026-11-23, at 07:15, by `date`: P1c's estimate rose to 371 to 459 lines, with a ceiling of 688, at its expectation, before the red run (decision 35); it measured 429 lines added outside `docs/` ([method/P1c/report.md](method/P1c/report.md)).* *Note of 09:44, by `date`: after the session's checker, 458, with its case P14 and one mutant, within 371 to 459. P1b adds the `download` type to the check of citations, about 30 to 40 lines (estimate), read at its expectation (decision 38). The estimates of P2 to P10 are still the plan's first unit; read in decision 32's unit, by the ratio measured, they give 5,269 to 10,692 lines (estimate), and the calendar holds (decision 36).* *Note of 2026-11-23, at 11:32, by `date`: P1b's estimate rose to 1,040 to 1,310 lines, with a ceiling of 1,965, at its expectation, before the red run (decision 40); it measured 1,421 lines added outside `docs/`, past the top by 111, within the ceiling, in 1 session ([method/P1b/report.md](method/P1b/report.md)). Its whole over its code, 2.55, passes the top of the ratio that projected P2 to P10; the projection is redone at this session's close, as decision 40 asks.* *Note of 2026-11-23, at 21:04, by `date`: P2 measured 1,270 lines added outside `docs/`, against its expectation's 919 to 1,221 (the plan's 400 to 600, by the ratio, 692 to 1,530): 1,161 before its blind reviewer, and 109 for its findings, past the top by 49, within the ceiling of 1,831, in 1 session ([method/P2/report.md](method/P2/report.md)).* *Note of 2026-11-24, at 19:53, by `date`, at P3's start: the owner cut only the scaffolding (decision 46): a new internal tool, or a new function of one, only when a step's measure asks for it; a defect in a tool that no acceptance runs is fixed without a mutant of its own; the push mode goes into P7; P7 and P8 share one session if it fits 11 points of the week. P3 to P10, by decision 44's method: 4,282 to 12,905 lines and 7.5 to 17.8 sessions (estimate; [method/P3/scope.txt](method/P3/scope.txt)), the top the same as with no cut; the date's guard is the valve at P6's close (decision 47).* *Note of 2026-11-24, at 21:30, by `date`: P3 measured 778 lines added outside `docs/`, against its expectation's 420 to 651, 445 to 691 after decision 51 and 766 to 826 after its blind reviewer's findings, within the ceiling of 976, in 1 session ([method/P3/report.md](method/P3/report.md)); the projection of P4 to P10 is redone at this close, with P3's measures.* *Note of 2026-11-25, at 05:01, by `date`: P4 measured 904 lines added outside `docs/`, the re-freeze included, against its expectation's 778 to 1,105, within the ceiling of 1,658, in 1 session ([method/P4/report.md](method/P4/report.md)); its whole over its code, 3.22, is inside the range measured so far; the projection of P5 to P10 is redone at this close (decision 52).* The owner's time: 1 to 2 hours per step (the expectation, the report and the oks), 12 to 24 hours in the 4 weeks (estimate).

The order's reasons: the reserve comes before P0, so that its agent sees no code by construction; the generators freeze in P1, before any detector; the hooks come in P3, so that the kit's own commits go through its gate from early on; the identity check and the terms come after the content's rules, which they reuse; and the code freezes in P9, before the reserve's single run.

**The outside evaluation's later items, each in its step** (the owner, 2026-11-25, with decision 57; the evaluation, read only on a snapshot of `6d40d01`, is kept in the owner's planning folder):
- **P6, its first item:** a template's expression, `{{ ... }}`, passes as a read, as the whole value (decision 58);
- **P6:** `tools/timing.py` builds its detectors in a function, not at its import, so that the None-check checks its tests one by one again: since P5, with every function returning None, that module fails at its import, an error and never a pass, and its 7 tests are not checked one by one (P5's report);
- **before the next corpus measure, the owner's question:** how to look at the secrets' alarms without biasing the measure (for instance, one part of the corpus to see examples and another only to count, where a limit written before holds), and whether gitleaks also runs on the corpus, in counts only, at P8, to compare; the baseline is P5's `corpus-secrets.txt` (the password assignment in 540 of 15,734 files read);
- **P6 and P7:** a commit made from inside a linked worktree, a `git commit -a` and a `git commit <path>`, end to end through the installed hook, and 2.9's line on what P3's case I10 validated, set to what it proves;
- **P6 and P7:** the runner of the places that are not a file (the message and the trailers, the author, the committer and the terms at P6; the push and the tag at P7), proved by `tools/counts.py --kit` on the planted set, with 0 on the clean set, by the runner P9 will use;
- **P6 and P7:** a Git error ends the kit with exit 4 and one line with no path, never a traceback with exit 1;
- **P6, at its start, the owner's question:** an assignment by index and a read's default value (`getenv` with a literal), each caught or on the list of what the kit does not catch (`:=` is caught from P5's reviewer, decision 60);
- **before P9:** the runner tells a path finding's file by its position, never by the shown path, with a case of two files in one folder; and one sentence on whether the runner enters P9's freeze and what counts as running the reserve again;
- **P7 (the CI):** the newest Python and a job on macOS, or the promise shrinks to what was measured;
- **P10:** the script that writes every number of the README, of section 1 and of "How it was made", and the repository's About, from the recorded outputs;
- **P10:** the script of the clean clone, by the tag, following the README to the letter, with a planted value that must be refused and `kit status` at 0, its output recorded; the README says how many commands it takes;
- **P10:** the list of what the kit does not catch in one file, which each step adds to, and a test that checks it against the README;
- **P10:** the README's headline, its Portuguese summary, the `pyproject`'s description and `kit --help` say only what runs;
- **P10:** the claims about third parties, checked: WhatsApp's number forms and GitHub's runners' paths, with the README's sentences and their sources, are in `fontes-conferidas-25-11.md`, in the owner's planning folder (decision 56, its note of 2026-11-25);
- **P10, the list of what the kit does not catch:** to decide, Meta's per-business user id (`user_id`, `US.` and digits), which WhatsApp's API now sends and which identifies a person (the same file);
- **P10, the other projects:** `kit install` before each one's first commit, in their plans, with the owner's ok in the projects' decision.

## 4. The blind reserve, with its pre-mortem

### 4.1 The step (decision 16)

- **Before it, the promise closes** (decision 16, its note): the three facts that would change an expected result were checked at their sources, as in the interview's Q18 to Q21 ([the record](method/facts-before-reserve.md)): the alphanumeric CNPJ's weights and its 26 capitals; the six vendors' prefixes, the ones shown only in a vendor's example (OpenAI's and HubSpot's) counted for the prefix only; and the phone's first digits, by Anatel's resolutions in force and to come. What is not confirmed stays out of the agent's cases, and its brief says so: the edge of a token body's length, which no vendor but Slack states; OpenAI's plain `sk-`; and HubSpot's regions other than `na1`. The context words are fixed in 2.2.
- **Who writes it:** one agent, Opus 5.5 at effort max, passed explicitly, because an agent without an effort of its own inherits the session's. It goes right after the owner's 5-hour usage window resets, so that the limit does not cut it midway. It reads only this repository, and of it only the promise it attacks: this plan's sections 1 to 3, 4.1 and 6 to 8, [AGENTS.md](../AGENTS.md) and the [glossary](GLOSSARY.md). It does not read this plan's 4.2 and 4.3, the decisions or the interview's record, which also tell of the attempt of 2026-11-17, and it reads nothing of that attempt itself, neither its folder nor its GitHub repository. Before P0 the repository has no code, so the agent sees none by construction. Its brief goes in `docs/method/briefs/`, and a pre-flight checker (Opus 5.5, high, read only) reads it before the launch, because the agent's ceiling passes 1 hour ([AGENTS.md](../AGENTS.md), 4.5).
- **Where it writes:** only in `~/.local/share/privacy-kit/reserve/`, type by type, as it closes each one, so that a cut does not lose everything.
- **What it covers:**
  - each type of 2.2, the identity check and the private terms: at least 10 cases that must block, 5 that must pass and 5 near misses, each with its expected result. A near miss sits one detail from a rule's edge, on either side, such as an address at example.com.br or at test.com, which block, next to one at example.com, which passes, or equal digits, which pass;
  - about 5 review cases: too big, at 16 MiB or more (2.3), and binary; the slow file stays out, since whether a file passes its timeout depends on the patterns, which do not exist yet, and P2's trap file measures it (the owner, 2026-11-21, at R's pre-flight);
  - the places: the content, in several kinds of file (code, configuration, CSV, JSON, Markdown, a long minified line); the file path; the commit message; the identity of the author, of the committer and of a tag; and the trailers;
  - one commit per case, with its tag, read by the three hooks (2.6); the whole-repository mode stays out of the reserve, and the README says that the blind number does not cover it;
  - the private terms, measured with a fake list that the generator itself brings; the owner's list never comes in;
  - about 300 cases (estimate).
- **The generator:** deterministic by the seed; the standard library only; no literal value, everything built at run time, so that its files pass the gate when they come into the repository. It also carries a self-check that compares each built case with its own expected result and prints only PASS or FAIL (section 9).
- **The interface,** fixed here so that the reader is written in P1 without reading the reserve, and made concrete in the reserve agent's brief ([method/briefs/reserve.md](method/briefs/reserve.md)): `cases()` returns the cases' ids; `build(id)` returns the case, with the files (path and bytes), the commit message, the identities, the trailers and the fake terms list, and with the expected result: block, with the types and the lines; pass; or review; for a case of bare digits, the expected result in both branches of the context word, without the word and with it. The reader wraps every value in the masked value, and uses the branch that P5 decided. It makes each commit and tag with Git's `--cleanup=verbatim`, so that the hooks see each message as the generator wrote it, and the lines count in that text (Git's default cleanup changes them: checked on Git 2.54.0, on 2026-11-21); and, for a case with no terms list, it runs the kit with `--no-private-terms`, so that the owner's list is never read.
- **What it returns to the orchestrator:** only the files' names and each one's sha256; the total of cases; the PASS or FAIL of its coverage script (10, 5 and 5 per type) and of its self-check; the list of the paths it read; and its doubts, each as a question about a rule, with no example drawn from the cases. No case, no count per type, no example. Each doubt becomes a line of this plan before P0, valid for everything, and not an adjustment for one case. The orchestrator checks the sha256 by command.
- **If it is cut,** by its ceiling of 90 minutes, by `date`, or by the usage window: a second agent, also without code, with the same model and effort, completes the coverage reading the same promise and, of the reserve, only what the first one wrote. The reserve freezes only with the coverage in PASS.
- **The freeze:** with the coverage and the self-check in PASS, run again by the orchestrator in a macOS sandbox that denies the network and any write into the reserve's folder, with only the verdict, the exit code, the exception's class and a harness's counts in view and, on a self-check's not PASS, a second run on a throwaway copy that allows writes (decision 16, its note of 21:58), each file's sha256, by command, into DECISIONS.md. Then, since this machine has no Time Machine disk, a compressed copy of the reserve's folder goes to a folder of its own in iCloud Drive, at a fixed path, `~/Library/Mobile Documents/com~apple~CloudDocs/privacy-kit-reserve/`, made by command, with nothing listed or opened; nothing else of iCloud Drive is listed or read. A command then checks that the copy has uploaded, by macOS's `NSURLUbiquitousItemIsUploadedKey`, read through `osascript` without opening the file; if it has not yet, it checks again after a wait. The copy's sha256, its date, by `date`, and its upload go into DECISIONS.md next to the files' (decision 16, its notes of 20:37 and 20:56). Nobody opens the copy until P9, and no search of the orchestrator's goes through it.
- **After it:** the owner sends `/usage`, and the account of the 4 weeks is redone by it (decision 19); the owner goes back to `/effort xhigh`; then P0.
- **Until the code freezes (P9):** nobody reads it, nor the transcripts of the reserve's agents, which hold a copy of it in their tool calls: not the orchestrator, not the owner, not a reviewer; a script reads those transcripts only to print the paths their tool calls touched (the owner, 2026-11-21). It stays outside the repository, so that neither a search nor the gate's scan reads it by accident.
- **The run, in P9:** a single run of the frozen code, by the reader, in the context word's branch frozen in P5; and, in the same run, gitleaks on the cases of the types that both cover (the secrets), in a temporary folder, with `--redact` and its report checked (2.12). The reserve's generator runs isolated: the standard library, no network, a temporary folder, and nothing it produces is printed. The isolation is R's (decision 16, its note of 2026-11-22, at 19:12): the sandbox profile `reserve-sandbox.sb` (sha256 `8dbe6233d6505926e0b137ca1ea3c98bca66c5d80d231ec98ca037373274c413`) and the wrapper `sandbox_check.sh` (`f5c3515c14f3d435f3dd64093cfb3246d0f75d36c2e103398820011f38ab46b1`), with the harness it runs, `sandbox_watch.py` (`c85df8da1f8b1550e2239b9671b1b8da2fec9d7ea6ac05f6d10cb6653dbb3fd5`), from the owner's planning folder, `ferramentas/roteiros-de-21-11-noite/`, each checked by command against that folder's `SHA256SUMS` before use; the profile guarantees no network and no write into the reserve's folder, and nothing beyond, since it starts from `(allow default)`, and each run's temporary folder comes from the `TMPDIR` that the wrapper points at, not from the profile. That folder's README stays their source, with the empty diff between this profile and the one that ran in R. In P9 they come into `evaluation/`, with the reserve's folder as a parameter and no path that holds the owner's user name, and are tested again before the run with the same four probes, from that folder's `probes/`, against their expected outputs, so that the README shows how the run was isolated. The README's number is this first run's, by type, as counts. Each divergence gets a reason written by the owner, on this machine: a defect of the kit or of the generator. A defect of the generator is reported, not fixed in silence: the generator stays frozen, and a fixed one is a new version of the reserve, recorded. A run of the kit, fixed after looking at the divergences, on the same reserve, is marked "after seeing the reserve"; a new blind measure needs a new reserve. The divergences are never printed in the CI nor written to the repository.
- **After the run, in P10:** the reserve comes into the repository, through the gate, with its sha256 matching DECISIONS.md.

### 4.2 The earlier attempt's reserve (decision 17)

It stays archived in the attempt of 2026-11-17, with no copy; its sha256 is in DECISIONS.md. It and that attempt's two files about it, the brief to its writer and its record, stay unread. The why: it never had a generator (its own README left one for a later step, which never existed), so whoever wrote one now would decide what it measures; and it measured that attempt's promise, which has changed. So there are no separation rules, no selector of its cases and no line for cases without a generator; the README shows the blind number by type, from the new reserve only, and its "How it was made" says why the earlier one left.

### 4.3 The pre-mortem

The step went wrong. Why, from the most likely, each with its ready answer and who decides:

| # | Why it went wrong | The ready answer | Who decides |
|---|---|---|---|
| 1 | the agent is cut midway, by its ceiling or by the usage window | it wrote type by type; a second agent, without code, completes the coverage reading only what the first one wrote; no freeze before PASS | the orchestrator launches the second one, after telling the owner its model, effort and cost |
| 2 | the coverage comes back FAIL | the same as 1 | the same |
| 3 | the return leaks a case (an example in a doubt, a count per type) | stop; the orchestrator does not use the leaked part and records what appeared, the excerpt and its positions, as with line 50 of the earlier plan | the owner: whether the reserve still counts as blind, or a new one is written |
| 4 | the agent read something outside this repository and its folder | its list of the paths it read shows it; then the same as 3 | the owner |
| 5 | the generator has a defect, such as a "must block" case with a wrong check digit | its self-check should catch it before the freeze; if it shows only in the run, it is a divergence, reported as a defect of the generator (4.1) | the owner, in the divergence's reason |
| 6 | a case does not fit the interface: it needs a Git operation the interface cannot describe | it comes back as a doubt about a rule; the interface widens in this plan before P0, for everything | the owner, with the plan's new line |
| 7 | the reserve's folder is lost | its compressed copy in iCloud Drive, checked against the copy's sha256 in DECISIONS.md, then unpacked into the folder by command, with nothing listed or opened, and each file checked against its own sha256; lost before the copy, it is written again, at the same cost | the owner |
| 8 | someone reads it by accident before P9 | the orchestrator never searches `reserve/`, nor the machine folder as a whole (P5 reads only the corpus, in its own folder outside the machine folder, decision 39, and P8 only runs `gitleaks/`), nor the transcripts of the reserve's agents, but by the script of their paths (4.1), and it never resumes those agents; if a read happens, what appeared is recorded | the owner, as in 3 |
| 9 | the run shows many divergences that are defects of the generator | the blind number is weak, and the README says so, with the counts by reason | the owner |
| 10 | R uses much more than its estimate | the `/usage` redoes the account of the 4 weeks, before P0 | the owner: cut the scope or stretch the time |
| 11 | a fact behind an expected result changes after the reserve is written, such as a vendor's format or a regulator's list | the facts were checked before R, and the unconfirmed ones stayed out of its cases; a change after R makes a divergence that is neither the kit's nor the generator's, reported as such, in a line of its own | the owner |

**What can stop it midway, and what to do:** the usage window (the launch comes right after it resets); the ceiling of 90 minutes (the second agent); another session on this machine (the orchestrator asks the owner before the launch); the machine going to sleep (the owner keeps it awake during R).

**The questions to the owner,** in one block: the interview answered them (Q20, Q26, Q27 and Q31 to Q35), and none is left.

**What is already known about the step,** in one place:
- Of the attempt of 2026-11-17, this session saw only: lines 37 to 49 and 51 to 61 of its plan's piece A, the promise called 2A; lines 81 to 89 of its plan's part C; its decisions 8 and 9; the README of its `evaluation/` folder, except its line 7; its `reserve.sha256`; and the names of its files. The sha256 of its reserve, computed without opening it, matches the recorded one.
- Of line 50 of that plan, a command that showed the text around each "18" of the line printed these two excerpts, in Portuguese, as they appeared:

  ```text
    - *A nota de 18/11/2026, às 00h16, pelo `date`: esta 
   posta em dia com os 8 casos da decisão 18, a pedido do dono, pro portão não faz
  ```

  In English: "the note of 18/11/2026, at 00:16, by `date`: this ..." and "... brought up to date with the 8 cases of decision 18, at the owner's request, so that the gate does not ...". That is 135 of the line's 182 characters: positions 0 to 54 and 64 to 143 were seen, and 55 to 63 and 144 to 181 were not. No case and no expected result appeared, and the owner judged it no breach of the blindness. Since then, a search in that attempt's files returns only line numbers (decision 22).
- The owner does not recall having seen the earlier reserve's cases.
- Every agent launched in this account loads the account's own instructions, and may load its memory, which name the attempt of 2026-11-17, its folder and its reserve's file, and repeat the fragment of that attempt's line 50 recorded above, with no case and no expected result (R's pre-flight, 2026-11-21). The check of the reserve agent's paths shows whether it read anything of that attempt.
- The earlier reserve had 113 cases, written blind and frozen on 2026-11-17 at 23:17 (the projects' decision, 4.1), and never had a generator.
- What failed before in similar steps: the earlier reserve was written blind, but its measure depended on a generator not yet written, and so it was archived; and the base's skeptic used 211 thousand tokens against an estimate of 80 to 150 thousand ([skeptic/base.md](method/skeptic/base.md)): the agents' estimates run low.

### 4.4 The reserve agent's doubts (decision 27)

The reserve's agent returned 19 doubts, each a question about a rule, in words, with no value and no example ([R's record](method/R/report.md); its return, word for word, in [method/R/return.json](method/R/return.json)). The reserve keeps away from each edge they name, so no expected result of it depends on their answers: they shape the kit. Each of the first 18 is answered in the expectation of the step that implements its rule, before that step's code, by the owner, on the orchestrator's recommendation, and its answer becomes a line of section 2; the 19th, about the brief's limits, is answered in R's record. Before its run, P9 checks that all of them are answered, so that none is decided in silence by the code (decision 27).

| # | About | The question, shortened | Answered in |
|---|---|---|---|
| 1 | the context word | how its 40 characters are counted; where a whole word begins and ends beside `_`, `-` or a digit | P5 |
| 2 | the context word | a CSV or TSV header with `;`, with quoted cells or with more than the word in a cell; the word over another column | P5 |
| 3 | bare digits | a letter, `_` or `-` touching 11 or 14 bare digits or the 14 bare characters, or a dot or a comma and another digit after them; which neighbors make 14 characters bare | P5 |
| 4 | the numeric CNPJ | the date-and-time exception for a formatted CNPJ; a second of 60; 14 bare digits shaped like a date and time, with the word near them | P5 |
| 5 | the password assignment | its keys ignoring case, inside a longer name or between quotes; an unquoted value outside code and configuration; a shell script; a name that starts with `.env` with no dot after it | P4 |
| 6 | the password assignment and the URL with credentials | a quoted environment read; which markers pass in a URL; an empty user or password; a marker inside a longer value | P4 |
| 7 | the token | its prefixes ignoring case; a letter, a digit, `_` or `-` right before a prefix; each vendor's publishable key and documentation marker | P4 |
| 8 | the phone | the formatted forms beyond the plain ones; equal digits with or without the DDD | P5 |
| 9 | the private key | the line of a finding in a block over several lines; a header with no footer, a footer alone, the header's words without the dashes | P4 |
| 10 | the e-mail | reserved domains ignoring case; a bare `localhost`; the address inside a URL with credentials; the e-mail rule and the private terms on the author, the committer and the tagger; an e-mail on a trailer line not on the identities list | P5 and P6 |
| 11 | the home path | inside a relative path, inside a URL or in lowercase; the fixed list's names with case; a non-personal name under a Windows drive's `Users` | P5 |
| 12 | the file paths | a path read whole or name by name, for a value that holds a slash; the `.env` file's finding and what its `[<type>]` covers | P2 and P4 |
| 13 | review | the outcome when one file goes to review and another file, or the message, blocks; bytes that are not valid UTF-8; the rules on a file in review | P0, the outcome (2.4); P2, the rest |
| 14 | the findings | two hits of one type on one line; hits of two types on one line | P0 (2.4) |
| 15 | the private terms | where a `word:` term's word ends; a comment line that starts with spaces, and the spaces around a term; a term in a tag's message, in a tag's name and in the identities file outside its exact strings; a missing list under `private_terms = "required"`; a list of comments and blank lines only | P6 |
| 16 | the identities | comment and blank lines, and a malformed line as a configuration error; case in names and e-mails; a trailer outside the last paragraph or in another case; a trailer in a tag's message; a name or an e-mail that Git changes when it records it | P6 |
| 17 | the tag | a rule on an annotated tag's name | P6 |
| 18 | the configuration | what `.privacy-kit/config.toml` accepts; an exception's keys, and where its matched excerpt begins and ends | P2 and P6 |
| 19 | the brief's limits | the agent's shell helpers (`cd`, a `time` prefix, `ls` piped to `grep -c`), which read and wrote nothing outside its folder | answered in R's record: within the brief's purpose, and a later brief names them |

**Against the reserve's contract, for P9** (2026-11-22, at P0's expectation): R's report does not say how the reserve marks its findings or its outcome; the reserve's brief does ([method/briefs/reserve.md](method/briefs/reserve.md), lines 41 and 75 to 84): a finding is its types, place, path and line, counted once by them; an outcome is pass, review or block, with no exit code; and it kept the edges of doubts 13 and 14 out of the cases (its line 31). So, when the reserve opens, P9 checks that no case both blocks and goes to review; and the reader (P1) compares the findings by their pairs of place, path, line and type, so that how the hits of one line are grouped (doubt 14) moves no case's result.

## 5. The cost (decision 19)

| Agent | Model and effort | When | Estimate, in tokens |
|---|---|---|---|
| the interview's fact researcher | Sonnet 5.5, medium | during the interview | it used 80 thousand |
| the plan's skeptic | Opus 5.5, high | before the owner saw the plan | 150 to 300 thousand; it used 153 thousand |
| the fact researcher before R | Sonnet 5.5, medium | before R | 100 to 150 thousand; it used 93 thousand |
| R's pre-flight | Opus 5.5, high | before the reserve's agent | 60 to 120 thousand; it used 128 thousand |
| the reserve's agent | Opus 5.5, max | R | 150 to 300 thousand; it used 337 thousand |
| a second reserve agent, only if the first is cut | Opus 5.5, max | R | up to 150 to 300 thousand; not needed |
| the blind reviewer, 6 times, read only, in a worktree of its own, applying the patch by its sha256 | Opus 5.5, high | P2, P3, P5, P6, P7, P9 | 480 to 900 thousand |
| the checker of the small changes, at each session's close, 12 to 14 times | Sonnet 5.5, high | each session | 438 to 888 thousand: the plan session's used 108 thousand, against 30 to 60, and the other 11 to 13 at 30 to 60 each; R's session's used 163 thousand (below) |
| the leak skeptic, read only | Opus 5.5, max | P10 | 250 to 400 thousand |

**The sum, recounted (estimate):** from 1.70 to 2.93 million tokens without the second reserve agent, and up to 3.23 million with it, counting at what they used the interview's researcher (80 thousand), the plan's skeptic (153), the researcher before R (93) and this session's checker (108). This session's checker passed its estimate by 1.8 times, because the session's small changes were not small (the approval's adjustments and the facts' record): the checkers' estimate may run low, and the owner's `/usage` after the reserve redoes the account (decision 19). Before the approval, without the two researchers, it was from 1.45 to 2.71 million, and up to 3.01 million. That passes the 1.0 to 1.8 million of the interview (Q28), and its top passes the ceiling of 2.5 million. The interview's sum left out the plan's skeptic and R's pre-flight, counted fewer checkers than one per session, and had the leak skeptic at high, not max; and the base's skeptic passed its own estimate by 40%. **The ceiling is 3.2 million tokens,** raised by the owner at the approval, keeping every check (decision 19, its note); the sum fits in it, except if a second reserve agent is needed and everything runs at the top of its estimate (3.23 million), which the stop rule catches. The option discarded: keeping 2.5 million and having the reviewer's brief also cover its session's small changes, instead of a separate checker in the sessions that have a reviewer (then 5 to 6 checkers, one per session without a reviewer, 150 to 360 thousand, and the sum, as counted before the approval, 1.24 to 2.23 million, or up to 2.53 million with the second reserve agent).

**After R** (2026-11-21, at 22:45, by `date`): R's pre-flight used 128 thousand tokens and the reserve's agent 337 thousand, past the top of their estimates by 7 and 12%, and no second agent was needed. Counting them at what they used, the sum is from 1.96 to 2.98 million tokens (estimate), within the ceiling of 3.2 million. The owner's `/usage` redid the account of the 4 weeks (decision 19, its note of 22:45). At the session's close, its checker used 163 thousand tokens, against 30 to 60, after the plan session's 108: the checkers' estimate is wrong for the second time. Re-estimated at 100 to 170 thousand each, from those two (estimate), the 11 to 13 checkers left would bring the sum to 2.89 to 4.57 million, past the ceiling at its top; how the checks go on is the owner's question at the next session's start ([AGENTS.md](../AGENTS.md), 1.4; [STATUS.md](STATUS.md)).

**At P0's start** (2026-11-22, at 19:34, by `date`): the owner chose one checker per session with a narrow brief (decision 19, its note): it lists only the session's diff and the lines it cites, the mechanical part goes by script before it, and its estimate is computed before each launch from the bytes it lists, by a line fitted on the three checkers so far (about 41 thousand tokens plus 0.37 per byte; estimate). At 80 to 130 KB per session (estimate), 71 to 89 thousand each, for the 11 to 13 sessions left, P0 to P10; the sum, 2.57 to 3.52 million (estimate). **The ceiling rises to 3.6 million tokens.**

**At P0's close** (2026-11-22, at 20:04, by `date`): its checker, with the narrow brief, used 123,777 tokens against 86 to 91 thousand computed: 1.36 times the top, within the stop rule ([method/skeptic/session-p0-checker.md](method/skeptic/session-p0-checker.md)). Refitted on the four checkers (about 62 thousand tokens plus 0.30 per byte, missing each by up to a quarter; estimate), a session's checker costs 87 to 102 thousand, and the sum, with P0's at what it used and the 10 to 12 left, is 2.79 to 3.71 million (estimate): past the ceiling of 3.6 million at its top, by 0.11. The owner kept 3.6 million, with the projection redone at each close (decision 19, its note of 20:22).

**At P1's close** (2026-11-23, at 06:10, by `date`): its checker used 165,995 tokens against 102,945 to 107,445 computed, past 1.5 times the top, the third time the checkers' estimate passed it; the owner decided that the checker counts nothing by hand, and checks each number of the records against its script's output (decision 34). With the line as it is, the projection is 3.03 to 3.95 million (estimate, by script): its midpoint, 3.49, below the ceiling of 3.6 million, its top past it; if the sum measured, 1,440,761 tokens now, reaches the ceiling before the last session, the question goes back to the owner.

**At P1c's close** (2026-11-23, at 09:44, by `date`): its checker used 96,937 tokens against 87,033 to 91,533 computed, 1.06 times the top, so decision 34 closes. With it and the extra reads of the plan's estimates in decision 32's unit, the projection is 3,110,760 to 4,130,929 tokens (estimate, by script), its midpoint 3,620,844, past the ceiling of 3.6 million by 20,844; the owner keeps the ceiling until P2's close, which measures the first reviewer (decision 36). The sum measured: 1,537,698.

**At P2's close** (2026-11-23, at 21:04, by `date`): the first blind reviewer used 168,284 tokens against 113,977 to 170,966 computed from the bytes its brief lists, by the checkers' line, 0.98 times the top ([method/P2/review.md](method/P2/review.md)); its checker used 166,272 against 122,707 to 127,207 computed, 1.31 times the top ([method/skeptic/session-p2-checker.md](method/skeptic/session-p2-checker.md)). The sum measured: 2,023,220. The projection, 3,451,220 to 6,426,116 tokens, its midpoint 4,938,668, passes 3.6 million (estimate, by script); **the ceiling becomes the week** (decision 44): the kit's sessions take at most 60 points of each week of the Pro plan, the projection being 7 to 52 a week (estimate); the tokens stay measured and projected at each close, and an agent past 1.5 times its computed estimate still stops.

**At P5's close** (2026-11-25, at 20:51, by `date`): the blind reviewer used 203,473 tokens against 160,383 to 240,575 computed from its brief's bytes, 0.85 times the top ([method/P5/close-checks.txt](method/P5/close-checks.txt), 1). **The kit has no weekly limit of its own** (decision 59): the account is on the Max plan, the portfolio's alone; what keeps braking is decision 57's date, checked by the projection at each close, each step's size ceiling, each agent's stop at 1.5 times its top and the trigger per session; the points and the tokens stay measured, as information.

- **The main session:** 11.5 to 13.5 sessions (section 3), at `/effort xhigh`, and at max for the plan and for R.
- **The owner's usage windows:** the tokens do not say how many windows they eat; after the reserve's agent, the owner sends `/usage`, and the account of the 4 weeks is redone by it.
- **Money:** none on the API, because the kit has no AI; gitleaks is free; the CI fits in the $12 included while the repository is private, and is free once it is public.
- **The stop rule:** a step past 1.5 times the top of its estimate stops, and the orchestrator says why.
- **The pre-flight and the pre-mortem:** a pre-flight with an agent only for a run that passes 30 minutes, and for R, whose agent's ceiling passes 1 hour (4.1); P9's pre-mortem is the orchestrator's, without an agent.

## 6. What the kit does not catch (the README's list, as this plan leaves it; P10 checks it against the code; decision 18)

- the deliberate bypass: `--no-verify`, which skips the three hooks; a text in base64, or obfuscated; a secret split over several lines or strings;
- a password written without quotes outside a configuration file or a shell script, as in a README or a commit message (decision 53);
- a password after `=>` with a bare name as its key, as in Perl's hash, which is the form of a one-parameter arrow function (decision 60);
- a name and an address in free text, which have no reliable pattern;
- the content of an image, a PDF or a binary: it goes to review, but is not read;
- the session records: the kit has no session extractor, because no session transcript is published;
- Windows, because no test runs there;
- the private terms in the CI, which does not have the list;
- the tokens outside the six vendors' formats: the others are the baseline's job;
- the data invalid by construction (a wrong check digit, a reserved domain, a DDD outside the list), on purpose;
- the landline written as ten bare digits;
- a phone written as 11 bare digits whose number starts with 6, 7 or 8: the bare rule keeps only a DDD followed by 9;
- a token whose body is shorter than the kit's rule (2.2);
- a real CNPJ shaped like a date and time, written as 14 bare digits with no `cnpj` near it: the accepted loss, about 1 in 2,000 real CNPJs (estimate; decision 56);
- a value glued to a letter or to `_`, such as `cpf` followed right by its digits (decision 56);
- in the branch with the context word, a word in the plural (`cpfs`, `telefones`), which the fixed list does not hold, and a CSV cell between quotes with a line break inside, which shifts its row's columns (decision 56);
- a phone with a dot as its separator, or with a carrier's trunk prefix; and the 12-digit form with no `9` after the DDD, as unofficial WhatsApp libraries also keep a Brazilian number (chosen by length, not by DDD), when its eight digits do not start 2 to 6 (decision 56, its note of 2026-11-25);
- other countries' documents;
- changing a leaked key, or rewriting a history already published: the kit finds them, but neither changes nor rewrites;
- GitHub's layers, which are partial: its block looks only at the author of a push's most recent commit, and its secret scanning holds only on a public repository, and only for vendor keys.

## 7. What lives outside the repository

- **The machine folder,** `~/.local/share/privacy-kit/`: `provisional-hook/`, the provisional hook's source and its test, until P6 (decisions 29 and 49); and `reserve/`, the blind reserve, until P10, with its compressed copy in iCloud Drive (4.1). This machine has no Time Machine disk; the pinned installation, the baseline's binary and the corpus are rebuilt from their pinned sources.
- **The tools folder,** `~/portfolio-tools/privacy-kit/`, outside the machine folder, so that nothing installed, rebuilt or deleted lives beside the reserve: `venv/`, the pinned installation, with its pinned commit's sha beside it, and `gitleaks/`, the baseline's binary, from P8 (decision 48).
- **The provisional hook's script,** from P3 to P6, in `.git/provisional-hook/`, run as a hook set in the repository's Git configuration, beside the kit's hooks (decision 49).
- **The owner's private terms list,** `~/.config/privacy-kit/private-terms.txt`, used only through the check's command, never opened nor printed.
- **The attempt of 2026-11-17,** read only: nothing there is changed, moved or deleted. Its GitHub repository is never overwritten; it is renamed as an archive in P10, with the owner's ok, and deleted only with the owner's yes.
- **The planning documents,** with notes only with the owner's ok, the previous version kept apart: the projects' decision, 4.1, gets the floor of 3.13 for the four repositories and the earlier reserve archived.
- **The public corpus,** `~/portfolio-corpus/privacy-kit/`, outside the machine folder, so that no scan of the corpus passes through the reserve (decision 39).
- **The session notes,** `~/portfolio-notes/privacy-kit/`, outside the machine folder, so that no search of the notes passes through the reserve (decision 37).
- **The next session's prompt.**

## 8. To be validated inside the steps

The three facts that would change an expected result of the blind reserve were checked before R ([the record](method/facts-before-reserve.md)), and are not here.

- that the MEI's CNPJ may point to a person, at its source, before the README says it;
- how `--author` and `--amend` show to `git var` inside the pre-commit: a test, in P6;
- whether the worktrees share the hooks: validated in P3, by its case I10;
- whether gitleaks' `--redact` also covers its report file: a script, in P8;
- the macOS runner's rate, before any macOS runner in the CI.

## 9. What this plan adds beyond the interview

Each one can be changed at the approval:
- the plan's draft got a commit before its skeptic, and the fixes get a second one, so that the previous version stays in Git ([AGENTS.md](../AGENTS.md), 4.4);
- the per-repository setting lives in `.privacy-kit/config.toml`;
- the public corpus lives in the machine folder, as a fourth part, `corpus/` (moved outside it, to its own folder, by decision 39);
- a flag points the kit at another terms list, so that no test touches the owner's;
- the freeze is a committed sha256 file, with a test that fails when a frozen file changes, so that the code decides;
- the planted generator computes the check digits with its own code, not the detector's;
- the reserve's reader is written in P1, and tested on a stand-in generator of the same interface, written by the orchestrator;
- R's pre-flight, because the reserve agent's ceiling passes 1 hour;
- the reserve's generator carries a self-check, PASS or FAIL only, and the agent returns the list of the paths it read;
- each step's outputs go in `docs/method/<step>/`;
- the check of deleted tests and the mutants' script come in P0, so that every step uses them;
- the cost recount, with the ceiling the owner raised to 3.2 million (section 5);
- in 2.2: the length of each token's body, the kit's own rule, since no vendor but Slack states one;
- in 2.2, beyond the interview's words: `.env.sample` and `.env.template` besides `.env.example`, and the PEM, OpenSSH and PGP headers, as the earlier promise (2A) named them; and `.env*` and `.yml` among the configuration files;
- in 2.2: the context words and their rule (a whole word, on the same line and within 40 characters, or a CSV's or TSV's column header), proposed by the orchestrator when the owner asked for the list to be fixed in the plan; and, in 2.12, the corpus measured in P5;
- in 2.3: the patterns with no catastrophic backtracking, which the projects' decision, 4.1, and the earlier attempt's decision 9 already said;
- in 2.5: the terms list's path, the one that the manual check reads;
- in 2.9: the worktrees' commits going through the same hooks, tested in P3;
- in 2.11: the layout, with `tools/` holding the check of citations ([AGENTS.md](../AGENTS.md), 4.7);
- in 3: the owner's time, 1 to 2 hours per step (estimate);
- in 4.1: the reserve's agent reads only the promise (this plan's sections 1 to 3, 4.1 and 6 to 8, the method and the glossary), so that the quotes of the attempt of 2026-11-17 in this plan's 4.2 and 4.3, in the decisions and in the interview's record stay out of what it reads;
- in 4.1 and 4.3: the second reserve agent with the same model and effort as the first; the owner keeping the machine awake during R.
