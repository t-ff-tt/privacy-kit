# Start here

**Privacy kit:** a pre-commit gate that blocks secrets and personal data, Brazilian documents included.

- **What is ready:** the plan, approved ([PLAN.md](PLAN.md)); the blind reserve, frozen outside the repository, read once, by P9's single run ([method/R/report.md](method/R/report.md)); and the steps P0 to P8, each with its report in `method/<step>/report.md`: the skeleton (P0), the check digits and the two generators (P1), the check of citations (P1c), the reserve's reader and the corpus (P1b), the engine and the commit mode (P2), the installer and the hooks (P3), the secrets' rules and the runner (P4), the personal data's rules and the corpus measure (P5), the identity check, the private terms and the message mode (P6), and the whole-repository mode and the push mode (P7), each with its blind reviewer and its fixes: this repository's commits and pushes go through the kit's hooks alone; AF and AF2, the audit's fixes before P8, decisions 82 to 96 ([method/AF/report.md](method/AF/report.md); [method/AF2/report.md](method/AF2/report.md)); and P8, the baseline: gitleaks v8.30.1 beside the kit on the planted and the clean sets, the runner's placement and P5's R-06 first, and the corpus measure's second run, decisions 97 to 109 ([method/P8/report.md](method/P8/report.md)); and P9, the freeze and the single run: the blind reserve's 372 cases measured once, at `40cbbfb`, 372 as expected, gitleaks beside the kit on its secrets, decisions 113 to 130 ([method/P9/report.md](method/P9/report.md)).
- **What comes next:** P10's rest, by 2026-12-05 (decisions 71 and 111): the candidate README is read from outside and applied (`c42deaa`); its second round, the checks before publishing, the leak skeptic, the macOS job, the tag, the opening and v1.0 follow ([STATUS.md](STATUS.md); [method/expectations/P10.md](method/expectations/P10.md)).
- **Where the rest is:**
  - the plan: [PLAN.md](PLAN.md), with the record of its interview: [method/plan-interview.md](method/plan-interview.md);
  - the decisions, with the why: [DECISIONS.md](DECISIONS.md);
  - the terms: [GLOSSARY.md](GLOSSARY.md);
  - where we are, the open items and what is waiting for the owner: [STATUS.md](STATUS.md);
  - the expectations, the briefs, the skeptic's findings, each step's outputs, the facts checked and the kit's own refusals of the owner's data: [method/](method/).
