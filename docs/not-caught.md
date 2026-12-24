# What the kit does not catch

*The one list of what the kit does not catch (decisions 18 and 154; PLAN.md, 6). The README shows five of its items, the shapes decision 155 puts at its top and the list's count, which `tools/readme.py` reads here. Each item is one line, with its source in the repository; a step that finds one more adds it here, and one that a step fixes moves to the last section, where it stays until the next version's tag (decision 181). Each form of decisions 155, 157 and 158 was proved on v1.0.0 ([method/P10b/notes-outputs.txt](method/P10b/notes-outputs.txt), 9, 13, 17, 18, 21 and 37). In a source, P7 or AF2 is a step of the work, and R-04, IX10 or PM2 a finding or a test of one ([how it was made](how-it-was-made.md)).*

## Passwords

- A password inside a call or a list, as `SecretStr("...")`, a field's `default="..."`, Rust's `Some("...")` or `["..."]`; one given by JavaScript's `??=` or C's `#define`; one on the line after its key's sign; one in a text that holds a field too, as `f"...{name}"`, or doubled braces; one between single quotes with an escaped quote within its first 8 characters and a space or a comma after it; and one whose type's name is in small letters and is none of the usual ones, or is Zig's `[]const u8` ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 36).
- A password whose key has its type between quotes, as Python's forward reference, `password: "str" = "..."` ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 36).
- A password behind TypeScript's old assertion, as `const token = <string>"..."` ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 36).
- A password whose key only starts the name, as `senha_banco` or `token_telegram`: the key has to end it (decision 155).
- A password with no quotes in a file the kit does not take for configuration, as `prod.env`, a Dockerfile or a `.cfg`: it takes a name that starts with `.env` or ends in `.ini`, `.yaml`, `.yml`, `.toml`, `.properties`, `.conf`, `.sh`, `.bash` or `.zsh`; and there the value ends at its first space, so a short first word lets the whole pass (decisions 53 and 155).
- A password written without quotes outside a configuration file or a shell script, as in a README or a commit message (decision 53).
- A password given another way than by `=` or `:` right after its key: a comparison, a call's argument, as PHP's `define`, a name and a value on two lines, as in Kubernetes, or an XML element (decision 155).
- From v1.1.0, which stops a typed password, a typed key whose value only says that key's name again, as `password: str = "password"`; or, when its type is `Final`, the end of that name, as `CONF_REFRESH_TOKEN: Final = "refresh_token"` (decision 181).
- From v1.1.0, a literal that no generator drew, as the argument of a command that a key's value runs, with no key's name right before it, as `<NAME>="$(mycli --key "<words>")"`, where `<NAME>` is a key's, or with one and no sign between them, when it has no quotes, as a resource's name in `$(kubectl get secret <name>)`, or reads as a file's name (decision 165); and, there too, a password that a manager drew with signs may pass: of 300 of 16 characters, with `!@#$%^&*` for signs, 28 do, of 12, 70, and of 20, 11; with every sign of the keyboard, 195 of 300 of 16 ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 52); and words between backticks in a quoted here-document of a shell script (decision 181).
- A read's default value, as `os.getenv("<KEY>", "<literal>")`, the shell's `${<KEY>:-<literal>}` or a template's default (decision 64); and a literal inside a command that holds neither a parenthesis nor a quote like the one that opens it, as `<NAME>="$(curl -d '<KEY>=<literal>' <a site>)"` ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 36).
- A key's value written after a space, as a command line's `--api-key` and its value, and the token of an `Authorization: Bearer` header (decision 83).
- A user's password after a command's `-u` or `--user`, as in `curl -u app:<password>`, alone or in a command whose output a key takes ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 19).
- A password after `=>` with a bare name as its key, as in Perl's hash, which is the shape of a one-parameter arrow function (decision 60).
- A space between a quoted key and the `]` of an assignment by index (P6's IX10).

## Tokens, numbers, addresses and names

- Tokens outside the six vendors' formats of docs/PLAN.md, 2.2, and a token whose body is shorter than the kit's rule.
- A URL with credentials cut right after its `@`, whose host comes another way than by a `+`, a `.` or a shell's `$`, as the next argument of a call: `concat("...@", host)` ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 31).
- A URL's password after a user that is a field with a space in it, or Ruby's `#{}`, when the host has no period in it, as `{{ user }}:<password>` before `@db:5432`; with a period, what stands around the `@` stops as an e-mail address ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 31).
- From v1.1.0, a token that starts with `sk-` and reads as words: letters in one case and numbers of up to four digits, joined by `-` or `_`. The rule takes it for a name, as a CSS class's. Of 1,000,000 keys drawn in each of nine common shapes, at most 1 passed so ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 30; decision 167).
- From v1.1.0, a URL's password that is one word, or words joined by `_` or `.`, between the braces of a field, as `admin:{<word>_<word>}` before the `@`: a field with that name is written the same way (decision 181).
- A token, a CPF, a CNPJ, a phone number or a home folder's path right after an escape that is none of a break, a tab, `\r`, `\v`, `\f`, `\xNN`, `\uNNNN` and a link's `%NN`: as an octal, `\012`, a `\b`, a `\U0000000a`, a link's escape written twice, `%250A`, quoted-printable's `=20` and PowerShell's `` `n ``; or right after a terminal's colour code, `ESC[32m`, which a saved log keeps ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 39).
- An e-mail address whose sign is written another way than `@`, `%40`, `\u0040` or `&#64;`: as `&#x40;`, `&#064;`, `&commat;`, `\x40`, or `%2540`, a link's escape written twice; and one with a `%` of its own before an escaped sign ([method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 33).
- A CPF or a CNPJ in part of its format, as nine digits, a hyphen and two, or a CNPJ with its slash and its hyphen alone (decision 155).
- A value glued to a letter or to `_`, such as `cpf` followed right by its digits (decision 56).
- A landline written as ten bare digits; a phone written as 11 bare digits whose number starts with 6, 7 or 8; a phone with a dot as its separator or with a carrier's prefix; the 12-digit form with no 9 after the area code, when its eight digits do not start with 2 to 6 (decision 56).
- A real CNPJ shaped like a date and a time, written as 14 bare digits with no `cnpj` near it: the accepted loss, about 1 in 2,000 real CNPJs, an estimate (decision 56).
- Data invalid by construction, on purpose: a wrong check digit, a CPF, a CNPJ or a phone number of one repeated digit, a reserved domain, an area code outside Anatel's list (decision 10). On purpose too: a password under 8 characters, and what documentation writes in a value's place, `changeme`, `<...>`, `your-...-key` or one character repeated; a token that holds EXAMPLE or eight equal characters; `.env.example`; and the home folders that many machines share, as `/Users/Shared` (docs/PLAN.md, 2.2).
- A name and an address in free text, which have no reliable pattern.
- Other countries' documents.
- From v1.1.0, which stops the others, one of Meta's business-scoped user ids that holds letters, or fewer than 15 digits, or that stands glued to a letter or to `_`. Meta writes up to 128 letters and digits after the country's code and gives no minimum; each example on its two pages has 20 digits (decision 164; [method/P12/notes-outputs.txt](method/P12/notes-outputs.txt), 35).
- A private term whose capitals are spelled with more letters than its small letters, as German's sharp s in SS: the case is ignored letter by letter (decision 69).
- A private term that the code writes another way than your list: a space is matched as a space, so `Blue Heron` finds neither `blue-heron`, `blue_heron` nor `BlueHeron`; each asks for a line of its own ([method/P10b/notes-outputs.txt](method/P10b/notes-outputs.txt), 82).
- In the branch with the context word, which the kit does not ship: a context word written with decomposed accents 39 or 40 characters before the value; a context word in the plural; a CSV cell between quotes with a line break inside (P5's review, R-11; decision 56).

## Files

- The content of an image, a PDF or another binary with a NUL byte: it goes to review, unread.
- A PDF with no NUL byte, as one whose streams are in ASCII85: the kit takes it for text, finds nothing in its compressed content and calls it clean (decision 155).
- A file that a clean filter rewrites on its way into Git, as Git LFS does: the kit reads the pointer that the index holds, never the file, and calls it clean (decision 155).
- A file the exceptions list lifts whole, which passes unread; and a UTF-16 file with no byte-order mark, which the kit does not read as UTF-16 (P4 and P5).
- In the scan mode, an absolute path through a linked folder: `kit scan` resolves the link, so the file is searched under the target's name, not the link's (P5's review, R-09).

## Git

- A merge, a cherry-pick, a revert, a rebase and `git am`, which run no pre-commit hook: the pre-push hook is the last barrier (decision 69).
- What another process stages, or the message it writes, in the same working tree while a commit's hooks run: Git reads both again after the hooks, and the kit has already said clean. The pre-push hook reads the commit; a worktree for each agent keeps them apart (decision 157).
- A submodule's own commits: each submodule is a repository of its own and needs its own `kit install`; the superproject's hooks read its path alone, even when one push sends both (decision 157).
- A `core.hooksPath` set for one linked worktree alone (`extensions.worktreeConfig`): only that worktree sees it, so `kit install` and `kit status` from the main one go ahead, and that worktree's commits run no hook (P3's review, R-04).
- A commit's headers other than its author and committer (its signature, its encoding), and the tag object a merge commit embeds, `mergetag`, which the push and whole-repository modes do not search (P7).
- A shallow repository, or one with a grafts file, whose history is not all there: the push and whole-repository modes refuse it, exit 4, and do not read it in part (P7; decision 79).
- A stash's older entries, which no ref reaches, and another worktree's detached `HEAD`; neither leaves at a push (P7's review, R-04 and R-05).
- A history whose blobs, each within the size limit, do not fit in memory together: the push and whole-repository modes would stop by their unexpected-error line, exit 4, a line pointed at in P7's review and not measured (R-15).
- In a partial clone, made with `--filter=blob:none`, the old contents the kit reads are fetched by Git itself from the clone's remote: a use of the network that is not the kit's own and that it does not announce (decision 155).
- A push whose commit message holds `[skip ci]`, `[ci skip]`, `[no ci]`, `[skip actions]` or `[actions skip]`, or a `skip-checks: true` trailer: GitHub triggers no `push` workflow for it, so the CI does not run on it ([GitHub's page on skipping workflow runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs), read on 2026-12-02).
- A commit made in GitHub's web interface: none of the kit's hooks runs there, since they live in your clone (decision 7).

## Outside the kit

- The deliberate bypass: `--no-verify` given at the commit and at the push skips the hooks, while a commit made with it at the commit alone is still read at the push (decision 7; `tests/test_install.py`, PM2); a text in base64 or otherwise obfuscated; a secret split over several lines or strings (docs/PLAN.md, 2.1: the gate protects against a leak by carelessness).
- Windows: no test runs there.
- The private terms in the CI, which does not have the owner's list.
- What GitHub's own layers catch is GitHub's, not the kit's, which neither relies on them nor measured them: on a public repository, secret scanning runs on its own and scans the whole history for hardcoded credentials, and push protection for users, on by default, stops a push of secrets to a public repository ([secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) and [push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection), GitHub's pages, read on 2026-12-02). Its block on pushes that expose your e-mail looks only at the author of a push's most recent commit; the committer, the earlier commits and the tags stay with the kit (decision 21).
- Changing a leaked key, or rewriting a history already published: the kit finds them, and neither changes nor rewrites.
- Session records: the kit has no session extractor.
- In how the kit is tested: a test changed only through a helper, a fixture or `tests/repos.py` is not found by the check of the tests with no red; the whole list of mutants covers it when a mutant names it (decision 78).

The blocking tests exercise each rule on its own cases, through `kit scan`, and the blocking at the commit and at the push with some of the types; the barrier stands at those two moments, and no guarantee is universal: what the hooks never see, or a datum no rule matches and that is not on your terms list, passes. The kit carries no guard for an agent's tool. This page is the list's one place.

## Fixed on `main`, still true of v1.0.0

*The README installs v1.0.0 until v1.1.0's tag, and these lines are true of it; the code on `main` stops each. They leave this page at that tag (decision 181). `main` stops too, with no line above that says so, a URL's password written as the drawn default of a shell's variable, `${<NAME>:-<literal>}`; the values of the line on a written escape after `\v`, `\f`, `\xNN` and `\uNNNN` too; and the value of a key right after a text that ends in a key's name and its colon, as a prompt's in JSON.*

- GitHub's newest installation token, the stateless form it began to roll out on April 27, 2026: `ghs_`, the app's id, `_` and a JWT ([GitHub's token formats](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/about-authentication-to-github#githubs-token-formats), read on 2026-12-23; decision 155).
- A URL with credentials whose host is a field, a variable or empty, as `@{host}`, `@${DB_HOST}` or a socket's `@/`: the kit asks for a letter, a digit or `[` right after the `@` (decision 157).
- A token, a CPF, a CNPJ, a phone number or a home folder's path right after a written escape, `\n`, `\t`, `\r\n` or `%20`, as in JSON, a log or a link: the escape's last character counts as glued to the value. An e-mail address, a URL with credentials, a password assignment and a private key right after a written `\n` do block (decision 155).
- An e-mail address right after a web address with no slash after its host and a comma, a semicolon or a vertical bar, as in a CSV whose site column comes before the e-mail's (decision 155).
- An e-mail address whose sign is written with an escape, as `%40` in a link or `\u0040` in JSON ([method/P11/notes-outputs.txt](method/P11/notes-outputs.txt), 41; decision 166).
- A password whose key, sign and quoted value do not stand right beside each other, or whose quotes are not plain: a type annotation, as in typed Python, TypeScript, Rust or Go, or an array's brackets in C; a prefix before the quotes, as `f`, `b`, `r` or C#'s `@`; triple quotes; JavaScript's backticks; parentheses, Go's `[]byte("...")` and Rust's `String::from("...")` among them; and the escaped quotes of JSON inside JSON or of a notebook's cell (decision 155).
- A password whose value holds an escaped quote within its first 8 characters: the kit reads it up to that quote (decision 155).
- The second of two password assignments with no space between them, when the first one's value has no quotes, as in a call's arguments: the first value takes in the second key (decision 157).
- A password set on the line of the `if` or the `elif` that tests its key, as `if not password: password = "<literal>"` ([method/P11/notes-outputs.txt](method/P11/notes-outputs.txt), 41).
- Meta's business-scoped user ids, which identify a WhatsApp user: `user_id` and `from_user_id`, in every messages webhook, beside the phone number or in its place, since `wa_id` and `from` are omitted when the user has adopted a username and the phone number is unavailable; and, for a business enrolled in them, the parent ids, `parent_user_id` and `from_parent_user_id`. Meta writes their shape as a two-letter country code and a period, then up to 128 letters and digits, the parent ids with `ENT` after the country; no rule of the kit looks for that shape ([the text messages webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/text?locale=en_US) and [the business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids?locale=en_US), Meta's pages, read on 2026-12-02; decision 135).
