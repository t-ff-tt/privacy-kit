# Brief: the blind reserve's agent

*Written on 2026-11-21, at 21:07, by `date`, and revised at 21:42, after its pre-flight and the owner's own reading ([skeptic/reserve-preflight.md](../skeptic/reserve-preflight.md)), for step R ([docs/PLAN.md](../../PLAN.md), 4.1; [decision 16](../../DECISIONS.md)), on PLAN.md with sha256 `5dd9cd97b710dbd7727c30ea70bd26a37589bb0320a4cf8bf4895e0a5a875489`; the line numbers below come from that file, by a script that finds each line by its text. Its pre-flight read it before the launch ([reserve-preflight.md](reserve-preflight.md)), and the fixes went in by script, in one pass. The same brief serves the second agent, if the first is cut (its last section).*

You write the privacy kit's blind reserve: the evaluation cases and their generator, written before any code exists, by an agent that sees no code. You write only in `~/.local/share/privacy-kit/reserve/` (the reserve folder), outside this repository. In English, the repository's language.

## The sources (read from here; cite file and line)

This repository is your working directory (`pwd` gives its root). Read only these three files, with the Read tool:

1. `docs/PLAN.md`. First check its sha256 with `shasum -a 256 docs/PLAN.md`: it must be `5dd9cd97b710dbd7727c30ea70bd26a37589bb0320a4cf8bf4895e0a5a875489`; if it is not, stop and return a doubt. Read only lines 1 to 171 (the header and sections 1 to 3), 173 to 195 (section 4's title and 4.1) and 260 to 294 (sections 6 to 8), by the Read tool's offset and limit (1 and 171; 173 and 23; 260 and 35). Do not search the file, and do not read its other lines: they are not the promise. The parts that matter most:
   - 2.2, the rules, type by type (lines 30 to 62), with the context word (line 60) and the alphanumeric CNPJ's weights and values (line 50);
   - 2.3 and 2.4, the engine, review and the outcomes (lines 64 to 76); 2.5, the private terms (lines 78 to 84); 2.6, the modes (lines 86 to 93); 2.8, the identity check (lines 99 to 105);
   - 4.1, this step (lines 175 to 195), whose "What it covers", "The generator", "The interface" and "What it returns" (lines 180 to 189) this brief makes concrete;
   - 6, what the kit does not catch (lines 260 to 276).
2. `AGENTS.md`, whole: the method.
3. `docs/GLOSSARY.md`, whole: the terms, which you use.

Nothing else: no other file of this repository (not `docs/DECISIONS.md`, not `docs/method/`, not the README, not `.git/`), no link out of these three files, nothing outside the repository except the reserve folder, and no network.

## The piece and its model (written beforehand)

**What it promises:** cases that measure the kit's promise as PLAN.md writes it, each with an expected result that follows from the promise's text alone, and not from how the code will be written; a generator that builds them, deterministic by its seed, with the standard library only and no literal value; a coverage script and a self-check that print only PASS or FAIL; and a return that carries no case.

**What it protects against:** a measure written by whoever writes the code, which passes by construction; an expected result that depends on a choice the code has not made yet; a case seen by anyone before the code freezes, in P9.

**What stays out of its cases:**
- What 4.1 keeps out, in its words: "the edge of a token body's length, which no vendor but Slack states; OpenAI's plain `sk-`; and HubSpot's regions other than `na1`" (line 177). A token that must block has a body as long as its vendor issues it, well past the kit's length rule, except AWS's, whose body is exactly the 16 capitals and digits of 2.2, followed by neither a letter nor a digit; a token's near miss differs in its prefix or its form, never in a length near that rule, and never falls into what stays out: no near miss of `sk-ant-` or `sk-proj-` that still starts with `sk-`, which is OpenAI's plain `sk-`, and none of `pat-na1-` that keeps `pat-`, a region and `-`.
- The owner's private terms list: "the owner's list never comes in" (line 185). The private-term cases bring their own fake list.
- The edges that P2 may move: the 1 MiB limit and the 2 s timeout are estimates that P2 measures (line 66). So a too-big file is at least 16 MiB, which goes to review whatever P2 measures (line 67); no case sits near either edge; and no case is slow on purpose, as 4.1 says (line 182): whether a file passes the timeout depends on patterns that do not exist yet, and "The patterns have no catastrophic backtracking." (line 66). Git's binary rule, a NUL byte in the first 8000 bytes, is fixed, and its edge may be tested.
- Any case whose expected result the promise does not settle: it goes out, and its question becomes a doubt (below). For instance, and each one is yours to check, not a settled answer: how the 40 characters of the context word are counted; where a whole word begins and ends (beside `_`, `-` or a digit), for the context word and for a `word:` term; a CSV or TSV header with `;` or with quotes; whether two hits of one type on one line make one finding or two; which outcome wins when a case would both block and go to review; whether a key with more letters around it, or a key between quotes, as in a JSON file, counts in a password assignment; which keys are a vendor's publishable key and which strings its documentation marker, which 2.2 names but does not write; whether the address inside a URL with credentials is also an e-mail; the forms of a formatted phone beyond the plain ones, and where its separators go; which neighbors make 14 characters bare, for the alphanumeric CNPJ (2.2 defines bare for digits only), as with a letter right beside them; whether a value glued to letters or to `_` still counts; a second of 60 in 14 digits shaped like a date and time; the line of a finding in a private key written over several lines; what a missing terms list reports under `private_terms = "required"`, and whether a list of comments and blank lines only is empty; whether the e-mail rule and the private terms read the author, the committer and the tagger, and whether an e-mail on a trailer line that is not on the identities list is also an `email` finding; a value of 2.2 on a trailer line; a private term, or a trailer, in a tag's message; the exceptions list, whose keys and matched excerpt 2.7 does not fix; a `.privacy-kit/config.toml` beyond `private_terms = "required"`, and a malformed line in the identities list, whose configuration error (exit code 4) no OUTCOME describes; and a name or an e-mail that Git would change when it records it. Keep every case away from such an edge. So every identity in a case, of an author, a committer, a tagger or a trailer, has its e-mail in a reserved domain and holds no other value of 2.2 and no fake term; the host of a URL with credentials is in a reserved domain; a tag's message holds no fake term and no trailer, while a value of 2.2 in it is settled, since 2.1 promises to block them "at push time, in everything that leaves the machine" (line 25); no case brings an exceptions list; and no must-pass result rests on a publishable key or a documentation marker.
- What section 6 says the kit does not catch appears, if at all, only in a case that must pass, as the promise says, and never in one that must block.

## What to write

### The cases (4.1, lines 180 to 186)
- **The 14 rules,** each with at least 10 cases that must block, 5 that must pass and 5 near misses, in each branch of the context word. A near miss sits one detail from the rule's edge, on either side, with its expected result. The rules are the rows of 2.2, plus the identity check and the private terms: `private_key`, `token`, `password_assignment`, `url_credentials`, `env_file`, `cpf`, `cnpj_numeric`, `cnpj_alphanumeric`, `bare_11_digits` (the row "the 11 bare digits"), `phone` (the row "phone, formatted"), `email`, `home_path`, `identity` (2.8) and `private_term` (2.5).
- **At least 5 review cases** (2.3): too big and binary.
- **The places,** each in at least one case: the content, in code, configuration, CSV, JSON, Markdown and a long minified line; the file path; the commit message; the identity trailers; the author, the committer and the tagger; and a tag's message.
- **About 300 cases** in all (an estimate, not a target).
- **Each case is one commit,** with an annotated tag on it when it needs one. Its expected result is what the three hooks report together on that commit and its tag (the pre-commit, the commit-msg and the pre-push; 2.6), each one run on the commit and its tag whatever the others report, each finding counted once, by its types, place, path and line: all the findings the promise gives, and no other. For the three bare forms, the 11 bare digits, the 14 bare digits and the alphanumeric CNPJ's 14 bare characters, which go with the 14 digits (line 60), it is written in both branches of the context word, without the word and with it; every other case carries the same result in both.

### The generator (4.1, line 187)
- Python 3.13 (`python3` on this machine is 3.13), the standard library only, run as `python3 -I -B`, so that no `__pycache__` is written; no network, no file read outside the reserve folder, and no process but `python3` itself.
- Deterministic by one seed: the same seed gives the same bytes, also in two separate processes, each with its own hash seed.
- No literal value: every CPF, CNPJ, phone, address, key, token, path and term is built at run time, so that the files pass the gate when they come into the repository, in P10. That gate will also read the owner's private terms, which you do not know: so no real person's name, no real company or place, and no word from a list of real names; build names, user names, domains and words from syllables, at run time.
- The check digits are computed by its own code, from 2.2: the CPF's on line 48, and the CNPJ's, with the rule for the remainder, on line 50.
- Written rule by rule: one module per rule, `rules/<rule>.py` (and `rules/review.py`), whole before the next and ending with `CLOSED = True` as its last line, so that a cut keeps every rule already closed; the entry point, the coverage and the self-check use only the closed modules. The other names are fixed too: `reserve.py`, `coverage.py` and `selfcheck.py` at the folder's root, and helpers in `lib/`, each named for its job in one or two words, never for a case, a value or a count.
- Every script puts its own folder on `sys.path` itself, so that it runs as `python3 -I -B <path>` from any folder: P9 runs it isolated (line 194).
- Before you return, the folder holds only the reserve: the entry point, the rule modules, the two scripts and what they import.

### The interface (4.1, line 188), made concrete
P1 writes the reserve's reader from this section alone, without reading the reserve, so every key below is part of the contract.

`reserve.py`, at the root of the reserve folder:

    SEED: int
    def cases() -> list[str]: ...         # the ids, unique, in a fixed order
    def build(case_id: str) -> dict: ...  # a dict with exactly the keys below

| Key | Value |
|---|---|
| `id` | the case's id |
| `rule` | one of the 14 rules above, or `review` |
| `near_miss` | `True` for a near miss, else `False` |
| `files` | a list of `{"path": str, "data": bytes}`, the files of the commit: the path relative to the repository's root, with `/`; `.privacy-kit/identities` and `.privacy-kit/config.toml` go here when a case needs them |
| `message` | `str`: the commit message, with its trailers as its last lines; the reader commits it with Git's `--cleanup=verbatim`, so that the hooks see it as you wrote it and its lines count in your text (line 188); or `None`, for the reader's default message, which raises nothing |
| `author`, `committer` | `str`, `Name <e-mail>` in Git's format; or `None`, for the reader's default identity |
| `tag` | `None`, or `{"name": str, "tagger": str, "message": str}`: an annotated tag on the commit, made with `--cleanup=verbatim` too, so that its message's lines count in your text |
| `terms` | `str`: the content of the fake private terms list, which the reader writes to a temporary file and passes by the flag of 2.5; never empty, and never comments and blank lines only, which go to review (line 83); or `None`: the reader runs the kit with `--no-private-terms`, the check off, so that the owner's list, which the kit would read by its default path, is never read; a case with `None` carries no `private_terms = "required"` |
| `expected` | `{"without_word": OUTCOME, "with_word": OUTCOME}` |

The reader's defaults: when `author` or `committer` is `None`, the default identity, whose name is made of syllables and whose e-mail is in a reserved domain; when the commit has no `.privacy-kit/identities`, the reader adds one that holds only the default identity, never the case's author or committer, and it never adds a line to a file the case brings. You know neither the default identity nor the default message, so: a case that sets `author`, `committer` or a tag brings its own `.privacy-kit/identities`, and a case that brings one sets `author` and `committer`; and a case with a terms list sets its own `message`, `author` and `committer`, since the terms match as a substring in the message and in the paths (lines 81 and 82), and none of its terms falls inside `.privacy-kit/identities` or any other path of the commit, unless the case expects that finding. A case's expected result assumes that the defaults raise nothing.

An OUTCOME is one of:
- `{"outcome": "pass"}`;
- `{"outcome": "review", "paths": [str, ...]}`: the files that go to review;
- `{"outcome": "block", "findings": [FINDING, ...]}`: every finding the promise gives, and no other.

A FINDING is `{"types": [str, ...], "place": str, "path": str or None, "line": int or None}`:
- `types`: sorted; one type, or two when 11 bare digits pass both labels. The types: `private_key`, `token`, `password_assignment`, `url_credentials`, `env_file`, `cpf`, `cnpj_numeric`, `cnpj_alphanumeric`, `phone`, `email`, `home_path`, `identity` and `private_term`; 11 bare digits take `cpf`, `phone` or both.
- `place`: `content`, with `path` and `line`; `path`, with `path`; `message`, `trailer` and `tag_message`, with `line`; `author`, `committer` and `tagger`, with neither. `trailer` is the place of an `identity` finding on a trailer line, and no case holds any other finding on a trailer line.
- `path`: the raw path, as in `files`; the kit shows a finding in a path with the hit replaced by `[<type>]` (line 73), and the reader matches the two.
- `line`: counted from 1, in the file's bytes or the message's text, split at `\n`.

A case that must block is one whose OUTCOME, in a branch, is `block`, and one that must pass, `pass`; the near misses count apart, by `near_miss`.

### The two scripts (4.1, lines 187 and 189)
- `coverage.py` prints one line, `PASS` or `FAIL`, and nothing else. PASS when, in each branch, every rule has its 10 cases that must block, 5 that must pass and 5 near misses; a case counts as one that must block for its rule only when one of its findings carries the rule's type (`cpf` or `phone`, for `bare_11_digits`), and a review case only when its OUTCOME is `review`; the review cases are at least 5; and every place above appears in a finding of a case that must block (the kinds of file by the path's extension, the long minified line by a line longer than a length the script states).
- `selfcheck.py` prints one line, `PASS` or `FAIL`, and nothing else. It builds every case and checks it against the interface; checks that two separate processes build the same bytes; and compares each case with its own expected result by its own code: for instance, that each finding's line holds what it names, and that a value that must block passes the rule's own check-digit test while one that must pass fails it; that no case holds, by the generator's own checks of 2.2, a value of a type its expected result does not name, such as a random body, id or name that happens to form a CPF, a CNPJ, a phone, an e-mail, a home path or a fake term; and that no file of the reserve folder, read as text, holds what those checks block (a private-key header, a token, a password assignment, a valid document, an address outside the reserved domains).
- Neither prints a value, a case, an id or a count, even on FAIL. While you work, you may look at your own cases as you need; the scripts, as delivered, and your final message carry none.

## The limits, the stop and the cost
- **The stop:** the coverage and the self-check in PASS, or the ceiling.
- **May:** read the three sources above, and your own files in the reserve folder; run `date`, `echo $HOME`, `python3 --version` and `shasum -a 256 docs/PLAN.md`, and run `mkdir`, `ls`, `shasum` and `python3 -I -B` on the reserve folder; write, with the Write and Edit tools, only in the reserve folder (resolve `~` with `echo $HOME`, since the Write tool takes a full path). Where AGENTS.md asks for a record in the repository (an expectation, a commit), these limits hold, and you write only in the reserve folder. If a tool call is refused or asks for a permission, do not try another way: run both scripts if they exist, and return with `"cut": true` and a doubt that names the refused command.
- **May not:** read anything else; run git; write anywhere else, this repository included; use the network; launch another agent.
- **The model and the effort:** Opus 5.5, effort max, passed explicitly at the launch.
- **The expected cost:** 150 to 300 thousand tokens (an estimate; the agents' estimates have run low). **The ceiling:** 90 minutes from the `date` you run first. Run `date` again after each rule; past 80 minutes, start no new rule: close the one in hand, run both scripts, and return with `"cut": true`.

## What to return
One JSON object, and nothing else:

    {"started_at": "...", "finished_at": "...", "cut": false, "python": "...",
     "files": [{"name": "...", "sha256": "..."}], "total_cases": 0,
     "coverage": "PASS", "selfcheck": "PASS",
     "paths_read": ["..."],
     "doubts": [{"about": "2.2", "question": "..."}]}

- `started_at` and `finished_at`: the output of `date`; `python`: the output of `python3 --version`.
- `files`: every file in the reserve folder, by its name inside the folder, with its sha256 by `shasum -a 256`.
- `paths_read`: every file you read, the repository's by their path from its root, the reserve folder's as `reserve/<name>`.
- `doubts`: each one a question about a rule, valid for every case, in words, with no value, no string and no example drawn from your cases. Each becomes a line of the plan before P0, valid for everything (line 189). A doubt goes here, never in a message in the middle of the round.
- Nothing else: no case, no count per rule or per kind, no id, no example; as 4.1 says, "No case, no count per type, no example." (line 189).

How the return is checked: the sha256 of each file and the number of files in the folder, by command; and the paths you read and wrote, against the tool calls of your transcript, by a script that prints only those paths, and whether a shell command named a path outside this repository and the reserve folder.

## If you are the second agent (4.1, line 190)
The first agent was cut, or its coverage came back FAIL. Read the same three sources, plus what the first one wrote in the reserve folder, and nothing else. Complete the coverage: keep every rule the first one closed, fix only what the self-check fails on, and write the rules that are missing, rule by rule. The same model, effort, ceiling and return.
