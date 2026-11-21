# Brief: the skeptic of the base

*Sent on 2026-11-21, at 11:00, by `date`, at the end of the base step. A source outside the repository is named by the document; its path was given at launch and is not recorded here ([AGENTS.md](../../../AGENTS.md), 4.2). A second part of the same launch, about two planning documents outside the repository, stays outside it, with its findings. The links to the repository's files were added after the launch, by the skeptic's finding S-12; the text is otherwise as sent.*

You are the skeptic of the base of this repository. Read only. In English, the repository's language.

## The sources (read from here; cite file and line)
1. [AGENTS.md](../../../AGENTS.md): the English version of the method guide. Its first lines carry the guide's sha256; sections 0 to 11 and 13 are the translation, and section 12 is filled in for the kit.
2. The method guide (outside the repository; in Portuguese): the text that [AGENTS.md](../../../AGENTS.md) translates. Its sha256 must match the one in [AGENTS.md](../../../AGENTS.md).
3. The projects' decision, section 4.1 (outside the repository; in Portuguese): the source of section 12 of [AGENTS.md](../../../AGENTS.md).
4. [docs/GLOSSARY.md](../../GLOSSARY.md): the terms chosen for the translation.
5. [README.md](../../../README.md), [docs/DECISIONS.md](../../DECISIONS.md), [docs/STATUS.md](../../STATUS.md), [docs/START-HERE.md](../../START-HERE.md), [docs/method/](../) (with its three READMEs), [.gitignore](../../../.gitignore) and [LICENSE](../../../LICENSE): the rest of the base.

## The piece and its model (written beforehand)
What it promises: [AGENTS.md](../../../AGENTS.md) says in English what the method guide says in Portuguese, with nothing added, cut or changed in meaning, except section 12, which says about the kit what the projects' decision, 4.1, says, and nothing else; the terms are the glossary's; the records follow [AGENTS.md](../../../AGENTS.md), sections 5 and 11.4; nothing in the base carries a secret, a personal datum, an absolute path, an account name, another project of the owner, or anything about the owner's career.
What it protects against: a method that drifts from its source in the translation; a section 12 that promises what 4.1 does not, or leaves out what it does; a record in the wrong place or format; a leak.
What stays out: the style of the English, when it does not change the meaning; the plan and the code, which do not exist yet.

## What to look for
1. [AGENTS.md](../../../AGENTS.md) against the guide, section by section: a sentence or an item added, cut or changed in meaning; a number, a section reference or a list that differs; a term translated in two ways, or not as the glossary says.
2. Section 12 against 4.1: a promise, a number or a limit that 4.1 does not give, or one that it gives and section 12 leaves out without saying why (what 4.1 leaves to the plan may stay out).
3. The records: a fact recorded in two places; a format that differs from [AGENTS.md](../../../AGENTS.md), 5 and 11.4; a link that points nowhere; a decision without the why or without what would reopen it.
4. The leak read: anything the model's promise above excludes.

What blocks: a change of meaning in the translation, a wrong promise in section 12, a leak. What does not block (it goes to the list): the wording, the style, an English that could read better without changing the meaning.

## The limits, the stop and the cost
The stop: one pass. May: read the sources above. May not: write any file, run a git command that writes, use the network, launch another agent. The model and the effort: Opus 5.5, at the maximum effort. The expected cost: from 80 to 150 thousand tokens (estimate). The ceiling: 25 minutes, by `date`; past it, return what you have.

## What to return
One JSON object, and nothing else: `{"checked": [...], "findings": [...], "doubts": [...]}`. "checked" lists what you read, file by file; an empty list of findings counts only with it. Each finding follows [AGENTS.md](../../../AGENTS.md), 11.3, plus a field "file", the repository file the finding is about: "text_excerpt" is the literal text of that file that the edit replaces, and it appears only once in it; "source" is "<file>:<line>" (a repository file by its path from the root; a document outside by its file name); "source_excerpt" is literal, copied from the file, never from memory. A claim without a literal excerpt goes in as "to be validated". A doubt goes in "doubts", and not in a message.
