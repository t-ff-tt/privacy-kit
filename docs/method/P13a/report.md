# P13a's report: the push and the clone

*Written as the step goes, and closed at its end, against [its expectation](../expectations/P13a.md), number by number. No time typed (decision 110).*

## The mutants, commit by commit

*Each new one by its name in `tools/mutants.json`.*

- **the push's time:** 5 new: `timing-push-limits-off`, `timing-push-refused-passes`, `timing-push-no-kit-passes`, `timing-push-fewer-commits`, `readme-push-of-any-reading`.
- **the remote asked, a partial clone and `git fetch` said:** 32 new: `ask-past-1000-alone`, `ask-new-refs-alone`, `ask-origin-always`, `ask-twice`, `ask-old-refs-trusted`, `ask-moved-refs-trusted`, `ask-moved-refs-trusted-below-1000`, `ask-failure-stops`, `ask-forced-stops`, `ask-rewritten-escapes`, `ask-other-failure-stops`, `ask-unanswered-unsaid`, `ask-waiting-unsaid`, `ask-waiting-said-at-once`, `ask-waits-for-ever`, `ask-ssh-left-alive`, `ask-killed-with-no-word`, `ask-only-told-to-end`, `fetch-said-of-any-ref`, `fetch-said-by-another-remote-s-refs`, `fetch-refuses`, `fetch-said-before-the-rest`, `partial-moved-branch-not-fetched`, `partial-past-1000-not-asked-again`, `fetch-unsaid`, `fetch-said-at-the-end-alone`, `reading-opens-a-connection`, `partial-reading-not-made-again`, `partial-brought-one-by-one`, `partial-brought-in-the-clean-environment`, `partial-not-given-is-unreadable`, `partial-older-git-each-ref-fetched`; 10 of before whose line moved, each the same change on today's code: `push-tracking-excluded`, `push-remote-object-kept`, `push-missing-remote-object`, `push-location-printed`, `ls-remote-off`, `ls-remote-missing-error`, `ls-remote-failure-passes`, `view-replace-inherited`, `ls-remote-by-name`, `exceptions-list-from-head`; 1 out, since what it planted is now the rule: `ls-remote-always`.
