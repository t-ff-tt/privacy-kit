# Decisions

*Each decision carries the date, who decided, the why and what would reopen it ([AGENTS.md](../AGENTS.md), section 5; the template is in 11.4). A new decision goes in right away, numbered; what changes later goes in as a dated note below it, and not over it.*

1. **The kit restarts from scratch, in English, in this repository.** (2026-11-21, recorded at 10:16, by `date`; decided by: the owner; where: the session that created the base.)
- The why: an earlier attempt, of 2026-11-17, was written in Portuguese and against an older version of the method guide, and its history would have had to be rewritten before it could be opened. A new repository, started from the current guide and in English, costs less than translating and cleaning that one, and has a clean history by construction.
- What was discarded, and why: reconciling and translating the earlier attempt, the plan until 2026-11-20. It would carry the old guide and the old language into the history.
- What comes from the earlier attempt: only the blind reserve, copied without being opened and checked by its sha256 when the plan reaches it, and the decisions that the plan reviews and records here again. No code, no text and no history.
- When it is closed, and what would reopen it: closed with the base commit; nothing foreseen reopens it.

2. **Everything in the repository is in English; the README has a summary in Portuguese.** (2026-11-20, in the evening; recorded on 2026-11-21 at 10:35, by `date`; decided by: the owner; where: the projects' decision, section 1.)
- The why: the repositories are read in Brazil and abroad. The rule covers the names, the comments, the docstrings, the error messages, the tests, the commits, `AGENTS.md`, `docs/` and the README.
- The names of the records follow it: `DECISIONS.md`, `STATUS.md`, `GLOSSARY.md`, `START-HERE.md` and `docs/method/`, with `expectations/`, `briefs/` and `skeptic/` ([AGENTS.md](../AGENTS.md), 2.5).
- The briefs to the agents are in English too (the owner, 2026-11-21, at the start of the kit), because they live in `docs/method/briefs/` ([AGENTS.md](../AGENTS.md), 4.2 and 13).
- What was discarded, and why: the records in Portuguese, as in the earlier attempt; the README would be the only part a reader abroad could follow.
- When it is closed, and what would reopen it: closed; a change of the rule in the projects' decision would reopen it.

3. **The license is MIT.** (2026-11-18, in the afternoon; recorded on 2026-11-21 at 10:35, by `date`; decided by: the orchestrator, in the projects' decision, 4.1; the owner can change it.)
- The why: a published utility needs a license that lets others use it. The text of [LICENSE](../LICENSE) came from GitHub's licenses API, not from memory; only the year and the owner's full name, the same as the commit author's (decision 4), were filled in.
- What was discarded, and why: no license, which would leave the code with no permission to reuse it.
- When it is closed, and what would reopen it: closed; the owner's choice of another license.

4. **The commit author is the owner's full name with GitHub's noreply address, set in this repository only, before the first commit.** (2026-11-17, in the earlier attempt, its decisions 2 and 17, brought over by the projects' decision, 4.1; recorded on 2026-11-21 at 10:35, by `date`; decided by: the owner.)
- It is recorded ahead of the plan, unlike the other decisions brought over (decision 1), because the first commit needed it.
- The why: the author is written into every commit, and the noreply address keeps any personal address out of the history. It is set in the repository's own configuration, because a machine's global configuration may hold another address. GitHub attributes the commits made with this address to the owner's account (checked through GitHub's API on 2026-11-21, on the earlier attempt's commits).
- What was discarded, and why: the global configuration, for the reason above; setting it later, when the history would already hold the other address.
- When it is closed, and what would reopen it: closed; a change of account.

5. **There is no `CLAUDE.md`: Claude Code reads `AGENTS.md` on its own.** (2026-11-21, 10:35, by `date`; decided by: the owner, approving the orchestrator's proposal to drop the file if Claude Code reads `AGENTS.md` on its own; where: the session that created the base.)
- The why: the [Claude Code documentation](https://code.claude.com/docs/en/memory#agents-md) says that "a repository already set up for other coding agents works without adding a `CLAUDE.md`, an import, or a setting", and that an `AGENTS.md` with no `CLAUDE.md` in the working directory or above it is what Claude reads (checked on 2026-11-21, in the page's text). On the machine where the kit is worked on, there is no `CLAUDE.md` above the repository (checked by command on 2026-11-21).
- What was discarded, and why: a `CLAUDE.md` with one line, `@AGENTS.md`, as in the earlier attempt; it is one more file that says nothing of its own.
- When it is closed, and what would reopen it: a `CLAUDE.md` above the repository on a machine where the kit is worked on (Claude would then read that one instead of `AGENTS.md`), or a change in how Claude Code loads its instructions.
- **Note of 2026-11-21, at 11:50, by `date` (the owner): reversed.** The repository gets a [CLAUDE.md](../CLAUDE.md) with one line, `@AGENTS.md`. The why: the reading of `AGENTS.md` on its own is fragile. With "an `AGENTS.md` and a `CLAUDE.md` or `CLAUDE.local.md` in your working directory or above it", Claude reads "your `CLAUDE.md` files only"; and the documentation exempts the user's own `~/.claude/CLAUDE.md`, but does not say how it treats a user file kept in another configuration folder. With the import, Claude reads the `CLAUDE.md` "with `AGENTS.md` included through the import" (the same page, checked on 2026-11-21 in its downloaded text), so the method loads on any machine. What was discarded: depending on the automatic reading. Closed; a change in how Claude Code loads its instructions would reopen it.
