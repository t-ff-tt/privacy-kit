# R: the blind reserve

*The step's report, written on 2026-11-21, at 22:46, by its commit's time ([AGENTS.md](../../../AGENTS.md), 3.6). The step is [PLAN.md](../../PLAN.md), 4.1; its decisions are 16, 26 and 27 in [DECISIONS.md](../../DECISIONS.md). Nobody has read the reserve, and nobody reads it until the code freezes, in P9: this report holds only what the reserve's agent returned and what the commands printed.*

## What was done, against 4.1

| What 4.1 asks | What happened | The source |
|---|---|---|
| the promise closed before the reserve | the three facts checked before R; the CPF's check digit added at R's pre-flight, from the Receita Federal's manual, checked by code | [facts-before-reserve.md](../facts-before-reserve.md), 1 to 4 |
| a brief, read by a pre-flight before the launch | the brief ([briefs/reserve.md](../briefs/reserve.md)); its pre-flight (Opus 5.5, high, read only) found 13 points, all taken, one in part, with the owner's own reading, in one pass, by script | [skeptic/reserve-preflight.md](../skeptic/reserve-preflight.md) |
| one agent, Opus 5.5 at effort max, passed explicitly, right after the usage window resets | launched at 21:49, by `date`, in the usage window that had reset at 21:10, as the owner's `/usage` of 20:28 showed on screen; the machine plugged in and awake, by the owner's word, and kept awake by `caffeinate`, run by the orchestrator for 2 hours | the launch, in this session; the `/usage` of 21:48 is in DECISIONS.md, 19, its note of 22:45 |
| a ceiling of 90 minutes | 37 minutes, from 21:49:42 to 22:26:49, by its own `date`; not cut | [return.json](return.json) |
| about 300 cases (estimate) | 372, by its return | [return.json](return.json) |
| 10 cases that must block, 5 that must pass and 5 near misses per type, in each branch; about 5 review cases; the places | its coverage script: PASS, by its return, and PASS again when the orchestrator ran it in the sandbox | [checks.txt](checks.txt), 4 |
| a self-check that prints only PASS or FAIL | PASS, by its return, and again in the sandbox, with its two child processes | [checks.txt](checks.txt), 4 |
| it reads only the promise, and writes only in the machine folder | its transcript's tool calls read the three sources, `PLAN.md` by the brief's three ranges, and its own files; it wrote only in the reserve's folder; no git, no network, no other agent | [checks.txt](checks.txt), 1 and 2 |
| the return: names and sha256, the total, the two verdicts, the paths read, the doubts; no case | 27 files, 372 cases, PASS and PASS, 19 doubts; no document number, no address outside the reserved domains, no home path with a name, no token, no case id and no count per rule in the doubts, by a script run in the session that looked for each | [return.json](return.json) |
| each file's sha256, by command, into DECISIONS.md | the 27 match the return, and the folder holds those 27 files and nothing else; they are in decision 16's note of 22:45, and checked again from there by command | [checks.txt](checks.txt), 3 |
| a backup, its date next to the sha256 (decision 16, its notes) | the compressed copy in iCloud Drive's own folder, at 22:29:27; its upload read true at 22:29:55 | DECISIONS.md, 16, its note of 22:45 |
| the doubts become lines of the plan before P0 | 19 lines in PLAN.md, 4.4: 18 with the step whose expectation answers them, and the 19th answered in this record; P9 checks that all are answered | decision 27 |
| the owner's `/usage` after R redoes the account of the 4 weeks | R took 40 points of a 5-hour window and 6 of the week; the account fits the weekly limit | DECISIONS.md, 19, its note of 22:45 |

The freeze's own output, as the command printed it at 22:29, the files' lines of `ok` left out:

```text
== the files, by the return's names
== files in the folder: 27; named in the return: 27; symbolic links: 0
== the copy: reserve-2026-11-21-2229.tar.gz, made at 2026-11-21 22:29:27 -03
sha256: 1eb1000433bf3a23aa8d3a58d3230c9b09ce7173a4d7d418d2d0798abd987305
size: 30633 bytes
{"NSURLIsUbiquitousItemKey":true,"NSURLUbiquitousItemIsUploadedKey":false,"NSURLUbiquitousItemIsUploadingKey":false}
```

The next check, at 22:29:55, read the upload as true.

## What changed from the plan, and why

- **No slow case** in the reserve: whether a file passes its timeout depends on patterns that do not exist yet; P2's trap file measures it (the owner, at the pre-flight; PLAN.md, 4.1).
- **No denial log**: the sandbox's denials do not reach this machine's log (tested with the plain profile, with `(debug deny)` and with `(trace ...)`), so a harness of the orchestrator's own counted the writes into the reserve, the network calls and the child processes (decision 16, its note of 21:58).
- **The agent's shell helpers** (its doubt 19): it changed into its folder with `cd`, used a `time` prefix, and counted cache folders with `ls` piped to `grep -c`; none read or wrote outside its folder, by the transcript's check, so they stayed within the brief's purpose, and a later brief names them among the allowed commands.

## The cost

- R's pre-flight: 127,782 tokens, against 60 to 120 thousand (estimate); the reserve's agent: 337,180 tokens and 69 tool calls, by the launch's own count (70 in [checks.txt](checks.txt), 1, which counts its hand-back), against 150 to 300 thousand (estimate). Both passed the top of their estimates, by 7 and 12%, within the stop rule of 1.5 times. No second agent.
- The owner's `/usage`: from 21:48 to about 22:38, the 5-hour window went from 25 to 65% and the week from 28 to 34% (the readings are whole percentages, from the screen).
- The agents' sum, recounted with what they used: 1.96 to 2.98 million tokens (estimate), within the ceiling of 3.2 million (PLAN.md, 5).
