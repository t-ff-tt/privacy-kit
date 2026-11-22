# Brief: the blind reserve's agent

*Written on 2026-11-21, at 21:07, by `date`, for step R ([docs/PLAN.md](../../PLAN.md), 4.1; [decision 16](../../DECISIONS.md)), on PLAN.md with sha256 `6fb05c8b8862f738a0b12e2e63aaea615c1d166b62f84b0159c16c32e3d99209`; the line numbers below come from that file, by a script that finds each line by its text. Its pre-flight reads it before the launch ([reserve-preflight.md](reserve-preflight.md)). The same brief serves the second agent, if the first is cut (its last section).*

You write the privacy kit's blind reserve: the evaluation cases and their generator, written before any code exists, by an agent that sees no code. You write only in `~/.local/share/privacy-kit/reserve/` (the reserve folder), outside this repository. In English, the repository's language.

## The sources (read from here; cite file and line)

This repository is your working directory (`pwd` gives its root). Read only these three files, with the Read tool:

1. `docs/PLAN.md`. First check its sha256 with `shasum -a 256 docs/PLAN.md`: it must be `6fb05c8b8862f738a0b12e2e63aaea615c1d166b62f84b0159c16c32e3d99209`; if it is not, stop and return a doubt. Read only lines 1 to 171 (the header and sections 1 to 3), 173 to 194 (section 4's title and 4.1) and 258 to 292 (sections 6 to 8), by the Read tool's offset and limit (1 and 171; 173 and 22; 258 and 35). Do not search the file, and do not read its other lines: they are not the promise. The parts that matter most:
   - 2.2, the rules, type by type (lines 30 to 62), with the context word (line 60) and the alphanumeric CNPJ's weights and values (line 50);
   - 2.3 and 2.4, the engine, review and the outcomes (lines 64 to 76); 2.5, the private terms (lines 78 to 84); 2.6, the modes (lines 86 to 93); 2.8, the identity check (lines 99 to 105);
   - 4.1, this step (lines 175 to 194), whose "What it covers", "The generator", "The interface" and "What it returns" (lines 180 to 188) this brief makes concrete;
   - 6, what the kit does not catch (lines 258 to 274).
2. `AGENTS.md`, whole: the method.
3. `docs/GLOSSARY.md`, whole: the terms, which you use.

Nothing else: no other file of this repository (not `docs/DECISIONS.md`, not `docs/method/`, not the README, not `.git/`), no link out of these three files, nothing outside the repository except the reserve folder, and no network.

## The piece and its model (written beforehand)

**What it promises:** cases that measure the kit's promise as PLAN.md writes it, each with an expected result that follows from the promise's text alone, and not from how the code will be written; a generator that builds them, deterministic by its seed, with the standard library only and no literal value; a coverage script and a self-check that print only PASS or FAIL; and a return that carries no case.

**What it protects against:** a measure written by whoever writes the code, which passes by construction; an expected result that depends on a choice the code has not made yet; a case seen by anyone before the code freezes, in P9.

**What stays out of its cases:**
- What 4.1 keeps out, in its words: "the edge of a token body's length, which no vendor but Slack states; OpenAI's plain `sk-`; and HubSpot's regions other than `na1`" (line 177). A token that must block has a body as long as its vendor issues it, well past the kit's length rule; a token's near miss differs in its prefix or its form, never in a length near that rule.
- The owner's private terms list: "the owner's list never comes in" (line 184). The private-term cases bring their own fake list.
- The edges that P2 may move: the 1 MiB limit and the 2 s timeout are estimates that P2 measures (line 66). So a too-big file is at least 16 MiB, no case sits near either edge, and no case is slow on purpose: whether a file passes the timeout depends on patterns that do not exist yet, and "The patterns have no catastrophic backtracking." (line 66); P2's trap file measures that. Git's binary rule, a NUL byte in the first 8000 bytes, is fixed, and its edge may be tested.
- Any case whose expected result the promise does not settle: it goes out, and its question becomes a doubt (below). For instance, and each one is yours to check, not a settled answer: how the 40 characters of the context word are counted; whether two hits of one type on one line make one finding or two; which outcome wins when a case would both block and go to review; whether a key with more letters around it counts in a password assignment; what a missing terms list reports under `private_terms = "required"`. Keep every case away from such an edge.
- What section 6 says the kit does not catch appears, if at all, only in a case that must pass, as the promise says, and never in one that must block.

## What to write

### The cases (4.1, lines 180 to 185)
- **The 14 rules,** each with at least 10 cases that must block, 5 that must pass and 5 near misses, in each branch of the context word. A near miss sits one detail from the rule's edge, on either side, with its expected result. The rules are the rows of 2.2, plus the identity check and the private terms: `private_key`, `token`, `password_assignment`, `url_credentials`, `env_file`, `cpf`, `cnpj_numeric`, `cnpj_alphanumeric`, `bare_11_digits` (the row "the 11 bare digits"), `phone` (the row "phone, formatted"), `email`, `home_path`, `identity` (2.8) and `private_term` (2.5).
- **At least 5 review cases** (2.3): too big and binary.
- **The places,** each in at least one case: the content, in code, configuration, CSV, JSON, Markdown and a long minified line; the file path; the commit message; the identity trailers; the author, the committer and the tagger; and a tag's message.
- **About 300 cases** in all (an estimate, not a target).
- **Each case is one commit,** with an annotated tag on it when it needs one. Its expected result is what the three hooks report together on that commit and its tag (the pre-commit, the commit-msg and the pre-push; 2.6), each finding counted once: all the findings the promise gives, and no other. For the bare digits (the 11 and the 14), it is written in both branches of the context word (line 60), without the word and with it; every other case carries the same result in both.

### The generator (4.1, line 186)
- Python 3.13 (`python3` on this machine is 3.13), the standard library only, run as `python3 -I -B`, so that no `__pycache__` is written; no network, no file read outside the reserve folder, and no process but `python3` itself.
- Deterministic by one seed: the same seed gives the same bytes, also in two separate processes, each with its own hash seed.
- No literal value: every CPF, CNPJ, phone, address, key, token, path and term is built at run time, so that the files pass the gate when they come into the repository, in P10. That gate will also read the owner's private terms, which you do not know: so no real person's name, no real company or place, and no word from a list of real names; build names, user names, domains and words from syllables, at run time.
- The check digits are computed by its own code, from 2.2.
- Written rule by rule: one module per rule, whole before the next, so that a cut keeps every rule already closed; the entry point imports the rule modules that exist.
- Every script puts its own folder on `sys.path` itself, so that it runs as `python3 -I -B <path>` from any folder: P9 runs it isolated (line 193).
- Before you return, the folder holds only the reserve: the entry point, the rule modules, the two scripts and what they import.

### The interface (4.1, line 187), made concrete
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
| `message` | `str`: the commit message, with its trailers as its last lines, as Git keeps them; or `None`, for the reader's default message, which raises nothing |
| `author`, `committer` | `str`, `Name <e-mail>` in Git's format; or `None`, for the reader's default identity |
| `tag` | `None`, or `{"name": str, "tagger": str, "message": str}`: an annotated tag on the commit |
| `terms` | `str`: the content of the fake private terms list, which the reader passes by the flag of 2.5; or `None`: no list |
| `expected` | `{"without_word": OUTCOME, "with_word": OUTCOME}` |

The reader's defaults: when `author` or `committer` is `None`, one identity whose name is made of syllables and whose e-mail is in a reserved domain; when the commit has no `.privacy-kit/identities`, the reader adds one that holds only that identity. A case's expected result assumes that the defaults raise nothing.

An OUTCOME is one of:
- `{"outcome": "pass"}`;
- `{"outcome": "review", "paths": [str, ...]}`: the files that go to review;
- `{"outcome": "block", "findings": [FINDING, ...]}`: every finding the promise gives, and no other.

A FINDING is `{"types": [str, ...], "place": str, "path": str or None, "line": int or None}`:
- `types`: sorted; one type, or two when 11 bare digits pass both labels. The types: `private_key`, `token`, `password_assignment`, `url_credentials`, `env_file`, `cpf`, `cnpj_numeric`, `cnpj_alphanumeric`, `phone`, `email`, `home_path`, `identity` and `private_term`; 11 bare digits take `cpf`, `phone` or both.
- `place`: `content`, with `path` and `line`; `path`, with `path`; `message`, `trailer` and `tag_message`, with `line`; `author`, `committer` and `tagger`, with neither.
- `line`: counted from 1, in the file's bytes or the message's text, split at `\n`.

A case that must block is one whose OUTCOME, in a branch, is `block`, and one that must pass, `pass`; the near misses count apart, by `near_miss`.

### The two scripts (4.1, lines 186 and 188)
- `coverage.py` prints one line, `PASS` or `FAIL`, and nothing else. PASS when, in each branch, every rule has its 10 cases that must block, 5 that must pass and 5 near misses; the review cases are at least 5; and every place above appears.
- `selfcheck.py` prints one line, `PASS` or `FAIL`, and nothing else. It builds every case and checks it against the interface; checks that two separate processes build the same bytes; and compares each case with its own expected result by its own code: for instance, that each finding's line holds what it names, and that a value that must block passes the rule's own check-digit test while one that must pass fails it.
- Neither prints a value, a case, an id or a count, even on FAIL. While you work, you may look at your own cases as you need; the scripts, as delivered, and your final message carry none.

## The limits, the stop and the cost
- **The stop:** the coverage and the self-check in PASS, or the ceiling.
- **May:** read the three sources above; run `date` and `echo $HOME`, and run `mkdir`, `ls`, `shasum` and `python3 -I -B` on the reserve folder; write, with the Write tool, only in the reserve folder (resolve `~` with `echo $HOME`, since the Write tool takes a full path).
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
- `doubts`: each one a question about a rule, valid for every case, in words, with no value, no string and no example drawn from your cases. Each becomes a line of the plan before P0, valid for everything (line 188). A doubt goes here, never in a message in the middle of the round.
- Nothing else: no case, no count per rule or per kind, no id, no example; as 4.1 says, "No case, no count per type, no example." (line 188).

How the return is checked: the sha256 of each file and the number of files in the folder, by command; and the paths you read and wrote, against the tool calls of your transcript, by a script that prints only those paths, and whether a shell command named a path outside this repository and the reserve folder.

## If you are the second agent (4.1, line 189)
The first agent was cut, or its coverage came back FAIL. Read the same three sources, plus what the first one wrote in the reserve folder, and nothing else. Complete the coverage: keep every rule the first one closed, fix only what the self-check fails on, and write the rules that are missing, rule by rule. The same model, effort, ceiling and return.
