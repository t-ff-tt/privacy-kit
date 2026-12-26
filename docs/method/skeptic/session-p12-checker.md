# The checker of P12, and the outside review tool's pass beside it

*Written by the orchestrator, no time typed (decision 110). The checker's brief is [briefs/session-p12-checker.md](../briefs/session-p12-checker.md), and its launch, with its cost, its ceiling and its stop, [P12/checker-launch.txt](../P12/checker-launch.txt); its return, taken from its transcript by a script, word for word but one phrase of its leak read, written "a subject of the owner's private life", as decision 151 does: [session-p12-checker.json](session-p12-checker.json). Each excerpt it quotes was found once in its file, and each citation held, 14 of 14, on the commit it read, `1233c8e` ([P12's outputs](../P12/notes-outputs.txt), 49). The outside review tool read the same patch, in the private repository apart, by the owner's word (decisions 68 and 175), at the same time; its points are here in the orchestrator's own words alone. Every point that speaks of code ran on v1.0.0, on that commit and on the copy that mends it before its answer.*

**The checker: 14 findings, 3 high, 5 medium, 6 low, 13 of them blocking by its brief; and 6 doubts. The outside tool: 19 points, 2 of them also the checker's.** Every finding of the checker's held. The cases are [P12's expectation](../expectations/P12.md)'s, its amendment:

| # | Severity | Also the tool's | What it found | Done |
|---|---|---|---|---|
| S-01 | high |  | a URL's default after a colon alone, `${<NAME>:<v>}`, as a properties file writes it: a loss, even drawn | it is a default there too (RD8); `${env:<NAME>}`, which reads a variable, passes |
| S-02 | high |  | the same in an assignment, in words; and a template's call with no parenthesis | both count (RD8, RD4) |
| S-03 | high | T8 | a union of types with no `=` after it takes a time that a name more multiplies by ten; the tool, the square of one long name | each name is read once (RD11) |
| S-04 | medium |  | no hostile text repeats that union | two rows of LM2's, and six more (RD11) |
| S-05 | medium |  | what a command prints is cut at a `;`, a `|`, a `&` or a `)` between quotes: a loss | read to the quote that closes it (RD3) |
| S-06 | medium |  | an option of one bar named as a key: a loss | it counts as one of two bars does (RD1) |
| S-07 | low |  | the list says less than what passes: a bare word right after a key's name with no sign | the owner's: accepted, a line of the list, beside class 13 (decision 165, its note) |
| S-08 | low |  | a literal cut at a quote of the other kind that it holds: a loss | read to its own quote (RD3) |
| S-09 | medium |  | JSON built by joining texts with escaped quotes, a common line, is stopped, and no list says so | it passes, a field alone in it too (RD9); its twin with plain quotes, which v1.0.0 stops as well, is a line of false-alarms.md |
| S-10 | medium |  | the report's claim on the literals inside a read is not in its output, which gives forms with no class | the grammar written again by where the literal stands, each place with its class (50 and 51); the claim corrected |
| S-11 | low |  | a fifth form whose excerpt changes: a key of its own inside a text that v1.0.0 did not read | v1.0.0's excerpt kept (RD7), so that the forms stay four; the fourth said whole |
| S-12 | low |  | the small runs of the timing's tests read 40 of the own files, where they read all, and no record says it | every own file again (RD13) |
| S-13 | low | T11 | a literal between quotes glued to a read: a loss; the tool, one glued by a comma | what is glued to a read is still the value (RD5) |
| S-14 | low |  | two lists' last sections leave out compose's defaults and two calls | said there |

**The tool's own seventeen,** which the checker did not name:

| # | What it found | Done |
|---|---|---|
| T1 | a hit of the second reading that crosses two runs of lines would end at the wrong place | not changed: only the private key's hits cross lines, and its header is never found by the second reading alone |
| T2 | a value whose case and kind change three times is not taken for drawn, when several capitals stand together | it is (RD12): a run is one capital with the small letters after it, capitals, or digits |
| T3 | an escaped quote followed by a space ends a value within its first characters | between double quotes, read to its end (RD10); between single ones, a clause of the list |
| T4 | a typed password that starts with a space passes | it counts, but where code follows, as after the end of a text (RD10) |
| T5 | braces in Go's raw text, or in JavaScript's with no `$`, are taken for a field | only `${` opens a field between backticks (RD10) |
| T6 | a URL with thousands of equal defaults takes a square's time | each value is judged once, counted with no clock (RD11) |
| T7 | a password with an `@` before a host that is a field ends at the first `@` | not changed: it is v1.0.0's excerpt, which an exception holds; it passes only when what stands before that `@` is a marker or one repeated character |
| T9 | in a shell's single quotes, a text of the form of a command inside a command is a literal | not changed: class 2, which the owner approved; no password has that form |
| T10 | a written break after a word that ends in `users` is taken for a folder's start | a folder's bar comes before `Users` (RD10) |
| T12 | a quote inside a text of the other kind, an escaped one or an apostrophe counts as one that opens | none of them opens nor closes (RD6) |
| T13 | a `~` in a URL's user makes its address alarm | it passes, with `!` and `*` (RD12) |
| T14 | Rust's raw text is cut at a quote that it holds | it ends at its quote and its `#` (RD10) |
| T15 | a link's accented letter and the blank after it are read as one | a character at a time (RD10) |
| T16 | an f-string with doubled braces passes as a text with a field | not changed: a clause of the list |
| T17 | an address with a `%` of its own and an escaped sign passes | not changed: a clause of the list |
| T18 | a literal in the next line of a command: a loss | the command is read to its last line (RD2) |
| T19 | the runner stops at two files whose names differ by a bar before `u0040` | not changed: it stops, and says so; no set holds two such names |

**What the orchestrator's own grammar found while the two read,** of the same family: a literal on a command's input, `<<<`; one in the command's next lines (T18); a word apart from its key's colon or `=`; a user's pair with quotes in it, after joined options or glued to its option; and a literal given to a function, a list or an `or` of a template. The grammar of before had written none of them. The new one writes a literal in 151 places, and says each place's class (50 and 51). *Corrected at P13c (decision 183, its note): 152, by those two outputs.*

**The family, by the house rule** ([AGENTS.md](../../../AGENTS.md), 1.4): a literal inside a read that passes as if it were none. It is the second fix of that class in this piece: the first came before the password's commit, by a list of what a literal looks like there. This one turns the question: in a template, any text counts but a key's name, a path, an index's and one compared; in a command, whatever is printed, read on its input or given by a key's name with a sign, measured by one function that takes out what no one wrote there. There is no third: the owner said so, and what is left goes on the list by its name.

**The owner's own point, at the triage:** a password drawn with signs, as a manager draws it, given to a command by no key's name, passed more often than the list said. Its changes are counted over the signs there (RD14).

**The checker's doubts, and what was done.** A default under 8 characters in a URL: it counts, as v1.0.0 counts it (RD8). A user's pair whose user is a variable: it counts (RD12). A type whose name only holds `Final`: no longer taken for it (RD12); `Final[str]` still is. The README's number of limits, which counted those of `main` alone: v1.0.0's until the tag (RD13). `%5F`, an underscore: it stays, as a letter does (RD12). How common a default after a colon alone is: to be validated on the tools' pages, and it changes nothing here.

**Its own limits:** read only, as its brief said: 57 calls, each judged by the session notes' watcher while it ran, 0 outside its brief; the watcher stopped once by its own mistake, a `git config` of one name, which reads and writes nothing, and was mended, rehearsed and begun again over every call. It read 440,522 tokens of context at its peak, under the stop of 800,000, in 28 minutes of the 60. Its cost: 8.16 dollars by its transcript at the list prices, against 10 to 14 expected. The tool that launched it also gave it messages that the owner had written to the orchestrator, which its brief told it to take as no part of it.

**What it caught:** a common line of Java, C# and JavaScript that would have stopped commits with no secret in them; a password in a properties file's own notation, drawn or not, let through; and a declaration of eight types that would have sent a small file to review.
