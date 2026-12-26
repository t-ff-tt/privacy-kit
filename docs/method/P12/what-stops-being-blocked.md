# What v1.0.0 blocks and P12 stops blocking

*The list by which the owner decided (decisions 165 and 181), the whole of it, by class. Sixteen classes: twelve are false alarms that go away on purpose, each approved by the owner by its name; four are real losses, each answered below. The marks: `<K>` a key's name, `<words>` a password made of words, `<name>` a file's. "Case" is the row of [the expectation](../expectations/P12.md) that proves the class on v1.0.0, run here by this repository's pinned kit ([P12's outputs](notes-outputs.txt), 19), and after. "Lines" is how often each class came up in the rehearsal's grammar, 113,896 lines, 8,875 of them blocked by v1.0.0 alone: how often the grammar writes it, never how common it is.*

## False alarms that go away

| # | What | An example | Why no secret is lost | Case | Lines |
|---|---|---|---|---|---|
| 1 | a command's output with no quotes around it, with a space, a `;` after it, or going on in the next line | `<K>=$(openssl rand -hex 32)` | the value is read elsewhere at run time; v1.0.0 stopped at the space and took `$(openssl` for the password | PA11 | 630 |
| 2 | a command between quotes, with quotes or parentheses inside | `<K>="$(vault read -field=x "app/db")"` | the same read, cut at the inner quote | PA11 | 4,200 |
| 3 | a variable with a message, a template with a filter | `<K>=${DB:?set the value}` | the same read, cut at the space; but for a default written inside it: class 15 | PA11 | 420 |
| 4 | Terraform's interpolation with quotes inside | `<K> = "${lookup(var.db, "x")}"` | the same read, cut at the inner quote; but for a default written inside it: class 15; and a `lookup` of two arguments goes on blocked when its key has 8 characters or more and reads neither as a key's name nor as a path (corrected at P13c: decision 183, its note) | PA11 | 525 |
| 5 | backticks in a shell script (`.sh`, `.bash`, `.zsh`), when a program's name opens them | `` <K>=`kubectl get cm app` `` | there the shell runs them, but where it runs nothing: class 16; anywhere else they still count as a value | PA11 | 105 |
| 6 | the quote right after a key, when it ends a text that the same quote opened | `print("<K>: " + name + " characters")` | what follows the quote is outside the text; only when it starts with a space and reads as code: an operator, or a name and `;`, `,` or `)` | PA12 | 360 |
| 7 | a URL whose password is fields alone | `{user}:{password}@localhost` after its scheme | nothing is written there; a drawn value inside the braces still blocks | UR4 | 672 |
| 8 | compose's defaults, on both sides or on the user alone | `${U:-app}:${P:-app}@db:5432` after its scheme | the default is the URL's own word or a key's name; a drawn one, or one in words, still blocks | UR4 | 56 |
| 9 | an image's digest where a host would stand | `alpine:3.19@sha256:…`, after `docker://` | what stands before the `@` is the image's version, and no host has that form | UR5 | 928 |
| 10 | a retina image's name | `<name>@2x.png` | a density and an image's extension are no domain; an image named by a real address still blocks | ML2 | 12 |
| 11 | a name that starts with `sk-` and is words alone | `sk-<words>`, a loader's class | no vendor draws words; by the rehearsal's count, up to 24 drawn keys in 1,000,000 would pass too (accepted: decision 167) | TN3 | 8 |
| 12 | an address whose user is only `+` or `-` | a decorator's line, `@pytest.fixture`, right after a diff's `+`, in a patch or in `git commit -v` | the sign is the diff's; also `^[a-z]+@` in an expression, and RDoc's pluses around `@object.method`. A real address after the sign still blocks | DD1 | measured apart |

## The four losses

| # | What | An example | Why v1.0.0 blocks it, and what closing it costs | Case | Lines |
|---|---|---|---|---|---|
| 13 | a value that is not drawn, as the argument of a command that a key's value runs, with no key's name right before it | `<K>="$(mycli --key "<words>")"` | by accident: v1.0.0 alarms at every command with a quote or a space inside. Closing it whole keeps classes 1 and 2 | PA17 | 735 |
| 14 | a password of one word, or of words joined by `_` or `.`, between the braces of a URL's field | `admin:{<word>_<word>}@db` after its scheme | by accident: v1.0.0 alarms at every URL made of fields, and these words are written as a field with that name is. Closing it whole keeps class 7. Words joined by a hyphen, which no field's name holds, go on blocked (PA19) | PA17 | 224, those with a hyphen among them |
| 15 | a default written inside a read, where v1.0.0's cut made it block | `<K>: ${DB:-<two words>}` with no quotes; `<K>: {{.Values.pw\|default "<words>"}}`; `<K> = "${lookup(var.db, "pw", "<words>")}"`; `<K>: ${{secrets.PW\|\|'<words>'}}` | by accident: v1.0.0 stops at the space or at the inner quote, and a default with neither passes already ([not-caught.md](../../not-caught.md), decision 64). Closing it: a quoted text of 8 characters or more after a default's mark (`default`, `\|\|`, a `?:`, the last argument of `lookup`, `coalesce` or `try`), or an unquoted default with a space, counts; `default(omit)` and `$(vault read "app/db")` still pass. Rehearsed on the joined copy, some 20 lines with class 16: all of the 105 lines that a skeptic of the draft wrote block again | PA18 | not in the grammar; 96 of that skeptic's 798 lines |
| 16 | lowercase words between backticks in a shell script, where the shell runs nothing: a comment, single quotes, a quoted here-document | a comment's `<K>: ` and `<words>` between backticks | by accident of class 5, whose reason holds for a command alone. Closing it: class 5 asks for the key at the line's start, and for no single quote around the backticks. Rehearsed: 29 of that skeptic's 33 lines block again; the 4 in a quoted here-document go on passing, a line of not-caught.md (PA17) | PA18 | 24 of 798 |

A key after an odd number of the same quote in its line, with a value that opens with a space, passed in the rehearsal, read as a text still open. Here it goes on blocked (PA8), unless what follows the quote reads as code, as in class 6.

**What still blocks beside them,** each a case (PA9, UR2): in a command, what it prints or hashes, a user's pair, a bearer's token, a drawn value and, since this draft, a literal after an option named as a key, `--<K> "<words>"`, or given to the command's own variable named as one, `PG<K>="<words>"`, which take the likeliest parts out of class 13; in a field's braces, a drawn value.

**What "drawn" means there:** 8 letters and digits in a row or more, whose case, or whose letters and digits, change three times, a capital going with the small letters after it. A drawn value under that passes as words do, in classes 13 and 14 alone. So does one of a word and a year; and a password drawn with signs may, in both classes. In class 13 its changes are counted over a manager's signs (the owner, at the step's close): of 300 of 16 characters with `!@#$%^&*` for signs, v1.0.0 stops 300, and the new rules 272, 230 of 12 and 289 of 20; with every sign of the keyboard, 105 of 300 of 16 ([P12's outputs](notes-outputs.txt), 52).

**The owner's answers, a class each (decision 181; decision 165, its note):** 13 and 14 accepted, and, of 16, the quoted here-document, each a line of [not-caught.md](../../not-caught.md) in the rule's commit, since closing 13 or 14 brings back the alarm that most teaches `--no-verify`, and the here-document would ask for a reading of the lines above; 15 and the rest of 16 closed: they go on blocked. A default password in a Helm chart or in Terraform is a form that people write, and closing both leaves the common reads passing: in the rehearsal, with the two closed, 14,379 public files gained no alarm, and of 38 common lines with no secret, 21 of which v1.0.0 stops, one alarmed, as before the change.

## How the list was closed

By the rehearsal, on its copies; this step runs its own grammar again on its own code, before the password's commit and after the last rule's, and a line that v1.0.0 blocks and the new rules do not, outside these classes, stops it.

- The rehearsal crossed keys, wrappers, files, URLs and addresses, and read every line that v1.0.0 blocks and the new rules do not: none outside classes 1 to 11, 13 and 14 in that grammar, which wrote no default inside a read and no backtick outside a command; 2,570 lines of a skeptic's, each with a real secret, found classes 15 and 16; and class 12 was found by 200,000 drawn texts of its own.
- On the copy that joins both rehearsals, 366 of the expectation's cases in 14 arrangements, 5,124 texts, lose 624, each in the rows named above but one. The one line outside those rows is class 5: words between backticks in a shell script, which the shell runs.
- In 14,379 public files, v1.0.0 blocks one thing that the new rules do not, a retina image in a README; in 5,789 manuals and files with no extension, seven: six `sk-` names of OpenSSH's certificates and one of the e-mail's rule.

## What blocks more, and undoes an exception of today

Not a loss, but the release's note has to say it: P12's report lists the three under "For the release's note", which P14's note copies (decision 176). An exception recorded under v1.0.0 stops being enough in three cases: a password with an escaped quote past its eighth character, whose excerpt is now whole (PA15; accepted, decision 165); a URL whose user has a default, whose excerpt is now the password alone (UR2); and a URL whose user is an address written with `%40`, which gains the type `email` (EA7).

*Class 13 is read to its letter, from this step's own grammar, widened when a mutant that lived showed what it had not written:* a literal with a key's name right before it goes on blocked inside a command, whether a sign joins the two, as in JSON, in a header or in an object of Terraform's, or the name is the argument before it, unless the literal reads as a file's name, since `-field=<K> "app/db"` is class 2's own form, or has no quotes and no sign before it, `$(mycli set <K> <words>)`, which the owner accepted at the step's close, since `kubectl get secret <name>` is that form (decision 165, its note).

*A fourth, accepted by the owner before the password's commit (decision 165, its note):* a line whose `if` asks for a key and whose body gives another key a command with a third key's own literal in it, `if <K>: <K> = "$(PG<K>="<words>" ...)"`. It goes on blocked, by another excerpt; this step's own grammar found it, 102 of its 806,400 texts ([P12's outputs](notes-outputs.txt), 37).

*Class 15 is closed whole at P13c (decision 183, its note; decision 189):* a default that ends in a key's word, that reads as a file's name or that holds a `$`, which P12's code let by, goes on blocked too; and so does any other text of a template that v1.0.0 stopped, but an index's, one compared, and a key's name or a path where one is asked for, as by a chart's `index` or by Terraform's `lookup` of two arguments.

*Class 3 grows at P13c (decision 190, by the owner's word):* what a required variable says, after `:?`, is no value when the variable's own name is a key either, as in `${DB_PASSWORD:?Variable not set}`, in a URL too. And two shapes more stop being blocked, none with a secret in it: a URL whose user is named as a key and whose password is a variable, whole, `https://x-access-token:${GH_TOKEN}@...`; and a shell's variable named as a key whose default is short, a marker or another variable.

*Class 8 is read to its letter at P13c (decision 189, by the owner's answer):* the key's name that lets a default by is a key's word alone, as `password`; a default that only ends in one, as `super` and `secret` in one word, which P12's code let by, goes on blocked.
