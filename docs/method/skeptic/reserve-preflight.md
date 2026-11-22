# R's pre-flight

*One pass, read only, on 2026-11-21, launched at 21:10, by `date`; Opus 5.5, at effort high. The brief: [reserve-preflight.md](../briefs/reserve-preflight.md), on the reserve agent's brief as committed in `872e7c5`. The cost: 127,782 tokens and about 7 minutes from its launch to its return, by the launch's own count (its first and last `date` read 21:10:45 and 21:16:10), against an estimate of 60 to 120 thousand: 1.06 times its top, within the stop rule of 1.5 times ([PLAN.md](../../PLAN.md), 3). The raw return is [reserve-preflight.json](reserve-preflight.json).*

*Each finding was checked by code before use ([AGENTS.md](../../../AGENTS.md), 4.4 and 4.7): the 13 texts it replaces each occur once in the brief, and the 13 source excerpts are each on their cited line, letter by letter. A script read the pre-flight's transcript and printed only the paths of its tool calls: four reads in this repository and nothing written; one shell command named `DECISIONS.md`, a `wc -l` on its own sources that the pre-flight declared.*

*The owner read the two briefs against the plan while the pre-flight ran, and sent five points, the edges to keep out, the answers and the process. Each point was checked at its source: the cited lines, by command, and Git's handling of a message, by a test on this machine's Git 2.54.0. With the default cleanup, a commit stored 5 of a message's 6 lines, the commit-msg hook saw the same 5, and a tag stored 4; with `--cleanup=verbatim`, all three kept the 6 as written. The findings and the owner's points went in together, by script, in one pass, at 21:42, by `date`; the orchestrator checked the swaps, with no second pre-flight, as the owner asked.*

| Id | Severity | What was wrong | What was done |
|---|---|---|---|
| F-01 | high | more expected results open than the brief listed: what the e-mail rule and the terms read in the identity fields and in a tag's message, an address inside a URL with credentials, bare characters, a vendor's publishable key and marker, Git's rewriting of a name | taken, with the owner's edges; one change: a value of 2.2 in a tag's message is settled, since 2.1 promises to block them "at push time, in everything that leaves the machine", so the tag's message stays a place of the coverage, with no fake term and no trailer |
| F-02 | medium | AWS's body is exactly 16, not past the rule; a near miss of `sk-ant-` or `sk-proj-` falls into the plain `sk-` that stays out | taken |
| F-03 | high | the reader's default identities list against a case's own author or committer | taken, with the owner's point 5 |
| F-04 | high | `terms: None` could have the kit read the owner's list by its default path; an empty list goes to review, with no file to name | taken, with the owner's point 3: the reader runs the kit with `--no-private-terms` |
| F-05 | medium | "as Git keeps them": the cleanup changes a message's lines | taken in the owner's form (point 1): the reader commits with `--cleanup=verbatim`, and the lines count in the generator's text; PLAN.md, 4.1, says so |
| F-06 | low | the same, for a tag's message | taken, the same way |
| F-07 | medium | the place of a value of 2.2 on a trailer line | taken in part: `trailer` is the place of an identity finding, and no case holds any other finding on a trailer line, an edge the owner listed |
| F-07b | medium | how the three hooks' results are joined | taken |
| F-08 | high | the coverage counted by the case's label, so it could pass by construction | taken |
| F-09 | high | nothing checked the "and no other", nor the generator's own source against the gate | taken |
| F-10 | high | the brief required commands that it did not allow | taken |
| F-11 | medium | 2.2 wrote neither the CPF's check digit nor the rule for the remainder | taken from a source: the Receita Federal's manual, checked by code ([facts-before-reserve.md](../facts-before-reserve.md), 4); PLAN.md, 2.2, now writes both |
| F-12 | medium | whether the alphanumeric CNPJ's bare characters follow the context word | the owner's answer: they do; PLAN.md, 2.2, says so |
| owner's 4 | — | a finding's path: the brief's is raw, while the kit shows it with `[<type>]` | taken: the reader matches the two |

**The doubts:**
1. Any change to PLAN.md changes its sha256 and its lines: the brief's were generated again, by the same script, against the new PLAN.md.
2. The second agent reads the promise too: PLAN.md, 4.1, now says so.
3. A rule module cut halfway would look closed: each one now ends with `CLOSED = True`, and the scripts use only the closed ones.
4. The agents' transcripts hold a copy of the reserve: they enter the "nobody reads it" of PLAN.md, 4.1, at the owner's word, and only the script of their paths reads them.
5. Every agent of this account loads the account's own instructions, which name the earlier attempt: it goes into what PLAN.md, 4.3, already knows.
6. The launch's conditions: no permission was changed, since a write test in the machine folder passed without a prompt; the rest is the owner's (the machine, the other sessions, the usage window).
7. The whole-repository mode stays out of the reserve: PLAN.md, 4.1, now says that the README will say so.
8. A file's name could carry a count: the names are now fixed.
9. The pre-flight's `wc -l`, outside its allowed commands: on its own sources, with nothing new read.

**The owner's decisions, at the same time** (decision 16, its note of 21:42): the slow file out of the reserve; a file of 16 MiB or more goes to review, whatever P2 measures (PLAN.md, 2.3); every case the promise does not settle out; and the alphanumeric CNPJ's bare characters with the context word.
