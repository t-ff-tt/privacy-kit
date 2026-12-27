# Architecture: a commit, a push and a file, and the choices behind them

*The [README](../README.md#architecture) shows the hooks and the pieces, drawn from the code. This page follows a commit, a push and one file through them, as v1.1.0 does it; then what happens when something fails, what is kept apart from what, and the choices, each with what was discarded (decisions [154](DECISIONS.md#decision-154) and [177](DECISIONS.md#decision-177)). How a team would use it is not here, since nothing of that was built.*

## The life of a commit

```mermaid
sequenceDiagram
  actor W as A person or an agent
  participant G as Git
  participant K as The kit
  participant C as Its child process
  W->>G: git commit
  G->>K: pre-commit, which gets no message
  K->>G: what is staged, by its blobs' ids,<br/>the lists of .privacy-kit/ from the index,<br/>and who commits
  loop each staged file
    K->>C: its path, then its content
    C-->>K: the hits. Past 2 s, the child is killed,<br/>and the file goes to review
  end
  K-->>G: exit 0, or another
  G->>K: commit-msg, with the message's file
  K->>G: the message's trailers:<br/>who signs, who co-authors
  K->>C: the message, by the same rules
  C-->>K: the hits
  K-->>G: exit 0, or another
  Note over W,K: at either hook, any exit but 0: no commit,<br/>and each finding is printed
  G-->>W: the commit is in your clone
```

- **What is staged is judged, and not the file on the disk:** the paths and contents that the commit adds or changes.
- **Two hooks,** since the pre-commit does not see the message (decision [7](DECISIONS.md#decision-7)).
- **The lists come from the index too:** the commit that adds an identity or an exception already passes by it, and that change stands in its own diff.
- **A merge, a cherry-pick, a revert, a rebase and `git am`** run no pre-commit hook: for them, the pre-push is the last barrier (decision [69](DECISIONS.md#decision-69)).

## The life of a push

```mermaid
sequenceDiagram
  actor W as A person or an agent
  participant G as Git
  participant K as The kit
  participant C as Its child process
  participant R as The destination
  W->>G: git push
  G->>K: pre-push, with the destination,<br/>and a line for each ref:<br/>what it is here, and what it is there
  opt a ref that is new there, or that points there at what your clone lacks
    K->>R: git ls-remote: what do you have now?
    R-->>K: its refs, waited for up to 60 s
  end
  K->>G: the commits that leave: their files,<br/>messages, people, tags and names
  loop each path with its content, each message, each name
    K->>C: the text
    C-->>K: the hits
  end
  K-->>G: exit 0, or another
  alt exit 0
    G->>R: the push goes out
  else any other
    G-->>W: nothing is sent, and each finding is printed
  end
```

- **What the destination has** comes from the push's own lines and, for a new branch or tag, from the destination itself, asked at that moment; never from your clone's own copy of its branches, which may be old (decisions [76](DECISIONS.md#decision-76) and [169](DECISIONS.md#decision-169)). So a new branch reads only the commits that are not there yet.
- **A destination that fails or keeps quiet** leaves the whole history to be read again, up to 1,000 commits; past them, the push of a new ref stops, exit 4.
- **Each path with its content is searched once,** in the oldest commit that brought it. A file deleted later is read still, since it stays in the history.
- **A commit made with `--no-verify`** is read here.

`kit repository` is this same reading, over every branch and tag: by hand before you publish, with your private terms; or in a CI, without them. A shallow clone is refused by both, since its history is not all there.

## One file, from its bytes to a finding

```mermaid
---
config:
  flowchart:
    wrappingWidth: 340
---
flowchart TB
  path["Its path is searched first,<br/>as a text of its own"] --> size{{"Over 1 MiB, unreadable<br/>or binary?"}}
  size -->|"no"| text["Read as UTF-8,<br/>or else as Latin-1"]
  text --> search["Searched as it is written; and the lines with a written<br/>escape, as \n or %20, once more, the escape in blanks"]
  search --> late{{"Past 2 s,<br/>or did it fail?"}}
  late -->|"no"| lift["Each hit that an exception names is lifted,<br/>by its path, its type and its excerpt's sha256"]
  lift --> line["One finding a line, with its types:<br/>customers.csv:2: cpf, email"]
  late -->|"no, but it is a PDF or a<br/>Git LFS pointer, which holds<br/>more than the search saw"| whole{{"Does an exception name the<br/>whole file, by its sha256?"}}
  size -->|"yes"| whole
  late -->|"yes"| whole
  whole -->|"no, or it is unreadable"| review["Review: the reason,<br/>and the way out"]
  whole -->|"yes"| unread["It passes unread"]
```

- **The path is a place of its own:** what is found in it is printed as `[type]`, in its place. A path whose own search fails goes to review at once, and the way out is another name.
- **Binary** is a NUL in the first 8,000 bytes, which is Git's own rule; or, in a file that is not UTF-8, a NUL anywhere (decision [43](DECISIONS.md#decision-43)).
- **The second look at an escape** exists because a value right after a written `\n` has an `n` glued to it, which no rule lets by; what the first look found stays, by the same excerpt, so that an exception stays good (decisions [167](DECISIONS.md#decision-167) and [168](DECISIONS.md#decision-168)).
- **A finding wins over review:** both are printed, and the exit is 1.

A commit's message, a tag's and a ref's name go through the same search. No exception lifts anything there: the text is changed instead. Only an identity that is on the list passes, in its own trailer.

## When something fails

What the kit knows that it could not read never comes out as clean, and each hook stops on any exit but 0. [The exit codes](usage.md#the-exit-codes) have their list; this is how each one comes about:

| What fails | What happens |
|---|---|
| A search, by its time or by an error of its own | its child process is killed, that file goes to review, exit 3, and the next search starts another child |
| A file of `.privacy-kit/`, malformed or in conflict; or no identities list | the run ends there, exit 4, with that file named and, where there is one, its line |
| The private terms list, empty or unreadable | review, exit 3; with none, the run says `private terms: off` and goes on, unless the repository requires one |
| Git, or one of its commands | exit 4, with the command's name and nothing of what it printed |
| Anything that nobody foresaw | one handler, at the root, prints the mode and the error's type, never its message, which may hold a value: exit 4 (decision [69](DECISIONS.md#decision-69)) |

**Three things let a text by unread.** `--no-verify`: at the commit alone, the push still reads it; at both, only a CI that runs the kit does, after it left. An exception for a whole file, which `kit repository` prints with its reason. And no private terms list, which each run says. What the kit does not look at is in [not-caught.md](not-caught.md).

## The trust boundaries

| What is kept apart | From what | How |
|---|---|---|
| Your private terms | the repository, the CI and the screen | the list lives in your home folder; a finding says `private_term` and no more; and no exception names a term, since a short word is found from its sha256 by trying a dictionary (decision [11](DECISIONS.md#decision-11)) |
| A value | the screen, an agent's context and a CI's log | a line holds a path, a number and types; what the child process writes goes nowhere (decision [9](DECISIONS.md#decision-9)) |
| The code that judges | the code that is being committed | the hooks run a kit installed outside the repository, by Python's isolated mode (decision [7](DECISIONS.md#decision-7)) |
| Your Git settings | what the kit reads | its Git commands run with a short list of variables; those that ask who commits, or that reach the network, keep yours (decision [79](DECISIONS.md#decision-79)) |
| The network | everything else | two uses: `git ls-remote`, to the push's own destination; and, in a partial clone, Git's own fetch of what the clone left there |

**Whoever can commit stands inside.** They can add an identity or an exception, and the kit does not stop them: the change stands in the diff, and approving that diff is a person's part.

## The choices, and what was discarded

Each decision is cited by its number; each lives in [docs/DECISIONS.md](DECISIONS.md), with its why and when it is closed.

- **Three native Git hooks, at the commit and at the push** (decision [7](DECISIONS.md#decision-7)): the pre-commit does not see the message, which only the commit-msg sees, and only the pre-push sees everything that leaves the machine. Discarded: one pre-commit hook alone, and the pre-commit framework, one dependency more.
- **The standard library alone at run time** (decision [6](DECISIONS.md#decision-6)): each dependency of a hook that runs on every commit is one more thing to check and to explain. Discarded: mutmut and the pre-commit framework as dependencies.
- **Only what can be real** (decision [10](DECISIONS.md#decision-10)): each rule blocks a valid check digit, a valid area code, a domain that is not reserved, so that invented data, invalid by construction, needs no exception. Discarded: a context word required from the start, which would miss a bare CPF in a CSV column; the ten bare digits of a landline, too close to ids and to dates in seconds.
- **The bare digits with no context word** (decisions [14](DECISIONS.md#decision-14) and [56](DECISIONS.md#decision-56)): the public corpus's measure, its limit said before it ran, was to pick the branch that asks for a context word past 1 alarm per 1,000 files; it stayed under that limit ([the corpus](how-it-was-measured.md#a-public-corpus)), so that branch is not the one shipped.
- **A blind reserve as the main measure** (decision [16](DECISIONS.md#decision-16)): if the cases came from the code author's own generator, their shape would come from the same head as the detector. Discarded: the earlier attempt's reserve, archived unread, since it had no generator and measured a promise that has changed (decision [17](DECISIONS.md#decision-17)).
- **gitleaks as the baseline** (decision [15](DECISIONS.md#decision-15)): MIT, like the kit, its version pinned by its binary's checksums. Discarded: trufflehog, which verifies a secret with its vendor unless told not to, and so would send the planted values out (the plan's check of 2026-11-21: [the plan's interview](method/plan-interview.md), Q18).
