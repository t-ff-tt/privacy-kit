# What the kit does not catch

*The one list of what the kit does not catch, which the README's section of the same name shows whole: `tools/readme.py` generates that section from this file's items, and the suite checks that the two are equal (P10's expectation, C; decision 18; PLAN.md, 6, which names this file as the list's one place). Each item is one line, with its source in the repository; a step that finds one more adds it here.*

- The deliberate bypass: `--no-verify` given at the commit and at the push skips the hooks, while a commit made with it at the commit alone is still read at the push (decision 7; `tests/test_install.py`, PM2); a text in base64 or otherwise obfuscated; a secret split over several lines or strings (docs/PLAN.md, 2.1: the gate protects against a leak by carelessness).
- A password written without quotes outside a configuration file or a shell script, as in a README or a commit message (decision 53).
- A password after `=>` with a bare name as its key, as in Perl's hash, which is the shape of a one-parameter arrow function (decision 60).
- A read's default value, as `os.getenv("<KEY>", "<literal>")`, the shell's `${<KEY>:-<literal>}` or a template's default (decision 64).
- A key's value written after a space, as a command line's `--api-key` and its value, and the token of an `Authorization: Bearer` header (decision 83).
- A space between a quoted key and the `]` of an assignment by index (P6's IX10).
- A commit's headers other than its author and committer (its signature, its encoding), and the tag object a merge commit embeds, `mergetag`, which the push and whole-repository modes do not search (P7).
- A shallow repository, or one with a grafts file, whose history is not all there: the push and whole-repository modes refuse it, exit 4, and do not read it in part (P7; decision 79).
- A stash's older entries, which no ref reaches, and another worktree's detached `HEAD`; neither leaves at a push (P7's review, R-04 and R-05).
- A history whose blobs, each within the size limit, do not fit in memory together: the push and whole-repository modes would stop by their unexpected-error line, exit 4, a line pointed at in P7's review and not measured (R-15).
- A `core.hooksPath` set for one linked worktree alone (`extensions.worktreeConfig`): only that worktree sees it, so `kit install` and `kit status` from the main one go ahead, and that worktree's commits run no hook (P3's review, R-04).
- A merge, a cherry-pick, a rebase and `git am`, which run no pre-commit hook: the pre-push hook is the last barrier (decision 69).
- A file the exceptions list lifts whole, which passes unread; and a UTF-16 file with no byte-order mark, which the kit does not read as UTF-16 (P4 and P5).
- In how the kit is tested: a test changed only through a helper, a fixture or `tests/repos.py` is not found by the check of the tests with no red; the whole list of mutants covers it when a mutant names it (decision 78).
- In the scan mode, an absolute path through a linked folder: `kit scan` resolves the link, so the file is searched under the target's name, not the link's (P5's review, R-09).
- In the branch with the context word, which the kit does not ship: a context word written with decomposed accents 39 or 40 characters before the value; a context word in the plural; a CSV cell between quotes with a line break inside (P5's review, R-11; decision 56).
- A name and an address in free text, which have no reliable pattern.
- The content of an image, a PDF or another binary: it goes to review, unread.
- Session records: the kit has no session extractor.
- Windows: no test runs there.
- The private terms in the CI, which does not have the owner's list.
- Tokens outside the six vendors' formats of docs/PLAN.md, 2.2, and a token whose body is shorter than the kit's rule.
- Data invalid by construction, on purpose: a wrong check digit, a reserved domain, an area code outside Anatel's list (decision 10).
- A landline written as ten bare digits; a phone written as 11 bare digits whose number starts with 6, 7 or 8; a phone with a dot as its separator or with a carrier's prefix; the 12-digit form with no 9 after the area code, when its eight digits do not start with 2 to 6 (decision 56).
- A real CNPJ shaped like a date and a time, written as 14 bare digits with no `cnpj` near it: the accepted loss, about 1 in 2,000 real CNPJs, an estimate (decision 56).
- A value glued to a letter or to `_`, such as `cpf` followed right by its digits (decision 56).
- Other countries' documents.
- Meta's business-scoped user ids, which identify a WhatsApp user: `user_id` and `from_user_id`, in every messages webhook, beside the phone number or in its place, since `wa_id` and `from` are omitted when the user has adopted a username and the phone number is unavailable; and, for a business enrolled in them, the parent ids, `parent_user_id` and `from_parent_user_id`. Meta writes their shape as a two-letter country code and a period, then up to 128 letters and digits, the parent ids with `ENT` after the country; no rule of the kit looks for that shape ([the text messages webhook reference](https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/reference/messages/text?locale=en_US) and [the business-scoped user IDs](https://developers.facebook.com/documentation/business-messaging/whatsapp/business-scoped-user-ids?locale=en_US), Meta's pages, read on 2026-12-02; decision 135).
- A private term whose capitals are spelled with more letters than its small letters, as German's sharp s in SS: the case is ignored letter by letter (decision 69).
- A push whose commit message holds `[skip ci]`, `[ci skip]`, `[no ci]`, `[skip actions]` or `[actions skip]`, or a `skip-checks: true` trailer: GitHub triggers no `push` workflow for it, so the CI does not run on it ([GitHub's page on skipping workflow runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs), read on 2026-12-02).
- A commit made in GitHub's web interface: none of the kit's hooks runs there, since they live in your clone (decision 7).
- What GitHub's own layers catch is GitHub's, not the kit's, which neither relies on them nor measured them: on a public repository, secret scanning runs on its own and scans the whole history for hardcoded credentials, and push protection for users, on by default, stops a push of secrets to a public repository ([secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) and [push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection), GitHub's pages, read on 2026-12-02).
- Changing a leaked key, or rewriting a history already published: the kit finds them, and neither changes nor rewrites.
