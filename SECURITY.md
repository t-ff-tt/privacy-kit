# Security

This kit is a gate against carelessness, not against someone who means to leak. A flaw is anything that makes it promise more than it does:

- a shape that [the page of what it blocks](docs/usage.md#what-it-blocks) promises, and that passes;
- a "clean" said of something that it did not read, and that [the public list](docs/not-caught.md) does not name;
- a value printed, whole or in part, where only its place and its type should be;
- a hook that runs code from the repository that it checks.

**To report one,** use "Report a vulnerability", in this repository's Security tab: it stays private. Say the version (`kit --version`), the command, and an invented value of the same shape. Never send a real secret: if one has leaked, revoke it at its vendor first.

**What comes next:** an answer within 7 days; the fix, with a test that fails without it; and, until its release, a line in the public list. The latest version alone gets fixes.

**What is no flaw:** `--no-verify`, and what the public list already says. An idea about either is welcome as an ordinary issue.
