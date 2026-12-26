# P13c: the blind reviewer's findings, and what is done with each

*Written by the orchestrator, no time typed (decision 110). The reviewer's brief is [briefs/p13c-reviewer.md](../briefs/p13c-reviewer.md), and its launch, with its cost, its ceiling and its stop, [reviewer-launch.txt](reviewer-launch.txt); its return, taken from its transcript by a script, word for word but for the severity, in the two words of the reviews' records, its own beside them: [review.json](review.json). It ran on Claude Fable 5.2, another model than the one that wrote the code (decisions 61 and 189), read only, and printed its findings before it opened the report, by its transcript. The checker read the words and the proofs at the same time, and the outside review tool the patch; the triage of the three is one, and their tables are in [skeptic/session-p13c-checker.md](../skeptic/session-p13c-checker.md). Each finding was proved again here before anything changed ([notes-outputs.txt](notes-outputs.txt), 35 to 39).*

**7 findings, 4 of them blocking; and 7 doubts. Every finding held.** What is of a test or of text is mended in the commit of this record; what asks for the code is mended by the owner's word, in the commit of the code (decision 190).

| # | Its word | What it found | Proved here | Done |
|---|---|---|---|---|
| R-01 | blocks | a text in a value's place passes when it reads as a name and stands inside a function that asks for one: a default in a call of its own, as `tpl (default "..." .x) .`; a map's value given to `include`; and the `default=` of Jinja's `lookup` | yes: v1.0.0 stops each, for five kinds of value (35) | mended in the code by the owner's word (decision 190), after [the expectation's amendment](../expectations/P13c.md) |
| R-02 | blocks | a template's text is cut at an escaped quote, so that a default of words with one in it passes | yes: v1.0.0 stops it (35) | mended in the code by the owner's word (decision 190), after [the expectation's amendment](../expectations/P13c.md) |
| R-03 | blocks | the case of the functions that ask for a name proves nothing of the names of three letters or fewer, since v1.0.0's cut is too short there | yes: a mutant with no `tpl` lived (39) | the case asks each of the 31 where v1.0.0 stops it, and that mutant is in the list |
| R-04 | blocks | the `$` that starts no password has no case of its own: the test's one is a whole variable | yes: a mutant with no `$` lived (39) | a case, and that mutant |
| R-05 | list | one form's excerpt changes and the report does not say it: a template with no quotes around it that holds a key with a literal | yes: from the literal to the whole template (35) | in the report's lines for the release's note |
| R-06 | list | Azure's public key of its emulator, a false alarm that no page says | yes: the checker's first doubt (38) | mended in the code by the owner's word (decision 190), after [the expectation's amendment](../expectations/P13c.md) |
| R-07 | list | three forms of a password in a connection string that the public list leaves out | yes: the checker's C-03 (35) | in the line |

**Its doubts:**

| The doubt | What came out | Done |
|---|---|---|
| a default between Go's backticks, with no space before it, is stopped by v1.0.0 and passes | yes (35) | mended in the code by the owner's word (decision 190), after [the expectation's amendment](../expectations/P13c.md) |
| the time of 1 MiB of a JSON's escapes alone, as Python writes a language outside ASCII | at most 1.12 s of 2 with 100 terms and 1.85 s with 500, in four languages; v1.0.0 takes 0.64 and 1.84 (37) | nothing |
| the texts made to attack prove an end, and not the 2 s | yes, by P12's bounds; the 2 s were measured apart, on 24 texts of the whole size (19) | nothing |
| the mutants' list was not read | `template-asked-one-less` cuts one name, of eight letters, and `connection-any-start` the whole set | the two mutants of R-03 and R-04 |
| it read lines beyond its brief's list | all in this repository, by the watcher: no call outside its brief | nothing |
| nothing was run | each finding ran here (35 to 39) | nothing |
| an entity with no semicolon of its own, as the start of `&notit;`, puts the letters after it some places earlier | yes, by Python's own reading of HTML, in the second reading alone, inside the entity's signs | nothing |
