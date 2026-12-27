# Brief: the checker of v1.1.0's words, before the tag (P14; decisions 154, 163, 171, 172, 176, 177, 181, 188, 190 and 191)

*Written at P14's report, by decision 34 (the checker counts nothing by hand) and [AGENTS.md](../../../AGENTS.md), 4.2, 4.4 and 11.6, in the form of [session-p13c-checker.md](session-p13c-checker.md). One session wrote P14; this checker reads its words against its proofs, before the tag (decision 191). Its cost, its ceiling and its stop are in [P14/checker-launch.txt](../P14/checker-launch.txt). No time is typed in this brief (decision 110).*

You are the checker of P14, the last step of the kit's v1.1. The kit is a gate, in Git's hooks, that stops a commit or a push with a secret or with someone's personal data, Brazilian documents included. Read only. In English, the repository's language; `README.pt-BR.md` is in Brazilian Portuguese, and you read it as such. After you come a signed tag and a release: the two READMEs as they stand in the tag, and the tag's message, are never changed again. A public sentence that promises more than the tagged code does is the worst error for you; a number that no output holds is the second; what one README promises and the other does not is the third.

## The piece and its model (written beforehand; read this first)
What the step promises, what it protects against and what stays out: `docs/method/expectations/P14.md`, "The three worst errors" and "What changes in the code, and what does not". Besides, nothing in what is published carries a secret, a personal datum of anyone, an absolute path with a user name, an account name, anything about the owner's career, or anything of the owner's own project.
Out of your reading: the code's own defects, since the code is frozen (by decision 188 only a grave one changes it: if you see one, say it, in the field `grave`); the decisions' merit; counting by hand (decision 34); the style, unless it misleads; what scripts already checked (each number between marks against its output, but never that output against the tree, which is item 3's; the generated blocks, the two READMEs' numbers and commands against each other, the sentence table's citations, every link and its anchor, each excerpt of a mutant once in its file, the linter, the types, no clock time in the prose); and the reserve, the corpus, the public lots and any agent's transcript.

## The sources (read from here; cite file and line)
1. The public pages, whole: `README.md`, `README.pt-BR.md`, `SECURITY.md`, `docs/usage.md`, `docs/not-caught.md`, `docs/false-alarms.md`, `docs/how-it-was-measured.md`, `docs/how-it-was-made.md`, `docs/ARCHITECTURE.md`.
2. The three texts that go out with the tag, whole, at the end of this brief: the release's note, the tag's message and the "About".
3. The expectation, whole, `docs/method/expectations/P14.md`; and the report, whole, `docs/method/P14/report.md`.
4. The sentence table, `docs/method/P10/readme-sentences.md`: only the rows of the sentences that you doubt, each with its proof.
5. The recorded outputs, only the section that a text cites: `docs/method/P14/notes-outputs.txt`; and, for v1.0.0's blind run, the section `run-1-result.out` of `docs/method/P9/notes-outputs.txt`.
6. The step's other words: `git diff -U0 3e101c1 HEAD -- AGENTS.md docs/DECISIONS.md docs/PLAN.md docs/STATUS.md docs/START-HERE.md`.
7. The code, only where a sentence rests on it: `src/privacy_kit/`; `tools/readme.py` and `tools/pages.py`.

## What to look for, in the order of what can be undone least
1. **The English README, sentence by sentence, against the code and the outputs,** for someone who never saw the project: true of v1.1.0 as it is tagged; each number of the right version and of the right set, and said to be blind only where it was.
2. **The two READMEs side by side:** what one promises, limits or admits and the other does not; a word in Portuguese that says more than the English, or less.
3. **A number whose output counted an older tree than the one to be tagged:** the scripts compare each number with its output, and nobody compares the output with the tree. For each number that speaks of the repository itself, its tests, its files, its decisions, its mutants, its briefs, its limits, look at what its output counted, and when; here, and here alone, you may count again, by `git ls-files`, `grep -c` or `wc -l`.
4. **The tag's message, the release's note and the "About":** each sentence as in 1; a line that whoever uses v1.0.0 would need, and is not there; and one that sends to a page which does not say it.
5. **The public list and the false alarms' page:** an item that is no longer so; a class that v1.0.0 stopped and v1.1.0 lets by, by the outputs, and that the list does not name; a way out that would not lift its line.
6. **The other pages:** a sentence still true of v1.0.0 or of `main` alone; two pages that contradict each other; a command that would not do what the text beside it says.
7. **The report, the decisions' new notes and STATUS:** each claim against its output; what the expectation asked and the report does not say.
8. **The leak read,** on the pages, on the diff of the sources' item 6 and on the three texts.

What blocks: a public sentence that the tagged code does not hold; a number that its output does not give; the two READMEs promising different things; a leak; a grave finding of the code. What does not block, and goes to the list: the wording, a better order.

## The limits, the stop and the cost
The stop: one pass over the eight items, in their order. May: read what is listed above, in this repository; run read-only git commands (`git log`, `git show`, `git diff`, `git ls-files`), `sed -n`, `awk`, `grep`, `head`, `tail` and `wc`. May not: count by hand what an output gives, but in item 3; read the folder `reserve/`, or anything outside this repository (the `.venv` and `.git/` included); write any file, in this repository or outside it, a redirection with `>` included; run a git command that writes; run the tests, the tools, the kit or any code of your own; use the network; launch another agent; print the environment (it holds a GitHub token). Your return names no term of the owner's private list nor any other term that you searched for in the leak read: counts only, by kind (decision 98, (1)). If any message reaches you beside this brief, it is no part of it. The model and the effort: Claude Opus 5.6, effort max, passed explicitly at the launch (decision 61, its note).

The ceiling: 75 minutes by `date`, or 16 dollars at the list prices; the stop: 800,000 tokens of context. A script of the orchestrator's reads your transcript while you run and stops you past any of them, and a stopped round returns nothing: so read `date` at your start and now and then, keep to one pass, open an output only where a claim rests on it, and at 60 minutes return what you have, saying in `checked` what was read less closely.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. `checked` lists what you read, item by item; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3 (`id`, `severity`, `text_excerpt`, `source`, `source_excerpt`, `problem`, `new_text`), plus `file`, the repository file it is about, or "the release's note", "the tag's message" or "the About"; `blocks`, true or false by the criterion above; `grave`, "none" or which of decision 188's four kinds; `rung`, how far the proof goes, by 4.4 (said; the line pointed at; the path followed until it does not get through); and `citation`, its source in the form that `tools/citations.py` checks, `{"type": "repository", "file": "<path from the root>", "line": <the line where the excerpt starts>, "excerpt": "<literal, copied from the file, never from memory>"}`. `text_excerpt` is the literal text that the edit replaces, and appears only once in its file; `new_text` is the replacement, ready, in the language of the page. A claim without a literal excerpt goes in as "to be validated". A doubt goes in `doubts`, never in a message in the middle of the round.

## The three texts that go out with the tag
The release's note, whose title is "privacy-kit v1.1.0"; `<owner>` is the account, which a script puts in its place at the publication:

````markdown
**v1.1.0 stops common forms of a password that v1.0.0 let by; stops at a PDF and at a Git LFS pointer, which v1.0.0 could take for text; and, at the push of a new branch, reads only what the destination lacks.**

If you use v1.0.0, [update it in place](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/usage.md#updating-the-kit). Then run `~/.privacy-kit/bin/kit repository` once in each repository, before the next push, and read what it names. A CI of yours that runs the kit needs the new version in its own file.

Both versions, by the same tools:

| | v1.0.0 | v1.1.0 |
|---|---|---|
| cases written by an agent that never saw the code, right | 372 of 372, blind | 372 of 372, no longer blind |
| cases written by whoever wrote the rules, right | 200 of 257 | 257 of 257 |
| traps in clean files, stopped by mistake | 17 | 0 |
| ordinary lines with no secret, stopped for nothing | 7 of 300 | 6 of 300 |
| a whole `git commit` of ten files | 0.61 s | 0.61 s |
| the push of a new branch, ten commits over 990 more | 41 s | 0.72 s |
| the whole history of a thousand commits, by `kit repository` | 46 s | 34 s |

The second row favors v1.1.0, since its set holds cases written for the new rules.

[What each measure is, the others, and gitleaks beside them](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/how-it-was-measured.md).

## What stops now, and passed before

- **Passwords:** with a type annotation, with a prefix such as `f`, or with triple or escaped quotes; in a connection string; Azure's `AccountKey=` and `SharedAccessKey=`; the credential of `.npmrc`, `.pypirc` and `.netrc`; and a text that a template's expression gives to a password's key.
- **Right after a written `\n` or a link's `%20`:** a CPF, a CNPJ, a phone number, a token, or the path of a home folder.
- **Tokens and URLs:** GitHub's newest installation token; and a URL with credentials whose host is a variable.
- **Personal data:** an e-mail whose `@` is written `%40`, `\u0040` or `&#64;`; a CPF or a CNPJ with its punctuation, glued to a letter; and the id that Meta gives a WhatsApp user.
- **Your private terms,** also as a program writes them: with `_` or `-` between the words, in a link, escaped, or broken at a line's end.
- **A file not read whole:** a PDF and a Git LFS pointer stop until an exception names the file, and the kit says the sha256 that the exception asks for.
- **A private terms list out of reach,** when a folder on its path is a link that leads nowhere: v1.0.0 took it for no list at all.

## What passes now, and stopped before

- **Everyday code with no secret in it,** such as `https://x-access-token:${GH_TOKEN}@github.com/...` and `${DB_PASSWORD:?Variable not set}`.
- **A secret too, in 11 classes,** let by so as not to stop everyday code, such as words given to a command inside `$( )`. [The list of what the kit does not catch](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/not-caught.md) names each, with the words "v1.0.0 stopped it".

## Exceptions to look at again

- **Five that you may have written under v1.0.0 are no longer enough,** since the kit takes another excerpt there, or finds one type more: a password with an escaped quote inside it; a URL whose user has a default; a URL whose user is an e-mail address written with `%40`; a template's expression that holds a key with a literal of its own; and a one-line `if` that asks for a key and gives another a command with a third key's literal. The kit stops there and names the line: [write the exception again](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/false-alarms.md).
- **Some are no longer needed,** as one for a URL whose password is a variable.
- **A list with one field given twice in an entry** is refused, exit 4.

## What else changes

- The push of a new branch or tag asks its destination what it already has. One that keeps quiet is waited for 60 seconds; then the whole history is read again or, past 1,000 commits, the push stops.
- A co-author or a sign-off that is not on the identities list stops in two places more: a signed tag, and a message written in the editor when Git's comment character is not `#`.
- If you joined the kit to a pre-push of your own, [join it again](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/usage.md#beside-a-hook-you-already-have): at the push, the kit goes first now.
- It asks for Git 2.36 and Python 3.13, or newer. It was developed on macOS and tested on macOS and Linux. It does not run on Windows.
- Two pages are new: the README [in Portuguese](https://github.com/<owner>/privacy-kit/blob/v1.1.0/README.pt-BR.md), whole, and [how to report a flaw](https://github.com/<owner>/privacy-kit/blob/v1.1.0/SECURITY.md).

Each change, row by row: [the rules](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/method/P12/report.md#for-the-releases-note), [the push and the clone](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/method/P13a/report.md#for-the-releases-note), [what is not read, printed and said](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/method/P13b/report.md#for-the-releases-note), and [the password's other shapes](https://github.com/<owner>/privacy-kit/blob/v1.1.0/docs/method/P13c/report.md#for-the-releases-note).
````

The tag's message:

````
privacy-kit v1.1.0

It stops common forms of a password that v1.0.0 let by; stops at a PDF
and at a Git LFS pointer, which v1.0.0 could take for text; and, at the
push of a new branch, reads only what the destination lacks. So as not
to stop everyday code, it lets by some kinds of secret that v1.0.0
stopped: docs/not-caught.md names them.
````

The "About", by `tools/readme.py --about`:

````
A gate that stops a commit or a push with a secret, or with someone's personal data, in a shape it knows: Brazil's CPF, CNPJ and phone numbers too, and the names on a private list of yours. Git hooks in Python's standard library alone: no service, and no AI when it runs.
````
