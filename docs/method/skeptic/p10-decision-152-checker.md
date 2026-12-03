# Decision 152's checker, before it held (P10's fourth session)

*One read-only agent, Claude Opus 5.5 at high, on [its brief](../briefs/p10-decision-152-checker.md), one pass, its ceiling 20 minutes: no compaction, 1.10 dollars weighted against its estimate of about 1 ([P10's outputs](../P10/notes-outputs.txt), 176). Its return follows whole, but for one phrase of its eighth precision replaced by the precedent's words ("anything about the owner's career"; rule 4 in the records). Each of its eleven excerpts was found, letter by letter, at its cited file and line, by a script of the session notes, before any was used ([AGENTS.md](../../../AGENTS.md), 4.4).*

*What was done with it: C-01 to C-03, which block, and C-04 and C-05, to the list, applied to decision 152 by a script of the session notes, each excerpt once against the starting text's sha256, the version before kept in the notes; C-02's new text narrowed to the procedure (the owner counts the alerts, never the session's token), with no claim of the token's reach; the second doubt answered by a sentence of decision 152 (the scan's result stays in the session notes until the next push, which carries it); the first doubt left to the pre-commit hook, which reads the owner's terms; the third and the fourth, read and kept as written, the script's form and decision 26's scope.*

```json
{
  "findings": [
    {"id": "C-01", "severity": "medium", "blocks": true,
     "text_excerpt": "a tag pushed by the session notes' piece for the tag, rehearsed against a fake `git` (decision 97, (2))",
     "source": "~/portfolio-notes/privacy-kit/p10-scripts/push_tag_p10.py, lines 1-2 and 15; docs/DECISIONS.md, line 1075 (decision 146's note); docs/DECISIONS.md, line 746 (decision 97, (2))",
     "source_excerpt": "\"P10's tag push (decisions 97, (2) and (3), and 146): a new piece, not push_close.sh, which pushes main alone. The dry run and\" / \"the push of the one tag TAG to origin\" / line 15: TAG = \"v1.0.0\"; decision 146's note: \"After the opening, never: an error is a v1.0.1.\"; decision 97: \"(2) A different sha256 is a new piece: before its first real push, its push mode runs once against a fake `git` first on the `PATH`\"",
     "problem": "Decision 152 holds only after the opening, and v1.0.0 is pushed before it (decision 146). The rehearsed piece pushes the constant tag v1.0.0 alone, so any tag pushed after the opening, a v1.0.1 by decision 146's note, needs a piece with another sha256 and its own fake-git rehearsal. 'The session notes' piece for the tag, rehearsed' promises more than that tool does, which is precision 6's rule.",
     "new_text": "a tag pushed by a piece of the session notes for that tag, rehearsed against a fake `git` before its first real push (decision 97, (2)): `push_tag_p10.py` pushes v1.0.0 alone, before the opening (decision 146), so a later tag's push is a new piece"},
    {"id": "C-02", "severity": "medium", "blocks": true,
     "text_excerpt": "since the session's token does not reach them (decision 147)",
     "source": "docs/DECISIONS.md, lines 1077-1078 (decision 147); ~/portfolio-notes/privacy-kit/p10-publication-premortem.md, line 74",
     "source_excerpt": "decision 147: \"the token keeps its reach.\" and \"the session's token reaches the selected repositories alone, the earlier one out of it on purpose\"; pre-mortem line 74: \"opening, by the owner in the Security tab (the token has no reach there, by design); one alert comes to the owner.\"",
     "problem": "Decision 147 does not say that the token cannot reach secret scanning's alerts. It says only that the token keeps its reach, and that reach is the selected repositories, this one included. The claim does appear, but its source is the publication's pre-mortem, not decision 147.",
     "new_text": "since the session's token, which keeps its reach (decision 147), has no reach to them, by design (the publication's pre-mortem)"},
    {"id": "C-03", "severity": "medium", "blocks": true,
     "text_excerpt": "after P10's close, the owner counts them in the Security tab before each push",
     "source": "docs/DECISIONS.md, line 1112 (decision 152's own header); docs/DECISIONS.md, line 1082 (decision 148)",
     "source_excerpt": "header: \"secret scanning's alerts are counted by the owner before each push and at each session's opening.\"; decision 148: \"the scan's result goes in the first push after the opening.\"",
     "problem": "The header says the alerts are counted before each push after the opening, with no exception. The body starts the count only after P10's close. Pushes do happen between the opening and P10's close (decision 148's first push after the opening, and P10's close), and for those the body records no count; the 'right after the opening' count lives only in the session notes' pre-mortem (line 51). The header is false against the body.",
     "new_text": "from the opening, the owner counts them in the Security tab right after it, then before each push"},
    {"id": "C-04", "severity": "low", "blocks": false,
     "text_excerpt": "and a run in progress shows on its page to any account logged in (GitHub's page on workflow run logs, read on 2026-12-03), so a run's log is public as it is written",
     "source": "~/portfolio-notes/privacy-kit/p10-scripts/github-logs-page-p10-s4.txt, line 5",
     "source_excerpt": "You can see whether a workflow run is in progress or complete from the workflow run page. You must be logged in to a GitHub account to view workflow run information, including for public repositories.",
     "problem": "The page says that the run page shows whether a run is in progress, and that viewing requires a login. It does not say that a log is visible while it is being written, nor 'to any account'. 'Public as it is written' is an inference. The conclusion still holds without it, because a finished run's log is public either way (decision 148), so this goes to the list.",
     "new_text": "and a run's page, in progress or complete, shows to an account logged in (GitHub's page on workflow run logs, read on 2026-12-03), so a run's log is public from its run"},
    {"id": "C-05", "severity": "low", "blocks": false,
     "text_excerpt": "the runs' logs, public as they are born,",
     "source": "~/portfolio-notes/privacy-kit/p10-scripts/github-logs-page-p10-s4.txt, line 5",
     "source_excerpt": "You can see whether a workflow run is in progress or complete from the workflow run page.",
     "problem": "The header makes the same inference as C-04 (logs visible while being written), and the page does not state it.",
     "new_text": "the runs' logs, public from their run,"}
  ],
  "precisions": [
    {"n": 1, "answered": true, "where": "docs/DECISIONS.md, line 1113", "excerpt": "Decision 20 already holds the owner's ok for each push (\"Creating a repository on GitHub, or pushing, happens only with the owner's ok\"); what this decision adds, after the opening, is the two checks before it."},
    {"n": 2, "answered": true, "where": "docs/DECISIONS.md, line 1114", "excerpt": "the two checks run over the whole history, every branch and every tag, decision 20's scope, which holds what the push sends; the kit's pre-push, which reads the commits the push sends with their messages and identities, decision 26's scope, stays as it is."},
    {"n": 3, "answered": true, "where": "docs/DECISIONS.md, line 1116", "excerpt": "the bundle of every ref in the kit's iCloud folder, by the session notes' bundle script, verified, its sha256 and its upload state recorded, as at P10's third session; decision 26's why still holds, this machine having no Time Machine disk."},
    {"n": 4, "answered": true, "where": "docs/DECISIONS.md, line 1117", "excerpt": "Decision 148's scan still runs after each run, by its script and its class, over every run then: it detects and does not prevent; it is the one reading of what the runner itself prints"},
    {"n": 5, "answered": true, "where": "docs/DECISIONS.md, line 1118", "excerpt": "after P10's close, the owner counts them in the Security tab before each push, in that push's question, and at each session's opening while the repository is public (it disagrees with the header: C-03)"},
    {"n": 6, "answered": true, "where": "docs/DECISIONS.md, line 1115", "excerpt": "`main` pushed by `push_close.sh` of decision 97's sha256, which pushes `main` alone; ... the two checks by the session notes' script (the tag clause promises more than the tool: C-01)"},
    {"n": 7, "answered": true, "where": "docs/method/expectations/P10.md, lines 390-391", "excerpt": "The README's sentence of the owner's ok (\"let no push go without my ok (decision 26)\") stays as it is / The size, restated before the README changes: 2 lines added outside `docs/`, both of the README, the CI sentence and the line of the decisions' count, 151 to 152"},
    {"n": 8, "answered": true, "where": "docs/DECISIONS.md, lines 1112-1120 and 206", "excerpt": "Content constraint, checked by reading: no document of the owner's planning folder is named (only 'the session's prompt', 'the session notes' and GitHub's public page); not anything about the owner's career; no personal datum beyond what earlier decisions already publish (iCloud at line 102, no Time Machine disk at line 202). Private terms were not checked: see doubts."}
  ],
  "doubts": [
    "Private terms: I did not run the kit or read the terms list (the brief allows sed, grep and git only), so docs/DECISIONS.md lines 206 and 1112-1120 and docs/method/expectations/P10.md lines 384-392 were not checked against the owner's terms. The pre-commit hook will check them.",
    "docs/DECISIONS.md, line 1117 against line 1082: decision 148 kept the scan's result out of every push before the opening because 'a push before would make a new run and the redo rule would never close'. Decision 152 does not say where the result of the scan after a session's last push goes (into the session notes until the next push?), so the same loop is left implicit.",
    "docs/DECISIONS.md, line 1117: logs_scan_p10.py's docstring (line 1) frames the script as 'scanned before the opening'. Its class, a private term on a line holding the login being the repository's address, still fits after the opening, but the script will need a new output folder for each run; decision 152 says 'by its script and its class', which matches.",
    "docs/DECISIONS.md, line 1114: I checked that the kit's pre-push reads messages and identities only through decision 26's text (line 203) and PLAN.md 2.8 as AGENTS.md cites it, not in the code."
  ],
  "read": [
    "docs/DECISIONS.md, lines 152-156, 169-175, 201-210, 744-749, 1069-1120 (the end)",
    "docs/STATUS.md, lines 14 and 44-46",
    "docs/method/expectations/P10.md, lines 384-392 (the end)",
    "README.md, lines 343-347",
    "docs/method/P10/notes-outputs.txt, lines 2738-2791 (sections 112-114)",
    "~/portfolio-notes/privacy-kit/p10-scripts/push_close.sh, lines 1-27 (the end); sha256 5d432a9f...fabeab944, matching decision 97",
    "~/portfolio-notes/privacy-kit/p10-scripts/publication_checks_p10.py, lines 1-40",
    "~/portfolio-notes/privacy-kit/p10-scripts/logs_scan_p10.py, lines 1-25",
    "~/portfolio-notes/privacy-kit/p10-scripts/bundle_p10.py, lines 1-12",
    "~/portfolio-notes/privacy-kit/p10-scripts/push_tag_p10.py, lines 1-20",
    "~/portfolio-notes/privacy-kit/p10-scripts/rehearse_push_tag_p10.py, lines 1-15",
    "~/portfolio-notes/privacy-kit/p10-scripts/rehearsal-push-tag-p10.out, the whole file",
    "~/portfolio-notes/privacy-kit/p10-scripts/github-logs-page-p10-s4.txt, lines 1-191 (the end)",
    "~/portfolio-notes/privacy-kit/p10-scripts/size-forecast-p10-s4.out, its last 10 lines; size-p10-s4-mc1.out, line 2",
    "~/portfolio-notes/privacy-kit/p10-publication-premortem.md, lines 15-20, 48-53, 70-76"
  ]
}
```
