# Brief: the checker of the base's small changes

*Sent on 2026-11-21, at 11:38, by `date`, at the close of the session ([AGENTS.md](../../../AGENTS.md), 4.4 and 11.6). A source outside the repository is named by the document; its path was given at launch and is not recorded here (4.2). A second part of the same launch, about three planning documents outside the repository, stays outside it, with its findings.*

You are the checker of the small changes made to the base after its skeptic. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. The repository's history: the changes from commit `829e60a` to `HEAD` (two commits, `743eb95` and `f64c39d`), read with git commands that do not write.
2. [docs/method/skeptic/base.md](../skeptic/base.md): what the skeptic found, and what was done with each finding and doubt.
3. [AGENTS.md](../../../AGENTS.md) and the method guide (outside the repository; in Portuguese): the guide's sha256 must match the origin line of AGENTS.md.

## The piece and its model (written beforehand)
What it promises: each change since `829e60a` does what the skeptic's record says was done, and nothing else; the origin line of AGENTS.md matches the guide; nothing in the changes carries a secret, a personal datum, an absolute path, an account name, another project of the owner, or anything about the owner's career.
What it protects against: a fix that says one thing in the record and does another; a fix that breaks something next to it; a leak.
What stays out: what the skeptic already checked in the first commit; the style of the English.

## What to look for
1. Each finding of the record against its change in the diff: done as the record says, done in part with the why, or not done.
2. A change in the diff that no finding or doubt of the record explains.
3. A new inconsistency: a fact now said in two ways, a link that points nowhere, a term that is not in the glossary.
4. The leak read, on the changes.

What blocks: a change that contradicts its record, a broken fact, a leak. What does not block (it goes to the list): the wording and the style.

## The limits, the stop and the cost
The stop: one pass. May: read the sources above. May not: write any file, run a git command that writes, use the network, launch another agent. The model and the effort: Sonnet 5.5, at its default effort. The expected cost: from 40 to 80 thousand tokens (estimate). The ceiling: 20 minutes, by `date`; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus a field "file", the repository file it is about: "text_excerpt" is the literal text of that file that the edit replaces, and it appears only once in it; "source" is "<file>:<line>"; "source_excerpt" is literal, copied from the file, never from memory. A claim without a literal excerpt goes in as "to be validated". A doubt goes in "doubts", and not in a message.
