# The candidate README, sentence by sentence (the owner's criterion for P10's close; decisions 140 to 145)

*Built by a script of the session notes from the README's own text, its units in order; each proof's citation is checked by `tools/citations.py` ([readme-sentences-citations.json](readme-sentences-citations.json)); a generated block's proof is the test that checks it against its record. The kinds: a record, a test, a decision, a page, the clean clone, a block, or context, which promises nothing.*

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | Privacy kit | the block `lead` | block | [tests/test_p10_readme.py:390](../../../tests/test_p10_readme.py#L390); `docs/DECISIONS.md`:1038; [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908) |
| 2 | Privacy kit | the block `headline` | block | [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72); [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908) |
| 3 | Privacy kit | Python 3.13 or newer, the standard library alone at run time, no AI, and no network connection of its own: on… | record | `docs/DECISIONS.md`:37; `docs/DECISIONS.md`:577; [pyproject.toml:11](../../../pyproject.toml#L11); [pyproject.toml:12](../../../pyproject.toml#L12); [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551) |
| 4 | Privacy kit | It guards against carelessness, a person's or an agent's, not against someone who means to leak; the blind nu… | decision | `docs/PLAN.md`:26; `docs/PLAN.md`:273; `docs/DECISIONS.md`:756 |
| 5 | Privacy kit | To try it, the commands of Try it. | context | — |
| 6 | Privacy kit | Every measured number in this README is a block that `tools/readme.py` writes from a committed record, and th… | test | [tools/readme.py:2](../../../tools/readme.py#L2); [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72) |
| 7 | Privacy kit | The kit measured is the code of `40cbbfb`, frozen before the blind reserve was read; v1.0.0 differs from it, … | record | `docs/DECISIONS.md`:972; `docs/DECISIONS.md`:977; [docs/method/P10/notes-outputs.txt:1553](../../../docs/method/P10/notes-outputs.txt#L1553) |
| 8 | Privacy kit | Resumo em português | context | — |
| 9 | Try it | the block `try` | block | [tests/test_p10_readme.py:355](../../../tests/test_p10_readme.py#L355); [tools/clean_clone.py:3](../../../tools/clean_clone.py#L3); [tools/ci.sh:16](../../../tools/ci.sh#L16) |
| 10 | Try it | ```sh / git clone --branch v1.0.0 <this repository's URL> privacy-kit / python3 -m venv ~/.privacy-kit / ~/.p… | clean clone | [docs/method/P10/notes-outputs.txt:1841](../../../docs/method/P10/notes-outputs.txt#L1841); [docs/method/P10/notes-outputs.txt:1377](../../../docs/method/P10/notes-outputs.txt#L1377); `docs/DECISIONS.md`:1069; [docs/method/P10/notes-outputs.txt:5842](../../../docs/method/P10/notes-outputs.txt#L5842); [docs/method/P10/notes-outputs.txt:5918](../../../docs/method/P10/notes-outputs.txt#L5918); [docs/method/P10/notes-outputs.txt:6460](../../../docs/method/P10/notes-outputs.txt#L6460) |
| 11 | Try it | The kit lives in a virtual environment outside your repositories, and `kit install` writes the three hooks to… | test | `docs/DECISIONS.md`:42; [tests/test_install.py:114](../../../tests/test_install.py#L114); [tests/test_install.py:124](../../../tests/test_install.py#L124); [tests/test_install.py:139](../../../tests/test_install.py#L139) |
| 12 | Try it | The identities list comes before the first commit, with your own name and e-mail, and the kit reads it from t… | decision | `docs/DECISIONS.md`:498; `docs/DECISIONS.md`:509; [docs/method/P10/notes-outputs.txt:1322](../../../docs/method/P10/notes-outputs.txt#L1322) |
| 13 | Try it | `kit status` says whether the three hooks are the kit's and would run. | test | [tests/test_install.py:286](../../../tests/test_install.py#L286); [tests/test_install.py:319](../../../tests/test_install.py#L319) |
| 14 | Try it | Then commit as usual. | context | — |
| 15 | Try it | A commit holding a secret or a personal datum stops, and the kit names the place and the type, never the valu… | test | [tests/test_commit.py:63](../../../tests/test_commit.py#L63); [tests/test_commit.py:184](../../../tests/test_commit.py#L184); `docs/DECISIONS.md`:52; `docs/PLAN.md`:93; `docs/PLAN.md`:94 |
| 16 | Try it | Here, a file holding a planted token, committed in a home with no private terms list: | record | [docs/method/P10/notes-outputs.txt:1879](../../../docs/method/P10/notes-outputs.txt#L1879); [docs/method/P10/notes-outputs.txt:1880](../../../docs/method/P10/notes-outputs.txt#L1880) |
| 17 | Try it | ``` / $ git commit -m "A commit holding a token" / kit: private terms: off: no list at ~/.config/privacy-kit/… | record | [docs/method/P10/notes-outputs.txt:1879](../../../docs/method/P10/notes-outputs.txt#L1879); [docs/method/P10/notes-outputs.txt:1881](../../../docs/method/P10/notes-outputs.txt#L1881); [docs/method/P10/notes-outputs.txt:1882](../../../docs/method/P10/notes-outputs.txt#L1882); [docs/method/P10/notes-outputs.txt:1883](../../../docs/method/P10/notes-outputs.txt#L1883); [tests/test_commit.py:63](../../../tests/test_commit.py#L63) |
| 18 | Try it | The commit exits 1. | record | [docs/method/P10/notes-outputs.txt:1880](../../../docs/method/P10/notes-outputs.txt#L1880); [tests/test_commit.py:63](../../../tests/test_commit.py#L63) |
| 19 | Try it | Before you publish, `kit repository` reads the whole history, every branch and tag. | decision | `docs/DECISIONS.md`:169; `docs/PLAN.md`:117 |
| 20 | What it blocks | **Secrets:** a private-key block (PEM, OpenSSH, PGP); a token with one of six vendors' prefixes (GitHub, Anth… | record | `docs/DECISIONS.md`:59; `docs/method/facts-before-reserve.md`:26; [docs/method/P9/notes-outputs.txt:4889](../../../docs/method/P9/notes-outputs.txt#L4889); [docs/method/P9/notes-outputs.txt:4900](../../../docs/method/P9/notes-outputs.txt#L4900); [docs/method/P9/notes-outputs.txt:4881](../../../docs/method/P9/notes-outputs.txt#L4881); [docs/method/P9/notes-outputs.txt:4904](../../../docs/method/P9/notes-outputs.txt#L4904); [docs/method/P9/notes-outputs.txt:4869](../../../docs/method/P9/notes-outputs.txt#L4869) |
| 21 | What it blocks | **Personal data:** a CPF and a CNPJ, numeric and alphanumeric, by their check digits; a phone number with an … | record | `docs/DECISIONS.md`:59; `docs/PLAN.md`:65; [docs/method/P9/notes-outputs.txt:4861](../../../docs/method/P9/notes-outputs.txt#L4861); [docs/method/P9/notes-outputs.txt:4853](../../../docs/method/P9/notes-outputs.txt#L4853); [docs/method/P9/notes-outputs.txt:4885](../../../docs/method/P9/notes-outputs.txt#L4885); [docs/method/P9/notes-outputs.txt:4865](../../../docs/method/P9/notes-outputs.txt#L4865); [docs/method/P9/notes-outputs.txt:4873](../../../docs/method/P9/notes-outputs.txt#L4873) |
| 22 | What it blocks | **Your own words:** a private terms list that lives outside the repository, read by the hooks and never print… | record | `docs/DECISIONS.md`:66; [docs/method/P9/notes-outputs.txt:4893](../../../docs/method/P9/notes-outputs.txt#L4893) |
| 23 | What it blocks | **Identities:** each commit's author and committer, each annotated tag's tagger and each identity trailer mus… | record | `docs/DECISIONS.md`:72; [docs/method/P9/notes-outputs.txt:4877](../../../docs/method/P9/notes-outputs.txt#L4877) |
| 24 | What it blocks | **Where:** a file's content and its path, the commit message, a tag's name and message, and the name of each … | decision | `docs/PLAN.md`:116 |
| 25 | What it blocks | **when:** at the commit (the pre-commit and the commit-msg hooks), at the push (the pre-push hook, every comm… | decision | `docs/DECISIONS.md`:42; `docs/PLAN.md`:114; `docs/PLAN.md`:115 |
| 26 | What it blocks | The exit codes: 0, clean; 1, blocked; 2, a usage error; 3, review (a file too big, binary or unreadable); 4, … | decision | `docs/DECISIONS.md`:52; `docs/PLAN.md`:96 |
| 27 | What it blocks | A finding wins over review. | test | [tests/test_cli.py:106](../../../tests/test_cli.py#L106) |
| 28 | What it blocks | The data a test writes on purpose invalid passes: a wrong check digit, a reserved domain such as `example.com… | decision | `docs/DECISIONS.md`:59 |
| 29 | What it does not catch | the block `not-caught` | block | [tests/test_p10_readme.py:312](../../../tests/test_p10_readme.py#L312); [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72) |
| 30 | What it does not catch | The blocking tests exercise each rule on its own cases, through `kit scan`, and the blocking at the commit an… | test | [tests/test_install.py:471](../../../tests/test_install.py#L471); [tests/test_install.py:459](../../../tests/test_install.py#L459); [tests/test_personal.py:395](../../../tests/test_personal.py#L395); [tests/test_commit.py:63](../../../tests/test_commit.py#L63); `docs/DECISIONS.md`:42; `docs/PLAN.md`:241 |
| 31 | What it does not catch | The kit carries no guard for an agent's tool. | decision | `docs/PLAN.md`:241 |
| 32 | What it does not catch | The list's one place is docs/not-caught.md. | test | [tests/test_p10_readme.py:312](../../../tests/test_p10_readme.py#L312) |
| 33 | Known false alarms | the block `false-alarms` | block | [tests/test_p10_readme.py:319](../../../tests/test_p10_readme.py#L319) |
| 34 | The choices, and what was dis… | Each decision is cited by its number; each lives in docs/DECISIONS.md, with its why and when it is closed. | record | `docs/DECISIONS.md`:1045; [docs/method/P10/notes-outputs.txt:1891](../../../docs/method/P10/notes-outputs.txt#L1891) |
| 35 | The choices, and what was dis… | **Three native Git hooks, at the commit and at the push** (decision 7): the pre-commit does not see the messa… | decision | `docs/DECISIONS.md`:42; `docs/DECISIONS.md`:43 |
| 36 | The choices, and what was dis… | Discarded: one pre-commit hook alone, and the pre-commit framework, one dependency more. | decision | `docs/DECISIONS.md`:44 |
| 37 | The choices, and what was dis… | **The standard library alone at run time** (decision 6): each dependency of a hook that runs on every commit … | decision | `docs/DECISIONS.md`:37; `docs/DECISIONS.md`:38 |
| 38 | The choices, and what was dis… | Discarded: mutmut and the pre-commit framework as dependencies. | decision | `docs/DECISIONS.md`:39 |
| 39 | The choices, and what was dis… | **Only what can be real** (decision 10): each rule blocks a valid check digit, a valid area code, a domain th… | decision | `docs/DECISIONS.md`:59; `docs/DECISIONS.md`:60 |
| 40 | The choices, and what was dis… | Discarded: a context word required from the start, which would miss a bare CPF in a CSV column; the ten bare … | decision | `docs/DECISIONS.md`:61 |
| 41 | The choices, and what was dis… | **The bare digits with no context word** (decisions 14 and 56): the public corpus's measure, its limit said b… | record | `docs/DECISIONS.md`:83; `docs/DECISIONS.md`:415; `docs/PLAN.md`:80; [docs/method/P10/notes-outputs.txt:524](../../../docs/method/P10/notes-outputs.txt#L524) |
| 42 | The choices, and what was dis… | **A blind reserve as the main measure** (decision 16): if the cases came from the code author's own generator… | decision | `docs/DECISIONS.md`:97; `docs/DECISIONS.md`:98 |
| 43 | The choices, and what was dis… | Discarded: the earlier attempt's reserve, archived unread, since it had no generator and measured a promise t… | decision | `docs/DECISIONS.md`:141 |
| 44 | The choices, and what was dis… | **gitleaks as the baseline** (decision 15): | decision | `docs/DECISIONS.md`:90 |
| 45 | The choices, and what was dis… | MIT, like the kit, its version pinned by its binary's checksums. | decision | `docs/DECISIONS.md`:91 |
| 46 | The choices, and what was dis… | Discarded: trufflehog, which verifies a secret with its vendor unless told not to, and so would send the plan… | decision | `docs/DECISIONS.md`:92; `docs/method/plan-interview.md`:77 |
| 47 | The choices, and what was dis… | **What waits for v1.1:** `kit --help`'s sentence and the package's docstring, narrowed as this README's first… | decision | `docs/DECISIONS.md`:1038; `docs/DECISIONS.md`:1045; `docs/STATUS.md`:43 |
| 48 | The blind reserve, the main m… | Before any code existed, one agent (Claude Opus 5.5, at its highest effort) read only three files of this rep… | record | `docs/DECISIONS.md`:97; `docs/DECISIONS.md`:98; [docs/method/R/checks.txt:14](../../../docs/method/R/checks.txt#L14); [docs/method/R/checks.txt:15](../../../docs/method/R/checks.txt#L15); [docs/method/R/checks.txt:16](../../../docs/method/R/checks.txt#L16) |
| 49 | The blind reserve, the main m… | Every value of the reserve, the planted and the clean sets is synthetic, built at run time; the corpus is pub… | decision | `docs/DECISIONS.md`:97; `AGENTS.md`:405 |
| 50 | The blind reserve, the main m… | The reserve froze by the sha256 of each of its files (decision 16), nobody read it until the code froze, and … | record | `docs/DECISIONS.md`:97; [docs/method/P9/notes-outputs.txt:4845](../../../docs/method/P9/notes-outputs.txt#L4845); `docs/PLAN.md`:280 |
| 51 | The blind reserve, the main m… | It is in reserve/ now, byte for byte, checked against decision 16 by the suite. | test | [tests/test_p10_reserve.py:25](../../../tests/test_p10_reserve.py#L25); [docs/method/P10/notes-outputs.txt:690](../../../docs/method/P10/notes-outputs.txt#L690) |
| 52 | The blind reserve, the main m… | the block `reserve-result` | block | [tests/test_p10_readme.py:159](../../../tests/test_p10_readme.py#L159) |
| 53 | The blind reserve, the main m… | The count works both ways: after the result, fabricated cases with their expected result swapped on purpose c… | record | `docs/method/P9/report.md`:75 |
| 54 | The blind reserve, the main m… | What the number leaves out: cases outside the reserve's families; the whole-repository mode, which the reserv… | decision | `docs/PLAN.md`:273; `docs/DECISIONS.md`:756 |
| 55 | The blind reserve, the main m… | The kit has no AI model, so the deletion test and the average of 5 runs of the method (AGENTS.md, 7) do not a… | decision | `docs/PLAN.md`:19 |
| 56 | The blind reserve, the main m… | How the run reads its cases (decisions 84, 104, 127 to 129): the harness builds each case by Git's own plumbi… | decision | `docs/DECISIONS.md`:650; `docs/DECISIONS.md`:790; `docs/DECISIONS.md`:947; `docs/DECISIONS.md`:957; `docs/DECISIONS.md`:965 |
| 57 | The blind reserve, the main m… | A finding line the runner cannot read is `incoherent`, not `unread`. | decision | `docs/PLAN.md`:243 |
| 58 | The blind reserve, the main m… | A case whose two paths differ only in case is refused at the read, `interface: files: a path repeats`, and co… | decision | `docs/DECISIONS.md`:947 |
| 59 | The blind reserve, the main m… | The runner places each finding's file by the kit's own order and by its bracket's types; a bracket with no sh… | decision | `docs/PLAN.md`:254 |
| 60 | gitleaks beside the kit | The baseline is gitleaks v8.30.1, pinned by three sha256, the archive's checked against its line in the relea… | record | `docs/DECISIONS.md`:758; [docs/method/P8/notes-outputs.txt:113](../../../docs/method/P8/notes-outputs.txt#L113); `docs/PLAN.md`:244 |
| 61 | gitleaks beside the kit | It ran on the reserve's secrets in a temporary folder, with `--redact`, and its report was checked to carry n… | decision | `docs/DECISIONS.md`:824 |
| 62 | gitleaks beside the kit | Each case's values came by type from its expected line; a case whose value a type's form does not give leaves… | record | `docs/DECISIONS.md`:856; `docs/DECISIONS.md`:965; [docs/method/P9/notes-outputs.txt:4921](../../../docs/method/P9/notes-outputs.txt#L4921) |
| 63 | gitleaks beside the kit | the block `reserve-gitleaks` | block | [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72) |
| 64 | gitleaks beside the kit | With so few cases a row, a difference of one or two cases may be chance. | decision | `AGENTS.md`:224 |
| 65 | gitleaks beside the kit | For tokens outside the kit's six vendors' formats, which the kit does not catch, a general scanner such as gi… | record | `docs/not-caught.md`:26; [docs/method/P10/notes-outputs.txt:635](../../../docs/method/P10/notes-outputs.txt#L635) |
| 66 | The planted set | the block `planted` | block | [tests/test_p10_readme.py:211](../../../tests/test_p10_readme.py#L211); [tests/test_p10_readme.py:221](../../../tests/test_p10_readme.py#L221); [docs/method/P10/notes-outputs.txt:270](../../../docs/method/P10/notes-outputs.txt#L270) |
| 67 | The planted set | the block `planted-why` | block | [tests/test_p10_readme.py:211](../../../tests/test_p10_readme.py#L211) |
| 68 | The clean set | the block `clean` | block | [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72) |
| 69 | A public corpus | The kit's alarms on three public Python repositories, pinned by commit; a count of alarms, not of errors, sin… | decision | `docs/DECISIONS.md`:83; `docs/PLAN.md`:246 |
| 70 | A public corpus | the block `corpus` | block | [tests/test_p10_readme.py:245](../../../tests/test_p10_readme.py#L245) |
| 71 | What was measured | the block `measured` | block | [tests/test_p10_readme.py:368](../../../tests/test_p10_readme.py#L368) |
| 72 | Time and cost | the block `times` | block | [tests/test_p10_readme.py:277](../../../tests/test_p10_readme.py#L277) |
| 73 | Time and cost | The kit costs nothing to run: no AI and no service, and no network connection of its own but the pre-push's q… | record | [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551); `docs/DECISIONS.md`:37; `docs/DECISIONS.md`:577 |
| 74 | Time and cost | The CI runs the tests and the whole-repository mode on Ubuntu and on macOS, each with Python 3.13 and 3.15, o… | test | [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [.github/workflows/ci.yml:17](../../../.github/workflows/ci.yml#L17); [tools/ci.sh:14](../../../tools/ci.sh#L14); [docs/method/P10/notes-outputs.txt:5393](../../../docs/method/P10/notes-outputs.txt#L5393); [docs/method/P10/notes-outputs.txt:5369](../../../docs/method/P10/notes-outputs.txt#L5369) |
| 75 | How it was made | Claude Code wrote the kit by a written method (AGENTS.md): each step's expectation before its code, a red run… | decision | `AGENTS.md`:75; `docs/DECISIONS.md`:152 |
| 76 | How it was made | A blind reviewer read the risky steps' patches with no sight of the author's report; a checker read each sess… | decision | `docs/DECISIONS.md`:152; `docs/DECISIONS.md`:938; `docs/method/briefs/reserve-preflight.md`:5; `docs/method/skeptic/session-p10-checker.md`:1 |
| 77 | How it was made | the block `process` | block | [tests/test_p10_readme.py:426](../../../tests/test_p10_readme.py#L426); `docs/DECISIONS.md`:1051 |
| 78 | How it was made | the block `rounds` | block | [tests/test_p10_readme.py:447](../../../tests/test_p10_readme.py#L447); `docs/DECISIONS.md`:1051 |
| 79 | What the checks caught | Each with the test that proved its fix, red first: | record | [docs/method/P9/red.txt:617](../../../docs/method/P9/red.txt#L617); [docs/method/P9/red.txt:978](../../../docs/method/P9/red.txt#L978); [docs/method/P9/red.txt:1351](../../../docs/method/P9/red.txt#L1351); [docs/method/P9/notes-outputs.txt:4526](../../../docs/method/P9/notes-outputs.txt#L4526) |
| 80 | What the checks caught | **The independent pre-mortem, before the single run:** on a disk that ignores case or Unicode's normalization… | test | `docs/DECISIONS.md`:957; `docs/method/P9/report.md`:72; [docs/method/P9/notes-outputs.txt:2672](../../../docs/method/P9/notes-outputs.txt#L2672); [tests/test_p9_gitleaks.py:209](../../../tests/test_p9_gitleaks.py#L209) |
| 81 | What the checks caught | `tests/test_p9_gitleaks.py`, GS12 and GS13. | test | [tests/test_p9_gitleaks.py:204](../../../tests/test_p9_gitleaks.py#L204); [tests/test_p9_gitleaks.py:209](../../../tests/test_p9_gitleaks.py#L209) |
| 82 | What the checks caught | **The blind review of P9, each finding checked against its source:** a relative result folder that would have… | test | `docs/DECISIONS.md`:904; `docs/method/P9/report.md`:70 |
| 83 | What the checks caught | `tests/test_p9_launch.py`, LA5 and LA6; and one case's exception taking gitleaks' whole side down (decision 1… | test | [tests/test_p9_launch.py:128](../../../tests/test_p9_launch.py#L128); [tests/test_p9_launch.py:143](../../../tests/test_p9_launch.py#L143); `docs/method/P9/report.md`:70 |
| 84 | What the checks caught | `tests/test_p9_gitleaks.py`, GS9 and GS10. | test | [tests/test_p9_gitleaks.py:159](../../../tests/test_p9_gitleaks.py#L159); [tests/test_p9_gitleaks.py:165](../../../tests/test_p9_gitleaks.py#L165) |
| 85 | What the checks caught | **The CI on Linux:** GS12 and GS13 themselves supposed this Mac's disk, which merges what Linux's keeps apart… | record | `docs/method/P9/report.md`:74; `docs/DECISIONS.md`:756 |
| 86 | Mutants and tests | the block `mutants` | block | [tests/test_p10_readme.py:260](../../../tests/test_p10_readme.py#L260) |
| 87 | Mutants and tests | Each mutant switches off or swaps one rule and names the case that must kill it, at that case's own assertion. | decision | `AGENTS.md`:85 |
| 88 | Mutants and tests | From P7's acceptance on, every new or changed test with no failing run first has a mutant that dies at its ow… | decision | `docs/DECISIONS.md`:592; `docs/DECISIONS.md`:848 |
| 89 | Mutants and tests | The None-check rewrites every module-level function to return None and expects each test to fail; methods and… | decision | `docs/PLAN.md`:256; `docs/DECISIONS.md`:882 |
| 90 | Mutants and tests | the block `untested` | block | [tests/test_p10_readme.py:305](../../../tests/test_p10_readme.py#L305) |
| 91 | What else the records hold | An earlier attempt's reserve was archived unread: it never had a generator, so whoever wrote one now would de… | decision | `docs/DECISIONS.md`:141 |
| 92 | What else the records hold | the block `refusals` | block | [tests/test_p10_readme.py:289](../../../tests/test_p10_readme.py#L289) |
| 93 | What the AI wrote and what I … | Claude Code wrote the code, the tests, the tools and the records, the main session on Claude Opus 5.5 and its… | decision | `docs/DECISIONS.md`:152; `docs/method/P9/report.md`:59; `docs/method/P6/report.md`:104 |
| 94 | What the AI wrote and what I … | I set the method it follows, answered the plan's interview, made every decision of docs/DECISIONS.md but one,… | decision | `docs/DECISIONS.md`:18; `docs/DECISIONS.md`:201; `docs/method/plan-interview.md`:1 |
| 95 | What the AI wrote and what I … | What was measured and how is in docs/method/. | record | [docs/method/P10/notes-outputs.txt:1899](../../../docs/method/P10/notes-outputs.txt#L1899) |
| 96 | The kit with agents | What runs: the commits an agent makes in a linked worktree go through the same hooks, which Git keeps in the … | test | [tests/test_install.py:558](../../../tests/test_install.py#L558); `docs/DECISIONS.md`:147; [tools/ci.sh:14](../../../tools/ci.sh#L14); [.github/workflows/ci.yml:22](../../../.github/workflows/ci.yml#L22) |
| 97 | The kit with agents | What is planned, for the portfolio's next project: a script of four steps, minimal access per agent, a read-o… | decision | `docs/DECISIONS.md`:147 |
| 98 | License and third parties | MIT. | record | [LICENSE:1](../../../LICENSE#L1); [pyproject.toml:10](../../../pyproject.toml#L10) |
| 99 | License and third parties | The alphanumeric CNPJ's letters and check digits, and a phone number's first digits by Anatel's Resolution 74… | record | `docs/method/facts-before-reserve.md`:8; `docs/method/facts-before-reserve.md`:30; `docs/PLAN.md`:65 |
| 100 | License and third parties | What the README says of gitleaks' release rests on decision 99; | decision | `docs/DECISIONS.md`:758 |
| 101 | License and third parties | Meta's and GitHub's pages are cited where they are used, each with the date it was read. | page | [docs/method/P10/readme-citations.json:12](../../../docs/method/P10/readme-citations.json#L12) |
| 102 | License and third parties | This README's order follows my reading of two sources, credited here with no quote and no claim made for them: | record | `docs/STATUS.md`:44; `docs/STATUS.md`:43 |
| 103 | License and third parties | Dex Horthy's talk on the AI Engineer channel and "No AI Slop: A Manifesto". | record | `docs/STATUS.md`:44; `docs/STATUS.md`:43; [docs/method/P10/notes-outputs.txt:7238](../../../docs/method/P10/notes-outputs.txt#L7238); [docs/method/P10/notes-outputs.txt:7241](../../../docs/method/P10/notes-outputs.txt#L7241); [docs/method/P10/notes-outputs.txt:7270](../../../docs/method/P10/notes-outputs.txt#L7270); [docs/method/P10/notes-outputs.txt:7271](../../../docs/method/P10/notes-outputs.txt#L7271) |
| 104 | Resumo em português | the block `lead-pt` | block | [tests/test_p10_readme.py:410](../../../tests/test_p10_readme.py#L410) |
| 105 | Resumo em português | Ele lê o conteúdo, os caminhos, as mensagens, as tags e as identidades, no commit e no push, e o histórico in… | decision | `docs/PLAN.md`:117 |
| 106 | Resumo em português | Foi medido numa reserva às cegas, escrita antes de qualquer código por um agente que nunca viu o código, e ro… | record | `docs/DECISIONS.md`:97; [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908) |

## What GitHub and the package show beside it

| What | Kind | Proof |
|---|---|---|
| the About, `tools/readme.py --about` | test | `tests/test_p10_readme.py`:390; `tests/test_p10_readme.py`:331 |
| the `pyproject`'s description | test | `tests/test_p10_readme.py`:398 |
| `kit --help`: "Blocks secrets and personal data before they reach a repository." | v1.1 | `docs/DECISIONS.md`:1038; `src/privacy_kit/cli.py`:204 |
| `src/privacy_kit/__init__.py`'s docstring | v1.1 | `docs/DECISIONS.md`:1038; `src/privacy_kit/__init__.py`:1 |
| the topics | at the publication | `docs/DECISIONS.md`:1102 |
| the release: its title `privacy-kit v1.0.0` and its one line `The README at this tag: https://github.com/<the account>/privacy-kit/blob/v1.0.0/README.md` | at the publication | `docs/DECISIONS.md`:1102; `docs/DECISIONS.md`:1106 |

## The items of the standard README and of the ideal list, in order

| The list | Its item | The README's heading | Found |
|---|---|---|---|
| The standard README | the first two sentences: the problem and the metric | Privacy kit | there |
| The standard README | how it runs, in one command | Try it | 13 commands from the clone to `kit status`; `kit install`, one of them, installs the hooks |
| The standard README | the main decision and what was discarded | The choices, and what was discarded | there |
| The standard README | the baseline and the result, in numbers, with the set's size | How it was measured | there |
| The standard README | the cost and the time | Time and cost | there |
| The standard README | 3 to 5 failures the pre-flight, the pre-mortem and the skeptic caught, each with its fix's test | What the checks caught | there: 1 by the pre-mortem, 2 by P9's blind review, each finding checked, 1 by the CI, each with its fix's test and who caught it (decision 140, its note) |
| The standard README | what the AI wrote and what the owner decided | What the AI wrote and what I decided | there |
| The standard README | in the kit, what it does not catch, early | What it does not catch | there |
| The standard README | its order | — | the README's order differs from the list's at 1 places |
| The ideal README's list | 1. the title and the first sentence | Privacy kit | there |
| The ideal README's list | 2. the blind result | Privacy kit | there |
| The ideal README's list | 3. an example of the kit refusing | Try it | there |
| The ideal README's list | 4. how to try it | Try it | there |
| The ideal README's list | 5. what it blocks | What it blocks | the line on what the kit adds to gitleaks left out: no recorded proof for it |
| The ideal README's list | 6. what it does not catch | What it does not catch | there |
| The ideal README's list | 7. the known false alarms | Known false alarms | there |
| The ideal README's list | 8. how it was measured: the blind reserve and the code measured | The blind reserve, the main measure | there |
| The ideal README's list | 9. gitleaks beside it | gitleaks beside the kit | there |
| The ideal README's list | 10. the clean set and the public corpus | A public corpus | there |
| The ideal README's list | 11. time and cost | Time and cost | there |
| The ideal README's list | 12. the choices, what was discarded and what waits | The choices, and what was discarded | there |
| The ideal README's list | 13. how it was made | How it was made | there |
| The ideal README's list | 14. the tests and the mutants | Mutants and tests | there |
| The ideal README's list | 15. the real use, only what the record proves | What else the records hold | there |
| The ideal README's list | 16. what the AI wrote and what the owner decided | What the AI wrote and what I decided | there |
| The ideal README's list | 17. the kit with agents | The kit with agents | there |
| The ideal README's list | 18. the license, the credits and the third parties | License and third parties | who maintains it, optional in the list, left out |
| The ideal README's list | 19. the summary in Portuguese | Resumo em português | there |
| The ideal README's list | its order | — | the README's order differs from the list's at 1 places |
