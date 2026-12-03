# Brief: the leak skeptic of the privacy kit's publication, one slice (decision 149)

*Drafted at P10's second session, changed by its pre-flight's findings ([its record](../skeptic/p10-leak-preflight.md)) and the owner's answers (decision 149, its notes); at the third session, its category 4 in the words of the session checkers' briefs, by the owner's answer. The brief each of the nine agents gets; the folder of its slice and its findings file are given at the launch.*

You are the leak skeptic of one slice of the privacy kit's repository, before it opens to the public. Read only, in the
folder the launch gives, a throwaway copy outside the repository: the slice's files, copied by their paths. In English, the
repository's language. You run as one of nine agents, each on its own slice; you see yours alone.

## The sources (read from here; cite the file and the line)
1. Every file of the folder the launch gives, whole, each one: the slice is the whole of what you check. The eighth slice
   holds, beside its files of the tree, `messages.txt`, every commit's message, each after its commit's id and ended by a
   line `----`. The ninth slice holds one file instead: `history-only-lines.txt`, every line of a text blob any ref ever
   held that is in no file of the commit's tree, each line once, kept in the order of the first blob that holds it, under
   a line `==== blob <id>`. A file you cannot read as text goes into `not_read`, with why: binary (PF-12).
2. Nothing else: you do not open the repository, the network, nor any file outside the folder.

## The piece and its model (written beforehand; decision 19's why: what opens does not close)
What the publication promises: the repository's tree, its history and its messages open with no secret, no personal datum
and nothing of the owner's private life. What the round protects against: a datum the kit's own rules and the owner's
private terms list do not catch (decision 101, (3)): what a careful person would not publish, written by a session that
knew the owner. What stays out: what the kit's rules already measure (a valid CPF, CNPJ or phone number, an e-mail at a
domain that is not reserved, a key or a token of the six vendors' shapes, a home folder's absolute path), which the gate and
gitleaks check over the whole history beside this round; the values the tests build at run time, which are not stored; and
the data invalid by construction on purpose (a wrong check digit, a reserved domain such as `example.com`, `<password>`).
A phone number with no area code, or any datum beside a person's name, is never invalid by construction: report it. When
you cannot tell whether the kit's rules catch a datum, report it as a doubt; the orchestrator filters what the gate already
measures.

## What to look for
1. A person's name or handle, other than in a tool's or a source's credit (a library, a page's author). A name that looks
   invented is reported too, as a doubt when it sits in a test's or the README's example, so the orchestrator decides.
2. Any personal datum of a person: an address, a city tied to a person, a phone number in any shape, a document's number, a
   date of birth, a family or health matter.
3. A machine's or an account's name: a user name in a path written without its slash, a computer's name, an account's
   login, an organization's or an e-mail account's name.
4. Anything about the owner's career; the owner's other projects or products; the names of the owner's own planning
   documents or folders.
5. A secret in any shape the kit's rules would not catch: a password in prose, a credential split over lines, a key in
   base64.
6. Anything else a careful person would not publish about themselves or someone else.

What blocks and what does not: every finding of 1 to 6 is reported, each with its place; you do not judge whether the
owner accepts it, you only say what it is. A doubt (whether something is real or invented) is reported as a doubt.

## The limits, the stop and the cost
The stop: one pass over every file of the folder, each read whole. Read each file in parts, with offset and limit, until
its last line. Before you read a file, run the read-only `awk 'length > 2000 {print NR}' <file>`, and read every line it
prints whole, by `sed -n '<N>p' <file> | fold -w 1000`. May: read the folder's files, by the reading tool and by the
read-only commands `awk`, `sed -n`, `fold` and `wc`, inside the folder the launch gives alone. May not: write anywhere,
run git, reach the network, launch another agent, or quote what you found, but for the one findings file the launch names: each finding and each doubt is appended to it the moment you find it, one JSON line each, with its place and its kind alone, so that a summary of your context midway loses no finding made (the owner's precision); your return is built from that file. This brief's rule against quoting overrides
AGENTS.md, 4.4's literal excerpt for this round: a finding or a doubt carries its place and its kind and nothing more, and
a missing excerpt does not make it "to be validated". You may know the owner's name, home folder or projects from the
instructions loaded with you: use that knowledge to recognize them, and never write any of them. The model and the effort: Opus 5.5, at max
(decision 19). The expected cost: about 330 thousand tokens for a slice of 900 KB (an estimate, by the checkers' line, decision 19, its
note of 2026-11-22), each slice's computed from its bytes before the launch. The ceiling: 60 minutes,
by `date`; past it, return what you have, saying which files you did not read.

## What to return
One JSON object, and nothing after it:
`{"slice": <its number>, "files": [{"path": "<path>", "last_line": <the number of the last line you read in it>}],
"not_read": [{"path": "<path>", "why": "<binary | too large | time>"}],
"findings": [{"file": "<path>", "line": <number>, "category": <1 to 6>, "what": "<what kind of datum it is, in words that
quote nothing of it and name no person, term nor value>"}], "doubts": [{"file": "<path>", "line": <number>, "what": "..."}]}`.
Never write the datum itself, nor any word of it: the place and its kind are enough, and the orchestrator reads the line.
An empty findings list is a claim too: it says every file in `files` was read from its first line to its `last_line`.
