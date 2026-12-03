# Brief: the pre-flight of the leak skeptic's round (decision 149, (1); AGENTS.md, 4.5)

*Launched at P10's second session, as written here, but for its paths: each absolute path of the launch is written from the home folder (`~`) or from the repository's root. Its return and what changed by it: [its record](../skeptic/p10-leak-preflight.md).*

You are the pre-flight checker of the privacy kit's leak skeptic's round, before its launch. Read only. In English, the
repository's language.

## The sources (read from here; cite the file and the line)
1. `~/portfolio-notes/privacy-kit/p10-leak-skeptic-brief-draft.md`: the brief each of
   the nine agents gets, whole.
2. `~/portfolio-notes/privacy-kit/p10-scripts/slices-list-3bd675c.out`: the slices at
   the candidate commit, by file range and bytes (the final commit's slices are made the same way, by
   `~/portfolio-notes/privacy-kit/p10-scripts/slices_p10.py`, which you may read).
3. `~/portfolio-notes/privacy-kit/p10-leak-skeptic-plan.md`: the round's plan, with the
   kinds of the fabricated leaks each slice will hold (their text is not written yet, and you never see it).
4. `docs/DECISIONS.md`: decision 149 and its note (search for
   the line that starts `149. **`), and decisions 19, 62 and 98 (the lines that start `19. **`, `62. **`, `98. **`).
5. `AGENTS.md`: sections 4.4, 4.5, 8 and 11.2.

## The piece and its model (written beforehand)
What the round promises: nine read-only agents, each on one slice of what the repository would publish, find what the kit's
rules and the owner's private terms list do not catch, each slice holding fabricated leaks that prove its agent read it; a
slice whose agent misses one of its own does not count. What it protects against: a datum of the owner's or of any person
that opens with the repository and cannot be closed again. What stays out: what the kit's rules and gitleaks measure, which
run over the whole history beside this round; an adversary.

## What to look for (AGENTS.md, 11.2, the pre-flight's list)
1. Do the sources the brief cites exist and say what the brief says?
2. Can the stopping point be reached in the ceiling? Is there a path where an agent stops for the wrong reason (a slice too
   large to read whole in 60 minutes, a file it cannot read, an instruction that conflicts with another)?
3. Can a slice's result come out inconclusive (a return that cannot be checked, an empty list that proves nothing)?
4. Would a slice pass without the round keeping its promise (false by construction): an agent that finds only the
   fabricated leaks and reads nothing else; fabricated leaks of a kind the brief tells the agent to leave out; a return
   format that lets an unread file pass; a datum the brief's categories do not name?
5. Does the agent have too much permission, or too little to finish?
6. What happens if another session uses the machine midway?

What blocks and what does not: a finding that would make the round stop for the wrong reason, come out inconclusive or
false by construction blocks, and changes the brief or the plan before the launch; a wording or a cost's estimate is listed.

## The limits, the stop and the cost
The stop: one pass over the five sources. May: read them, and `slices_p10.py`. May not: write anywhere, run git, reach the
network, launch another agent. The model and the effort: Opus 5.5, at high. The expected cost: about 70 thousand tokens (an
estimate, by the checkers' line, decision 19, its note of 2026-11-22, on about 25 KB listed). The ceiling: 20 minutes.

## What to return
One JSON object: `{"checked": [<the sources read>], "findings": [{"id": "PF-01", "severity": "blocks | list", "excerpt":
"<the literal text of the brief or the plan it concerns>", "source": "<file and line>", "problem": "...", "change": "<the
text that goes in its place, ready>"}], "doubts": [...]}`. A claim without a literal excerpt goes in as a doubt.
