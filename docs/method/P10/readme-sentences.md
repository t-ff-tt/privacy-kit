# The README and the pages it links, sentence by sentence (decisions 140 to 145 and 154)

*Built by a script of the session notes from each page's own text, its units in order; each proof's citation is checked by `tools/citations.py` ([readme-sentences-citations.json](readme-sentences-citations.json)); a generated block's proof is the test that checks it against its record. The kinds: a record, a test, a decision, a page, the clean clone, a block, or context, which promises nothing. Made again at P10b, when the README's sections moved to their pages.*

## The README

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | Privacy kit | the block `lead` | block | [tests/test_p10_readme.py:392](../../../tests/test_p10_readme.py#L392); `docs/DECISIONS.md`:1079; `docs/DECISIONS.md`:1197 |
| 2 | Privacy kit | ``` / $ git commit -m "A commit holding a token" / kit: private terms: off: no list at ~/.config/privacy-kit/… | record | [docs/method/P10/notes-outputs.txt:1879](../../../docs/method/P10/notes-outputs.txt#L1879); [docs/method/P10/notes-outputs.txt:1881](../../../docs/method/P10/notes-outputs.txt#L1881); [docs/method/P10/notes-outputs.txt:1882](../../../docs/method/P10/notes-outputs.txt#L1882); [docs/method/P10/notes-outputs.txt:1883](../../../docs/method/P10/notes-outputs.txt#L1883) |
| 3 | Privacy kit | **The blind test: 372 of 372 cases came out as expected.** An AI agent that never saw the code wrote them bef… | record | `docs/DECISIONS.md`:101; [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908); [docs/method/P9/notes-outputs.txt:4845](../../../docs/method/P9/notes-outputs.txt#L4845); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 4 | Privacy kit | Of the 44 must-block secrets in them that gitleaks, an open-source scanner, also read, it caught 20 and the k… | record | [docs/method/P9/notes-outputs.txt:4917](../../../docs/method/P9/notes-outputs.txt#L4917); [docs/method/P9/notes-outputs.txt:4918](../../../docs/method/P9/notes-outputs.txt#L4918); [docs/method/P9/notes-outputs.txt:4919](../../../docs/method/P9/notes-outputs.txt#L4919); [docs/method/P9/notes-outputs.txt:4920](../../../docs/method/P9/notes-outputs.txt#L4920); [tests/test_p10b_pages.py:151](../../../tests/test_p10b_pages.py#L151) |
| 5 | Privacy kit | The cases come from the kit's own promise, which favors the kit; why gitleaks caught no password was not reco… | record | `docs/DECISIONS.md`:101; `docs/DECISIONS.md`:1204; [docs/method/R/checks.txt:16](../../../docs/method/R/checks.txt#L16) |
| 6 | Privacy kit | **Among what v1.0.0 lets through with no alarm:** a password with a type annotation, or a prefix such as `f`,… | record | `docs/DECISIONS.md`:1190; [docs/method/P10b/notes-outputs.txt:372](../../../docs/method/P10b/notes-outputs.txt#L372); [docs/method/P10b/notes-outputs.txt:225](../../../docs/method/P10b/notes-outputs.txt#L225); [docs/method/P10b/notes-outputs.txt:226](../../../docs/method/P10b/notes-outputs.txt#L226); [docs/method/P10b/notes-outputs.txt:227](../../../docs/method/P10b/notes-outputs.txt#L227) |
| 7 | Privacy kit | GitHub's newest installation token; and two kinds of file it takes for text, a PDF with no NUL byte and a Git… | record | [docs/method/P10b/notes-outputs.txt:228](../../../docs/method/P10b/notes-outputs.txt#L228); [docs/method/P10b/notes-outputs.txt:229](../../../docs/method/P10b/notes-outputs.txt#L229) |
| 8 | Privacy kit | The fixes are proposed for v1.1. | decision | `docs/DECISIONS.md`:1171; `docs/DECISIONS.md`:1190 |
| 9 | Privacy kit | It guards against carelessness, not against someone who means to leak. | decision | `docs/PLAN.md`:26 |
| 10 | Privacy kit | Python 3.13 or newer, on macOS or Linux; no dependency, no AI at run time, no service, no cost. | record | `docs/DECISIONS.md`:38; [pyproject.toml:11](../../../pyproject.toml#L11); [pyproject.toml:12](../../../pyproject.toml#L12); [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551) |
| 11 | Privacy kit | A script writes every measured number here from a committed record. | test | [tools/readme.py:4](../../../tools/readme.py#L4); [tests/test_p10b_pages.py:111](../../../tests/test_p10b_pages.py#L111); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 12 | Privacy kit | Resumo em português | context | — |
| 13 | Try it | ```sh / git clone --branch v1.0.0 <repository-url> privacy-kit / python3 -m venv ~/.privacy-kit / ~/.privacy-… | clean clone | [tests/test_p10_clean_clone.py:110](../../../tests/test_p10_clean_clone.py#L110); [tests/test_p10_clean_clone.py:102](../../../tests/test_p10_clean_clone.py#L102); [tools/ci.sh:16](../../../tools/ci.sh#L16); [docs/method/P10/notes-outputs.txt:6460](../../../docs/method/P10/notes-outputs.txt#L6460) |
| 14 | Try it | Put this page's address in place of `<repository-url>`. | test | [tests/test_p10_clean_clone.py:102](../../../tests/test_p10_clean_clone.py#L102); `docs/DECISIONS.md`:1050 |
| 15 | Try it | The first three install it, outside your repositories. | decision | `docs/DECISIONS.md`:358 |
| 16 | Try it | The rest try it in an empty one. | context | — |
| 17 | Try it | In your own, before the next commit, start at `mkdir`, with your name and e-mail: that list says who may comm… | decision | `docs/DECISIONS.md`:512; `docs/DECISIONS.md`:524; [tests/test_install.py:114](../../../tests/test_install.py#L114) |
| 18 | Try it | `kit install` never writes over a hook you have. | test | `docs/DECISIONS.md`:43; [tests/test_install.py:124](../../../tests/test_install.py#L124) |
| 19 | Try it | Before you publish, `kit repository` reads the whole history. | decision | `docs/DECISIONS.md`:175; `docs/PLAN.md`:117 |
| 20 | Architecture | the block `architecture` | block | [tests/test_p10b_architecture.py:50](../../../tests/test_p10b_architecture.py#L50); [tests/test_p10b_architecture.py:59](../../../tests/test_p10b_architecture.py#L59); [tests/test_p10b_architecture.py:82](../../../tests/test_p10b_architecture.py#L82); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 21 | Architecture | Code decides, by fixed rules. | record | `AGENTS.md`:52; `docs/PLAN.md`:19 |
| 22 | Architecture | A person decides in three lists: who may commit, what passes, the private terms. | decision | `docs/DECISIONS.md`:74; `docs/DECISIONS.md`:68; `docs/PLAN.md`:125 |
| 23 | Architecture | **At what size it slows down.** On a MacBook Air, Apple M4, the pre-commit hook alone takes 0.46 s for ten fi… | record | [docs/method/P9/notes-outputs.txt:5492](../../../docs/method/P9/notes-outputs.txt#L5492); [docs/method/P9/notes-outputs.txt:5493](../../../docs/method/P9/notes-outputs.txt#L5493); [docs/method/P10/notes-outputs.txt:656](../../../docs/method/P10/notes-outputs.txt#L656); [tests/test_p10b_pages.py:151](../../../tests/test_p10b_pages.py#L151) |
| 24 | Architecture | The first push of a new branch or tag rereads its whole history, as `kit repository` does: 42 s for a thousan… | record | [docs/method/P9/notes-outputs.txt:5498](../../../docs/method/P9/notes-outputs.txt#L5498); [docs/method/P10b/notes-outputs.txt:394](../../../docs/method/P10b/notes-outputs.txt#L394); [docs/method/P10b/notes-outputs.txt:395](../../../docs/method/P10b/notes-outputs.txt#L395); `docs/DECISIONS.md`:594 |
| 25 | Architecture | Past that, the kit asks the push's destination what it already has (76): the kit's one use of the network. | test | `docs/DECISIONS.md`:594; [tests/test_push.py:341](../../../tests/test_push.py#L341); [tests/test_push.py:368](../../../tests/test_push.py#L368); [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551) |
| 26 | Architecture | A CI that rereads ten thousand at every push would take about 7 minutes (estimate). | record | [docs/method/P9/notes-outputs.txt:5498](../../../docs/method/P9/notes-outputs.txt#L5498); [tests/test_p10b_pages.py:151](../../../tests/test_p10b_pages.py#L151) |
| 27 | Architecture | A team needs that run as its gate, since a new clone has no hook. | decision | `docs/DECISIONS.md`:43; `docs/PLAN.md`:28 |
| 28 | Architecture | **The trade that weighs most:** a file the kit knows it cannot read, too big, binary or too slow, stops the c… | test | `docs/DECISIONS.md`:54; [tests/test_commit.py:143](../../../tests/test_commit.py#L143); [tests/test_commit.py:172](../../../tests/test_commit.py#L172); `docs/PLAN.md`:87 |
| 29 | Architecture | It costs a stop with no finding, and buys that "not read" is not taken for "clean", but for the two files abo… | record | [docs/method/P10/notes-outputs.txt:523](../../../docs/method/P10/notes-outputs.txt#L523); [docs/method/P10b/notes-outputs.txt:229](../../../docs/method/P10b/notes-outputs.txt#L229) |
| 30 | What it blocks | The shapes at the top, in contents, paths, messages, tags and branch names; and a commit by anyone off your l… | decision | `docs/PLAN.md`:116; `docs/DECISIONS.md`:74; `docs/DECISIONS.md`:567 |
| 31 | What it blocks | Data invented to be invalid passes: a wrong check digit, `example.com`. | decision | `docs/DECISIONS.md`:61 |
| 32 | What it blocks | Each shape and the exit codes. | context | — |
| 33 | What it does not catch | A name or an address in free text. | record | `docs/not-caught.md`:21 |
| 34 | What it does not catch | What is inside an image, a PDF or another binary. | record | `docs/not-caught.md`:22; `docs/not-caught.md`:23 |
| 35 | What it does not catch | A token of any other vendor: a general scanner belongs beside it. | record | `docs/not-caught.md`:42; [docs/method/P10/notes-outputs.txt:635](../../../docs/method/P10/notes-outputs.txt#L635) |
| 36 | What it does not catch | A commit and a push both made with `--no-verify`. | record | `docs/not-caught.md`:5; `docs/DECISIONS.md`:43 |
| 37 | What it does not catch | Windows: no test runs there. | record | `docs/not-caught.md`:40 |
| 38 | What it does not catch | The 49 known limits. | test | [tests/test_p10_readme.py:312](../../../tests/test_p10_readme.py#L312); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 39 | Known false alarms | In 15,734 files of three public Python repositories, 533 raised a password alarm, 424 of them in tests; nobod… | record | `docs/DECISIONS.md`:237; `docs/DECISIONS.md`:1026; [docs/method/P10/notes-outputs.txt:549](../../../docs/method/P10/notes-outputs.txt#L549); `docs/PLAN.md`:248; [tests/test_p10b_pages.py:151](../../../tests/test_p10b_pages.py#L151) |
| 40 | Known false alarms | Of 100,000 random 11-digit ids, 8.5% read as a phone or a CPF. | record | [docs/method/P10/notes-outputs.txt:650](../../../docs/method/P10/notes-outputs.txt#L650); [tests/test_p10_readme.py:319](../../../tests/test_p10_readme.py#L319) |
| 41 | Known false alarms | The way out is an exception for one excerpt. | record | `docs/false-alarms.md`:5; [docs/method/P10b/notes-outputs.txt:322](../../../docs/method/P10b/notes-outputs.txt#L322) |
| 42 | Why it is built this way | The numbers are decisions; | test | [tests/test_p10b_pages.py:132](../../../tests/test_p10b_pages.py#L132) |
| 43 | Why it is built this way | the choices, whole. | context | — |
| 44 | Why it is built this way | **Three hooks, at the commit and at the push** (7). | decision | `docs/DECISIONS.md`:43 |
| 45 | Why it is built this way | Only the push sees everything that leaves. | decision | `docs/DECISIONS.md`:44 |
| 46 | Why it is built this way | Discarded: one hook alone. | decision | `docs/DECISIONS.md`:45 |
| 47 | Why it is built this way | **The standard library alone** (6). | decision | `docs/DECISIONS.md`:38 |
| 48 | Why it is built this way | A hook runs on every commit, and each package is one more thing to trust. | decision | `docs/DECISIONS.md`:39 |
| 49 | Why it is built this way | Discarded: the pre-commit framework. | decision | `docs/DECISIONS.md`:40 |
| 50 | Why it is built this way | **Only what can be real** (10): a valid check digit, a real area code. | decision | `docs/DECISIONS.md`:61; `docs/DECISIONS.md`:62 |
| 51 | Why it is built this way | Discarded: asking for a word such as "CPF" nearby, which misses a bare column. | decision | `docs/DECISIONS.md`:63 |
| 52 | Why it is built this way | **A blind reserve as the main measure** (16). | decision | `docs/DECISIONS.md`:101 |
| 53 | Why it is built this way | Discarded: cases by whoever wrote the rules. | decision | `docs/DECISIONS.md`:102 |
| 54 | Why it is built this way | **gitleaks as the baseline** (15). | decision | `docs/DECISIONS.md`:93 |
| 55 | Why it is built this way | Discarded: trufflehog, which checks a secret with its vendor unless told not to. | decision | `docs/DECISIONS.md`:95 |
| 56 | How it was measured | the block `secrets` | block | [tests/test_p10b_pages.py:160](../../../tests/test_p10b_pages.py#L160); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 57 | How it was measured | One or two cases may be chance. | decision | `AGENTS.md`:224 |
| 58 | How it was measured | Now public, the set measures no later version blind. | test | [tests/test_p10_reserve.py:25](../../../tests/test_p10_reserve.py#L25); `docs/DECISIONS.md`:101 |
| 59 | How it was measured | The method, the other sets and the times. | context | — |
| 60 | How it was made | Claude Code wrote the code, the tests and the records. | decision | `docs/DECISIONS.md`:158 |
| 61 | How it was made | I set the method, made every decision but the license, and let no push go without my ok. | decision | `docs/DECISIONS.md`:19; `docs/DECISIONS.md`:208; `docs/DECISIONS.md`:1161 |
| 62 | How it was made | The briefs to its agents, by role: 23 checkers, 8 blind reviewers, 3 pre-mortem readers, 3 skeptics, 2 fact r… | test | `docs/DECISIONS.md`:1093; [tests/test_p10_readme.py:430](../../../tests/test_p10_readme.py#L430); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 63 | How it was made | On the frozen code, all 1,025 planted defects were caught, each by its own test; 67 early tests have neither … | record | [tests/test_p10_readme.py:260](../../../tests/test_p10_readme.py#L260); [tests/test_p10b_pages.py:138](../../../tests/test_p10b_pages.py#L138); `docs/DECISIONS.md`:877; [tests/test_p10_readme.py:305](../../../tests/test_p10_readme.py#L305) |
| 64 | How it was made | The kit's hooks refused my own records 9 times. | record | `docs/DECISIONS.md`:794; [tests/test_p10_readme.py:289](../../../tests/test_p10_readme.py#L289) |
| 65 | How it was made | Caught before the blind run, each with its fix's test: | record | [docs/method/P9/red.txt:617](../../../docs/method/P9/red.txt#L617); [docs/method/P9/red.txt:1351](../../../docs/method/P9/red.txt#L1351) |
| 66 | How it was made | The pre-mortem: two folders merged on a disk that ignores case, and gitleaks' side failed (GS12, GS13). | test | `docs/DECISIONS.md`:990; `docs/method/P9/report.md`:72; [tests/test_p9_gitleaks.py:204](../../../tests/test_p9_gitleaks.py#L204); [tests/test_p9_gitleaks.py:209](../../../tests/test_p9_gitleaks.py#L209) |
| 67 | How it was made | A blind review: a relative result folder would have spent the one run with no result (LA5, LA6). | test | `docs/DECISIONS.md`:935; `docs/method/P9/report.md`:70; [tests/test_p9_launch.py:128](../../../tests/test_p9_launch.py#L128); [tests/test_p9_launch.py:143](../../../tests/test_p9_launch.py#L143) |
| 68 | How it was made | The same review: one case's error took gitleaks' whole side down (GS9, GS10). | test | `docs/method/P9/report.md`:70; [tests/test_p9_gitleaks.py:159](../../../tests/test_p9_gitleaks.py#L159); [tests/test_p9_gitleaks.py:165](../../../tests/test_p9_gitleaks.py#L165) |
| 69 | How it was made | The process and its counts. | context | — |
| 70 | The kit with agents | An agent's commits, from a linked worktree too, go through the same hooks. | test | [tests/test_install.py:558](../../../tests/test_install.py#L558) |
| 71 | The kit with agents | Give each agent a worktree of its own: in a shared one, what another process stages while the hooks run enter… | record | [docs/method/P10b/notes-outputs.txt:384](../../../docs/method/P10b/notes-outputs.txt#L384); [docs/method/P10b/notes-outputs.txt:405](../../../docs/method/P10b/notes-outputs.txt#L405); `docs/PLAN.md`:116 |
| 72 | The kit with agents | Planned, for the next project: minimal access per agent, a read-only token, a log of the calls, one agent's c… | decision | `docs/DECISIONS.md`:152 |
| 73 | The kit with agents | MIT. | record | [LICENSE:1](../../../LICENSE#L1); [pyproject.toml:10](../../../pyproject.toml#L10) |
| 74 | The kit with agents | Sources and credits. | context | — |
| 75 | Resumo em português | the block `lead-pt` | block | [tests/test_p10_readme.py:414](../../../tests/test_p10_readme.py#L414) |
| 76 | Resumo em português | Medido às cegas: 372 de 372. | record | `docs/DECISIONS.md`:101; [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 77 | Resumo em português | Algumas formas comuns de senha ainda passam caladas na v1.0.0. | record | `docs/DECISIONS.md`:1190; [docs/method/P10b/notes-outputs.txt:225](../../../docs/method/P10b/notes-outputs.txt#L225) |

## `docs/usage.md`

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | Using the kit | *What the README leaves to this page (decision 154): how each command is used, each shape the kit blocks and … | decision | `docs/DECISIONS.md`:1178 |
| 2 | Using the kit | What passes with no alarm is in not-caught.md.* | context | — |
| 3 | The commands | the block `try` | block | [tests/test_p10_readme.py:358](../../../tests/test_p10_readme.py#L358); [tools/clean_clone.py:3](../../../tools/clean_clone.py#L3); [tools/ci.sh:16](../../../tools/ci.sh#L16) |
| 4 | The commands | The kit lives in a virtual environment outside your repositories, and `kit install` writes the three hooks to… | test | `docs/DECISIONS.md`:43; [tests/test_install.py:114](../../../tests/test_install.py#L114); [tests/test_install.py:124](../../../tests/test_install.py#L124); [tests/test_install.py:139](../../../tests/test_install.py#L139) |
| 5 | The commands | The identities list comes before the first commit, with your own name and e-mail, and the kit reads it from t… | decision | `docs/DECISIONS.md`:512; `docs/DECISIONS.md`:524; [docs/method/P10/notes-outputs.txt:1322](../../../docs/method/P10/notes-outputs.txt#L1322) |
| 6 | The commands | A line that Git would write otherwise, as a name that ends in a comma, is refused, exit 4, and named by its n… | record | `docs/DECISIONS.md`:680; [docs/method/P10b/notes-outputs.txt:399](../../../docs/method/P10b/notes-outputs.txt#L399) |
| 7 | The commands | `kit status` says whether the three hooks are the kit's and would run. | test | [tests/test_install.py:286](../../../tests/test_install.py#L286); [tests/test_install.py:319](../../../tests/test_install.py#L319) |
| 8 | The commands | Then commit as usual. | context | — |
| 9 | The commands | A commit holding a secret or a personal datum stops, and the kit names the place and the type, never the valu… | test | [tests/test_commit.py:63](../../../tests/test_commit.py#L63); [tests/test_commit.py:184](../../../tests/test_commit.py#L184); `docs/DECISIONS.md`:54; `docs/PLAN.md`:93; `docs/PLAN.md`:94 |
| 10 | The commands | The README shows one: a file holding a planted token, committed in a home with no private terms list. | record | [docs/method/P10/notes-outputs.txt:1879](../../../docs/method/P10/notes-outputs.txt#L1879); [docs/method/P10/notes-outputs.txt:1880](../../../docs/method/P10/notes-outputs.txt#L1880) |
| 11 | The commands | The commit exits 1. | record | [docs/method/P10/notes-outputs.txt:1880](../../../docs/method/P10/notes-outputs.txt#L1880); [tests/test_commit.py:63](../../../tests/test_commit.py#L63) |
| 12 | The commands | Before you publish, `kit repository` reads the whole history, every branch and tag. | decision | `docs/DECISIONS.md`:175; `docs/PLAN.md`:117 |
| 13 | The commands | Past a thousand commits, run `git fetch` before the first push of a new branch or tag: the kit leaves out onl… | record | `docs/DECISIONS.md`:594; [docs/method/P10b/notes-outputs.txt:397](../../../docs/method/P10b/notes-outputs.txt#L397); [docs/method/P10b/notes-outputs.txt:398](../../../docs/method/P10b/notes-outputs.txt#L398) |
| 14 | The commands | The private terms cost in proportion to their list: with 500 terms, a file of 1 MiB comes near the 2 s limit,… | record | `docs/DECISIONS.md`:539; [docs/method/P10b/notes-outputs.txt:401](../../../docs/method/P10b/notes-outputs.txt#L401); [docs/method/P10b/notes-outputs.txt:402](../../../docs/method/P10b/notes-outputs.txt#L402) |
| 15 | What it blocks | **Secrets:** a private-key block (PEM, OpenSSH, PGP); a token with one of six vendors' prefixes (GitHub, Anth… | record | `docs/DECISIONS.md`:61; `docs/method/facts-before-reserve.md`:26; [docs/method/P9/notes-outputs.txt:4889](../../../docs/method/P9/notes-outputs.txt#L4889); [docs/method/P9/notes-outputs.txt:4900](../../../docs/method/P9/notes-outputs.txt#L4900); [docs/method/P9/notes-outputs.txt:4881](../../../docs/method/P9/notes-outputs.txt#L4881); [docs/method/P9/notes-outputs.txt:4904](../../../docs/method/P9/notes-outputs.txt#L4904); [docs/method/P9/notes-outputs.txt:4869](../../../docs/method/P9/notes-outputs.txt#L4869) |
| 16 | What it blocks | **Personal data:** a CPF and a CNPJ, numeric and alphanumeric, by their check digits; a phone number with an … | record | `docs/DECISIONS.md`:61; `docs/PLAN.md`:65; [docs/method/P9/notes-outputs.txt:4861](../../../docs/method/P9/notes-outputs.txt#L4861); [docs/method/P9/notes-outputs.txt:4853](../../../docs/method/P9/notes-outputs.txt#L4853); [docs/method/P9/notes-outputs.txt:4885](../../../docs/method/P9/notes-outputs.txt#L4885); [docs/method/P9/notes-outputs.txt:4865](../../../docs/method/P9/notes-outputs.txt#L4865); [docs/method/P9/notes-outputs.txt:4873](../../../docs/method/P9/notes-outputs.txt#L4873) |
| 17 | What it blocks | **Your own words:** a private terms list that lives outside the repository, read by the hooks and never print… | record | `docs/DECISIONS.md`:68; [docs/method/P9/notes-outputs.txt:4893](../../../docs/method/P9/notes-outputs.txt#L4893) |
| 18 | What it blocks | **Identities:** each commit's author and committer, each annotated tag's tagger and each identity trailer mus… | record | `docs/DECISIONS.md`:74; [docs/method/P9/notes-outputs.txt:4877](../../../docs/method/P9/notes-outputs.txt#L4877) |
| 19 | What it blocks | **Where:** a file's content and its path, the commit message, a tag's name and message, and the name of each … | decision | `docs/PLAN.md`:116 |
| 20 | What it blocks | **when:** at the commit (the pre-commit and the commit-msg hooks), at the push (the pre-push hook, every comm… | decision | `docs/DECISIONS.md`:43; `docs/PLAN.md`:114; `docs/PLAN.md`:115 |
| 21 | The exit codes | The exit codes: 0, clean; 1, blocked; 2, a usage error; 3, review (a file too big, binary or unreadable; a se… | test | `docs/DECISIONS.md`:54; `docs/PLAN.md`:96; [docs/method/P9/notes-outputs.txt:5494](../../../docs/method/P9/notes-outputs.txt#L5494); [docs/method/P10b/notes-outputs.txt:377](../../../docs/method/P10b/notes-outputs.txt#L377); [src/privacy_kit/terms.py:74](../../../src/privacy_kit/terms.py#L74); [src/privacy_kit/terms.py:72](../../../src/privacy_kit/terms.py#L72); [src/privacy_kit/cli.py:39](../../../src/privacy_kit/cli.py#L39); [src/privacy_kit/cli.py:45](../../../src/privacy_kit/cli.py#L45) |
| 22 | The exit codes | A finding wins over review. | test | [tests/test_cli.py:106](../../../tests/test_cli.py#L106) |
| 23 | The exit codes | The data a test writes on purpose invalid passes: a wrong check digit, a reserved domain such as `example.com… | decision | `docs/DECISIONS.md`:61 |

## `docs/how-it-was-measured.md`

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | How it was measured | *What the README leaves to this page (decision 154): the blind run, gitleaks beside the kit, the planted and … | decision | `docs/DECISIONS.md`:1178 |
| 2 | How it was measured | the block `headline` | block | [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72); [docs/method/P9/notes-outputs.txt:4908](../../../docs/method/P9/notes-outputs.txt#L4908) |
| 3 | How it was measured | Python 3.13 or newer, the standard library alone at run time, no AI, and no network connection of its own: on… | record | `docs/DECISIONS.md`:38; `docs/DECISIONS.md`:594; [pyproject.toml:11](../../../pyproject.toml#L11); [pyproject.toml:12](../../../pyproject.toml#L12); [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551) |
| 4 | How it was measured | It guards against carelessness, a person's or an agent's, not against someone who means to leak; the blind nu… | decision | `docs/PLAN.md`:26; `docs/PLAN.md`:275; `docs/DECISIONS.md`:776 |
| 5 | How it was measured | To try it, the commands of Try it. | context | — |
| 6 | How it was measured | Every measured number in the README and on this page is a block or a marked number that `tools/readme.py` wri… | test | [tools/readme.py:4](../../../tools/readme.py#L4); [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32) |
| 7 | How it was measured | The kit measured is the code of `40cbbfb`, frozen before the blind reserve was read; v1.0.0 differs from it, … | record | `docs/DECISIONS.md`:1007; `docs/DECISIONS.md`:1012; [docs/method/P10/notes-outputs.txt:1553](../../../docs/method/P10/notes-outputs.txt#L1553) |
| 8 | The blind reserve, the main m… | Before any code existed, one agent (Claude Opus 5.5, at its highest effort) read only three files of this rep… | record | `docs/DECISIONS.md`:101; `docs/DECISIONS.md`:102; [docs/method/R/checks.txt:14](../../../docs/method/R/checks.txt#L14); [docs/method/R/checks.txt:15](../../../docs/method/R/checks.txt#L15); [docs/method/R/checks.txt:16](../../../docs/method/R/checks.txt#L16) |
| 9 | The blind reserve, the main m… | Every value of the reserve, the planted and the clean sets is synthetic, built at run time; the corpus is pub… | decision | `docs/DECISIONS.md`:101; `AGENTS.md`:405 |
| 10 | The blind reserve, the main m… | The reserve froze by the sha256 of each of its files (decision 16), nobody read it until the code froze, and … | record | `docs/DECISIONS.md`:101; [docs/method/P9/notes-outputs.txt:4845](../../../docs/method/P9/notes-outputs.txt#L4845); `docs/PLAN.md`:282 |
| 11 | The blind reserve, the main m… | It is in reserve/ now, byte for byte, checked against decision 16 by the suite. | test | [tests/test_p10_reserve.py:25](../../../tests/test_p10_reserve.py#L25); [docs/method/P10/notes-outputs.txt:690](../../../docs/method/P10/notes-outputs.txt#L690) |
| 12 | The blind reserve, the main m… | the block `reserve-result` | block | [tests/test_p10_readme.py:159](../../../tests/test_p10_readme.py#L159) |
| 13 | The blind reserve, the main m… | The count works both ways: after the result, fabricated cases with their expected result swapped on purpose c… | record | `docs/method/P9/report.md`:75 |
| 14 | The blind reserve, the main m… | What the number leaves out: cases outside the reserve's families; the whole-repository mode, which the reserv… | decision | `docs/PLAN.md`:275; `docs/DECISIONS.md`:776 |
| 15 | The blind reserve, the main m… | The kit has no AI model, so the deletion test and the average of 5 runs of the method (AGENTS.md, 7) do not a… | decision | `docs/PLAN.md`:19 |
| 16 | The blind reserve, the main m… | How the run reads its cases (decisions 84, 104, 127 to 129): the harness builds each case by Git's own plumbi… | decision | `docs/DECISIONS.md`:669; `docs/DECISIONS.md`:816; `docs/DECISIONS.md`:979; `docs/DECISIONS.md`:990; `docs/DECISIONS.md`:999 |
| 17 | The blind reserve, the main m… | A finding line the runner cannot read is `incoherent`, not `unread`. | decision | `docs/PLAN.md`:245 |
| 18 | The blind reserve, the main m… | A case whose two paths differ only in case is refused at the read, `interface: files: a path repeats`, and co… | decision | `docs/DECISIONS.md`:979 |
| 19 | The blind reserve, the main m… | The runner places each finding's file by the kit's own order and by its bracket's types; a bracket with no sh… | decision | `docs/PLAN.md`:256 |
| 20 | gitleaks beside the kit | The baseline is gitleaks v8.30.1, pinned by three sha256, the archive's checked against its line in the relea… | record | `docs/DECISIONS.md`:778; [docs/method/P8/notes-outputs.txt:113](../../../docs/method/P8/notes-outputs.txt#L113); `docs/PLAN.md`:246 |
| 21 | gitleaks beside the kit | It ran on the reserve's secrets in a temporary folder, with `--redact`, and its report was checked to carry n… | decision | `docs/DECISIONS.md`:851 |
| 22 | gitleaks beside the kit | Each case's values came by type from its expected line; a case whose value a type's form does not give leaves… | record | `docs/DECISIONS.md`:886; `docs/DECISIONS.md`:999; [docs/method/P9/notes-outputs.txt:4921](../../../docs/method/P9/notes-outputs.txt#L4921) |
| 23 | gitleaks beside the kit | the block `reserve-gitleaks` | block | [tests/test_p10b_pages.py:32](../../../tests/test_p10b_pages.py#L32); [tests/test_p10b_pages.py:167](../../../tests/test_p10b_pages.py#L167); [docs/method/P10b/notes-outputs.txt:410](../../../docs/method/P10b/notes-outputs.txt#L410) |
| 24 | gitleaks beside the kit | With so few cases a row, a difference of one or two cases may be chance. | decision | `AGENTS.md`:224 |
| 25 | gitleaks beside the kit | For tokens outside the kit's six vendors' formats, which the kit does not catch, a general scanner such as gi… | record | `docs/not-caught.md`:42; [docs/method/P10/notes-outputs.txt:635](../../../docs/method/P10/notes-outputs.txt#L635) |
| 26 | The planted set | the block `planted` | block | [tests/test_p10_readme.py:211](../../../tests/test_p10_readme.py#L211); [tests/test_p10_readme.py:221](../../../tests/test_p10_readme.py#L221); [docs/method/P10/notes-outputs.txt:270](../../../docs/method/P10/notes-outputs.txt#L270) |
| 27 | The planted set | the block `planted-why` | block | [tests/test_p10_readme.py:211](../../../tests/test_p10_readme.py#L211) |
| 28 | The planted set | None of the set's passwords could reach that entropy: each is a word of five or six syllables, whose entropy … | record | [docs/method/P10/notes-outputs.txt:635](../../../docs/method/P10/notes-outputs.txt#L635); [docs/method/P10b/notes-outputs.txt:407](../../../docs/method/P10b/notes-outputs.txt#L407); [tests/test_p10b_pages.py:176](../../../tests/test_p10b_pages.py#L176) |
| 29 | The planted set | So that row says nothing of gitleaks on a random password. | context | — |
| 30 | The planted set | Why it caught none of the reserve's passwords was not recorded, and the reserve was not measured again to lea… | decision | `docs/DECISIONS.md`:1204 |
| 31 | The planted set | Nor do the set's totals say how wide a rule is, since the set holds few shapes of each type: in a copy of the… | record | [docs/method/P10b/notes-outputs.txt:439](../../../docs/method/P10b/notes-outputs.txt#L439); [docs/method/P10b/notes-outputs.txt:467](../../../docs/method/P10b/notes-outputs.txt#L467) |
| 32 | The clean set | the block `clean` | block | [tests/test_p10_readme.py:72](../../../tests/test_p10_readme.py#L72) |
| 33 | The clean set | The kit's zeros speak of these traps alone: in a copy changed to stop four other shapes that must pass, among… | record | [docs/method/P10b/notes-outputs.txt:455](../../../docs/method/P10b/notes-outputs.txt#L455); [docs/method/P10b/notes-outputs.txt:467](../../../docs/method/P10b/notes-outputs.txt#L467) |
| 34 | A public corpus | The kit's alarms on three public Python repositories, pinned by commit; a count of alarms, not of errors, sin… | decision | `docs/DECISIONS.md`:85; `docs/PLAN.md`:248 |
| 35 | A public corpus | the block `corpus` | block | [tests/test_p10_readme.py:245](../../../tests/test_p10_readme.py#L245) |
| 36 | What was measured | the block `measured` | block | [tests/test_p10_readme.py:371](../../../tests/test_p10_readme.py#L371) |
| 37 | Time and cost | the block `times` | block | [tests/test_p10_readme.py:277](../../../tests/test_p10_readme.py#L277) |
| 38 | Time and cost | The lines on a commit and on the installed hook time what the pre-commit hook runs, alone. | record | [tools/timing.py:88](../../../tools/timing.py#L88); [tools/timing.py:101](../../../tools/timing.py#L101) |
| 39 | Time and cost | A whole `git commit` runs the commit-msg hook too, and took 1.50 times the pre-commit hook's time, on ten fil… | record | [docs/method/P10b/notes-outputs.txt:432](../../../docs/method/P10b/notes-outputs.txt#L432); [tests/test_p10b_pages.py:176](../../../tests/test_p10b_pages.py#L176) |
| 40 | Time and cost | At P10's close the same measures ran again on the same machine: each time came out longer, and each stayed wi… | record | [docs/method/P10/notes-outputs.txt:7546](../../../docs/method/P10/notes-outputs.txt#L7546); [docs/method/P10/notes-outputs.txt:7544](../../../docs/method/P10/notes-outputs.txt#L7544) |
| 41 | Time and cost | The kit costs nothing to run: no AI and no service, and no network connection of its own but the pre-push's q… | record | [docs/method/P10/notes-outputs.txt:1551](../../../docs/method/P10/notes-outputs.txt#L1551); `docs/DECISIONS.md`:38; `docs/DECISIONS.md`:594 |
| 42 | Time and cost | The CI runs the tests and the whole-repository mode on Ubuntu and on macOS, each with Python 3.13 and 3.15, o… | test | [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [.github/workflows/ci.yml:16](../../../.github/workflows/ci.yml#L16); [.github/workflows/ci.yml:17](../../../.github/workflows/ci.yml#L17); [tools/ci.sh:14](../../../tools/ci.sh#L14); [docs/method/P10/notes-outputs.txt:5393](../../../docs/method/P10/notes-outputs.txt#L5393); [docs/method/P10/notes-outputs.txt:5369](../../../docs/method/P10/notes-outputs.txt#L5369) |

## `docs/how-it-was-made.md`

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | How it was made | *What the README leaves to this page (decision 154): the method and its records, what the checks caught, the … | decision | `docs/DECISIONS.md`:1178 |
| 2 | How it was made | Claude Code wrote the kit by a written method (AGENTS.md): each step's expectation before its code, a red run… | decision | `AGENTS.md`:75; `docs/DECISIONS.md`:158 |
| 3 | How it was made | A blind reviewer read the risky steps' patches with no sight of the author's report; a checker read each sess… | decision | `docs/DECISIONS.md`:158; `docs/DECISIONS.md`:970; `docs/method/briefs/reserve-preflight.md`:5; `docs/method/skeptic/session-p10-checker.md`:1 |
| 4 | How it was made | the block `process` | block | [tests/test_p10_readme.py:430](../../../tests/test_p10_readme.py#L430); `docs/DECISIONS.md`:1093 |
| 5 | How it was made | the block `rounds` | block | [tests/test_p10_readme.py:451](../../../tests/test_p10_readme.py#L451); `docs/DECISIONS.md`:1093 |
| 6 | What the checks caught | Each with the test that proved its fix, red first: | record | [docs/method/P9/red.txt:617](../../../docs/method/P9/red.txt#L617); [docs/method/P9/red.txt:978](../../../docs/method/P9/red.txt#L978); [docs/method/P9/red.txt:1351](../../../docs/method/P9/red.txt#L1351); [docs/method/P9/notes-outputs.txt:4526](../../../docs/method/P9/notes-outputs.txt#L4526) |
| 7 | What the checks caught | **The independent pre-mortem, before the single run:** on a disk that ignores case or Unicode's normalization… | test | `docs/DECISIONS.md`:990; `docs/method/P9/report.md`:72; [docs/method/P9/notes-outputs.txt:2672](../../../docs/method/P9/notes-outputs.txt#L2672); [tests/test_p9_gitleaks.py:209](../../../tests/test_p9_gitleaks.py#L209) |
| 8 | What the checks caught | `tests/test_p9_gitleaks.py`, GS12 and GS13. | test | [tests/test_p9_gitleaks.py:204](../../../tests/test_p9_gitleaks.py#L204); [tests/test_p9_gitleaks.py:209](../../../tests/test_p9_gitleaks.py#L209) |
| 9 | What the checks caught | **The blind review of P9, each finding checked against its source:** a relative result folder that would have… | test | `docs/DECISIONS.md`:935; `docs/method/P9/report.md`:70 |
| 10 | What the checks caught | `tests/test_p9_launch.py`, LA5 and LA6; and one case's exception taking gitleaks' whole side down (decision 1… | test | [tests/test_p9_launch.py:128](../../../tests/test_p9_launch.py#L128); [tests/test_p9_launch.py:143](../../../tests/test_p9_launch.py#L143); `docs/method/P9/report.md`:70 |
| 11 | What the checks caught | `tests/test_p9_gitleaks.py`, GS9 and GS10. | test | [tests/test_p9_gitleaks.py:159](../../../tests/test_p9_gitleaks.py#L159); [tests/test_p9_gitleaks.py:165](../../../tests/test_p9_gitleaks.py#L165) |
| 12 | What the checks caught | **The CI on Linux:** GS12 and GS13 themselves supposed this Mac's disk, which merges what Linux's keeps apart… | record | `docs/method/P9/report.md`:74; `docs/DECISIONS.md`:776 |
| 13 | Mutants and tests | the block `mutants` | block | [tests/test_p10_readme.py:260](../../../tests/test_p10_readme.py#L260) |
| 14 | Mutants and tests | Each mutant switches off or swaps one rule and names the case that must kill it, at that case's own assertion… | record | `AGENTS.md`:85; [docs/method/P10b/notes-outputs.txt:413](../../../docs/method/P10b/notes-outputs.txt#L413) |
| 15 | Mutants and tests | Five defects are on the list twice, each time with another case, so its 1,025 pairs hold 1,020 distinct defec… | record | [docs/method/P10b/notes-outputs.txt:414](../../../docs/method/P10b/notes-outputs.txt#L414); [docs/method/P10b/notes-outputs.txt:413](../../../docs/method/P10b/notes-outputs.txt#L413) |
| 16 | Mutants and tests | From P7's acceptance on, every new or changed test with no failing run first has a mutant that dies at its ow… | decision | `docs/DECISIONS.md`:609; `docs/DECISIONS.md`:877 |
| 17 | Mutants and tests | The None-check rewrites every module-level function to return None and expects each test to fail; methods and… | decision | `docs/PLAN.md`:258; `docs/DECISIONS.md`:912 |
| 18 | Mutants and tests | the block `untested` | block | [tests/test_p10_readme.py:305](../../../tests/test_p10_readme.py#L305) |
| 19 | What else the records hold | An earlier attempt's reserve was archived unread: it never had a generator, so whoever wrote one now would de… | decision | `docs/DECISIONS.md`:146 |
| 20 | What else the records hold | the block `refusals` | block | [tests/test_p10_readme.py:289](../../../tests/test_p10_readme.py#L289) |
| 21 | What the AI wrote and what I … | Claude Code wrote the code, the tests, the tools and the records, the main session on Claude Opus 5.5 and its… | decision | `docs/DECISIONS.md`:158; `docs/method/P9/report.md`:59; `docs/method/P6/report.md`:104 |
| 22 | What the AI wrote and what I … | I set the method it follows, answered the plan's interview, made every decision of docs/DECISIONS.md but one,… | decision | `docs/DECISIONS.md`:19; `docs/DECISIONS.md`:208; `docs/method/plan-interview.md`:1 |
| 23 | What the AI wrote and what I … | What was measured and how is in docs/method/. | record | [docs/method/P10/notes-outputs.txt:1899](../../../docs/method/P10/notes-outputs.txt#L1899) |
| 24 | What the AI wrote and what I … | From v1.1's opening on, the main session and its checkers run on Claude Opus 5.6, and its skeptics and review… | decision | `docs/DECISIONS.md`:476 |
| 25 | The kit with agents | What runs: the commits an agent makes in a linked worktree go through the same hooks, which Git keeps in the … | test | [tests/test_install.py:558](../../../tests/test_install.py#L558); `docs/DECISIONS.md`:152; [tools/ci.sh:14](../../../tools/ci.sh#L14); [.github/workflows/ci.yml:22](../../../.github/workflows/ci.yml#L22) |
| 26 | The kit with agents | What is planned, for the portfolio's next project: a script of four steps, minimal access per agent, a read-o… | decision | `docs/DECISIONS.md`:152 |
| 27 | License and third parties | MIT. | record | [LICENSE:1](../../../LICENSE#L1); [pyproject.toml:10](../../../pyproject.toml#L10) |
| 28 | License and third parties | The alphanumeric CNPJ's letters and check digits, and a phone number's first digits by Anatel's Resolution 74… | record | `docs/method/facts-before-reserve.md`:8; `docs/method/facts-before-reserve.md`:30; `docs/PLAN.md`:65 |
| 29 | License and third parties | What the README says of gitleaks' release rests on decision 99; | decision | `docs/DECISIONS.md`:778 |
| 30 | License and third parties | Meta's and GitHub's pages are cited where they are used, each with the date it was read. | page | [docs/method/P10/readme-citations.json:12](../../../docs/method/P10/readme-citations.json#L12) |
| 31 | License and third parties | The README's order follows my reading of two sources, credited here with no quote and no claim made for them: | record | `docs/STATUS.md`:50; `docs/STATUS.md`:45 |
| 32 | License and third parties | Dex Horthy's talk on the AI Engineer channel and "No AI Slop: A Manifesto". | record | `docs/STATUS.md`:50; `docs/STATUS.md`:45; [docs/method/P10/notes-outputs.txt:7238](../../../docs/method/P10/notes-outputs.txt#L7238); [docs/method/P10/notes-outputs.txt:7241](../../../docs/method/P10/notes-outputs.txt#L7241); [docs/method/P10/notes-outputs.txt:7270](../../../docs/method/P10/notes-outputs.txt#L7270); [docs/method/P10/notes-outputs.txt:7271](../../../docs/method/P10/notes-outputs.txt#L7271) |

## `docs/ARCHITECTURE.md`

| # | Section | The sentence | Kind | Proof |
|---|---|---|---|---|
| 1 | Architecture: the choices | *The README shows the hooks and the pieces, drawn from the code. | block | [tests/test_p10b_architecture.py:50](../../../tests/test_p10b_architecture.py#L50) |
| 2 | Architecture: the choices | This page holds the choices behind them, each with what was discarded (decision 154). | decision | `docs/DECISIONS.md`:1178 |
| 3 | Architecture: the choices | The life of a commit and of a push, the failures, the trust and the use in a team wait for v1.1's next block … | decision | `docs/DECISIONS.md`:1178 |
| 4 | The choices, and what was dis… | Each decision is cited by its number; each lives in docs/DECISIONS.md, with its why and when it is closed. | record | `docs/DECISIONS.md`:1087; [docs/method/P10/notes-outputs.txt:1891](../../../docs/method/P10/notes-outputs.txt#L1891) |
| 5 | The choices, and what was dis… | **Three native Git hooks, at the commit and at the push** (decision 7): the pre-commit does not see the messa… | decision | `docs/DECISIONS.md`:43; `docs/DECISIONS.md`:44 |
| 6 | The choices, and what was dis… | Discarded: one pre-commit hook alone, and the pre-commit framework, one dependency more. | decision | `docs/DECISIONS.md`:45 |
| 7 | The choices, and what was dis… | **The standard library alone at run time** (decision 6): each dependency of a hook that runs on every commit … | decision | `docs/DECISIONS.md`:38; `docs/DECISIONS.md`:39 |
| 8 | The choices, and what was dis… | Discarded: mutmut and the pre-commit framework as dependencies. | decision | `docs/DECISIONS.md`:40 |
| 9 | The choices, and what was dis… | **Only what can be real** (decision 10): each rule blocks a valid check digit, a valid area code, a domain th… | decision | `docs/DECISIONS.md`:61; `docs/DECISIONS.md`:62 |
| 10 | The choices, and what was dis… | Discarded: a context word required from the start, which would miss a bare CPF in a CSV column; the ten bare … | decision | `docs/DECISIONS.md`:63 |
| 11 | The choices, and what was dis… | **The bare digits with no context word** (decisions 14 and 56): the public corpus's measure, its limit said b… | record | `docs/DECISIONS.md`:85; `docs/DECISIONS.md`:425; `docs/PLAN.md`:80; [docs/method/P10/notes-outputs.txt:524](../../../docs/method/P10/notes-outputs.txt#L524) |
| 12 | The choices, and what was dis… | **A blind reserve as the main measure** (decision 16): if the cases came from the code author's own generator… | decision | `docs/DECISIONS.md`:101; `docs/DECISIONS.md`:102 |
| 13 | The choices, and what was dis… | Discarded: the earlier attempt's reserve, archived unread, since it had no generator and measured a promise t… | decision | `docs/DECISIONS.md`:146 |
| 14 | The choices, and what was dis… | **gitleaks as the baseline** (decision 15): | decision | `docs/DECISIONS.md`:93 |
| 15 | The choices, and what was dis… | MIT, like the kit, its version pinned by its binary's checksums. | decision | `docs/DECISIONS.md`:94 |
| 16 | The choices, and what was dis… | Discarded: trufflehog, which verifies a secret with its vendor unless told not to, and so would send the plan… | decision | `docs/DECISIONS.md`:95; `docs/method/plan-interview.md`:77 |

## The two lists, whose items carry their own sources

| The list | Kind | Proof |
|---|---|---|
| `docs/not-caught.md`, each item with its source | record | `docs/DECISIONS.md`:152; `docs/DECISIONS.md`:1190; [tests/test_p10_readme.py:312](../../../tests/test_p10_readme.py#L312); [docs/method/P10b/notes-outputs.txt:232](../../../docs/method/P10b/notes-outputs.txt#L232); [docs/method/P10b/notes-outputs.txt:385](../../../docs/method/P10b/notes-outputs.txt#L385); [docs/method/P10b/notes-outputs.txt:416](../../../docs/method/P10b/notes-outputs.txt#L416); [docs/method/P10b/notes-outputs.txt:474](../../../docs/method/P10b/notes-outputs.txt#L474); [docs/method/P10b/notes-outputs.txt:322](../../../docs/method/P10b/notes-outputs.txt#L322) |
| `docs/false-alarms.md`, each item with its rate and its way out | record | `docs/DECISIONS.md`:641; `docs/DECISIONS.md`:1033; `docs/DECISIONS.md`:1190; [tests/test_p10_readme.py:319](../../../tests/test_p10_readme.py#L319); [tests/test_p10b_pages.py:176](../../../tests/test_p10b_pages.py#L176); [docs/method/P10b/notes-outputs.txt:322](../../../docs/method/P10b/notes-outputs.txt#L322); [docs/method/P10b/notes-outputs.txt:490](../../../docs/method/P10b/notes-outputs.txt#L490) |

## What GitHub and the package show beside it

| What | Kind | Proof |
|---|---|---|
| the About, `tools/readme.py --about` | test | [tests/test_p10_readme.py:392](../../../tests/test_p10_readme.py#L392); [tests/test_p10_readme.py:333](../../../tests/test_p10_readme.py#L333) |
| the `pyproject`'s description | test | [tests/test_p10_readme.py:402](../../../tests/test_p10_readme.py#L402) |
| `kit --help`: "Blocks secrets and personal data before they reach a repository." | v1.1 | `docs/DECISIONS.md`:1079; [src/privacy_kit/cli.py:204](../../../src/privacy_kit/cli.py#L204) |
| `src/privacy_kit/__init__.py`'s docstring | v1.1 | `docs/DECISIONS.md`:1079; [src/privacy_kit/__init__.py:1](../../../src/privacy_kit/__init__.py#L1) |
| the topics | at the publication | `docs/DECISIONS.md`:1146 |
| the release: its title `privacy-kit v1.0.0` and its one line `The README at this tag: https://github.com/<the account>/privacy-kit/blob/v1.0.0/README.md` | at the publication | `docs/DECISIONS.md`:1146; `docs/DECISIONS.md`:1150 |

## The items the README answers, in order

| Its item | The README's heading |
|---|---|
| the first two sentences: the problem and the metric | Privacy kit |
| a refused commit, before anything else | Privacy kit |
| the blind result beside the baseline, and what passes with no alarm | Privacy kit |
| how it runs | Try it |
| the architecture, drawn from the code, and at what size it slows down | Architecture |
| what it blocks | What it blocks |
| what it does not catch | What it does not catch |
| the known false alarms | Known false alarms |
| the main decisions and what was discarded | Why it is built this way |
| the baseline and the result, by type | How it was measured |
| what the AI wrote and what the owner decided; the failures caught, each with its fix's test | How it was made |
| the kit with agents | The kit with agents |
| the summary in Portuguese | Resumo em português |
