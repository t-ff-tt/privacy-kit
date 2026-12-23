# The small push's checker

*Written by the orchestrator, no time typed (decision 110). The brief is [briefs/p10b-small-push-checker.md](../briefs/p10b-small-push-checker.md), with the owner's addition, to follow each text as someone who has never seen the kit, on macOS and on Linux; its launch, its cost and its stop, [P10b/checker-launch.txt](../P10b/checker-launch.txt); its return, word for word, [p10b-small-push-checker.json](p10b-small-push-checker.json). It read the four texts and the credit line on `3e204b6`. Each excerpt was found once in its file, and each source's on its line, by a script ([P10b's outputs](../P10b/notes-outputs.txt), 78).*

**18 findings: 1 high, 12 medium, 5 low; 12 it marks as blocking.** Each was proved again by running it, on v1.0.0 ([P10b's outputs](../P10b/notes-outputs.txt), 80). Most had one root: a line added to a hook that the reader wrote has to know that hook's exit, its language and its input, and each condition was one sentence more. So the page gives one block in its place, and the conditions left.

| # | Severity | What it found | Done |
|---|---|---|---|
| S-01 | high | with the kit's line last, a check of the reader's own that fails no longer stops the commit | the block runs the reader's hook whole, in a process of its own, and its failure stops |
| S-02 | medium | a loop that reads the list behind a pipe ends the loop and not the hook | the same; husky's file, run by `sh -e`, is handed the list for both |
| S-03 | medium | the page's way out left two of the kit's hooks behind, or deleted the reader's own | a block that deletes only the kit's, known by their second line, and puts back the others |
| S-04 | medium | the command deletes a folder where the sentence speaks of a list | the list by its name, apart, and `rmdir`, which refuses a folder that holds anything else |
| S-05 | medium | `shasum` is not on every Linux | `sha256sum` named, with the same digits |
| S-06 | medium | unsetting `core.hooksPath` does nothing when it is set for the machine | the command is gone: the block works under a `core.hooksPath` |
| S-07 | medium | in a linked worktree `.git` is a file | both blocks ask Git for the folder |
| S-08 | low | on a new branch the kit counts the whole history | the trial sends to a new name, and looks for `0 names` |
| S-09 | medium | an ignored `.env` stops with or without the kit | the trial takes an identity off the list, and touches no file |
| S-10 | medium | two trials for three hooks | three |
| S-11 | medium | the line is a shell's, and the hook may not be | the block runs a hook in any language |
| S-12 | low | nothing makes the list's folder | the command that does |
| S-13 | low | a file let through whole passes with a term in it, and a reason is printed | the first is said; the second is not: a term in a reason is stopped at the commit, as any other |
| S-14 | medium | `Blue Heron` does not find `blue-heron` | said there, and one item more in [not-caught.md](../../not-caught.md) |
| S-15 | medium | a folder for the whole machine, or one the repository holds, reaches further than the text says | both said |
| S-16 | medium | the framework may have written more than one hook | the block keeps each of them |
| S-17 | low | the last commit takes whatever else is staged | it names its path |
| S-18 | low | a path with a space gives the digits of nothing | quotes in the command, and what an error means |

**Its doubts:** what rests on a shell was run, and so were a pre-push whose child reads the list, as Git LFS's does, and what a reason prints; what rested on the framework's kept hook, on the `.env` and on unsetting left with those steps. **No run on Linux:** there is none on this machine, so what was run is macOS's, and Linux was followed by reading. The wrong file's sum, for a version that only the history holds, waits for v1.1's block, with how to enter a repository that has a history.

**What no one read again:** the sections as they are now. The script ran every step of theirs; no agent read them after this one.
