# P3: the pre-mortem of the pin and the swap

*Written on 2026-11-24, at 20:55, by `date`, by the orchestrator, before the step's commit ([AGENTS.md](../../../AGENTS.md), 4.5 and 11.2): the pin and the swap join the pinned installation, the provisional hook, Git's configured hooks and the kit's three hooks, and they change how every later commit of this repository is checked. The scripts live in the session notes, since they name the owner's paths; their outputs go in [pin.txt](pin.txt), [swap-proof.txt](swap-proof.txt) and [swap.txt](swap.txt), with the paths not shown.*

## The order

1. The step's commit, with the provisional hook still in `.git/hooks/`.
2. The pin: the notes' pin script installs that commit into the tools folder's venv (decision 48), its guard shown once on a copy that names a folder inside the machine folder, and `tools/timing.py --python` times the pinned Python's hook.
3. The swap's proof, in a throwaway clone, before the real swap: the provisional hook's script, the same file and sha256, copied into the clone's own `.git/provisional-hook/` and declared there; the pinned installation's `kit install`; a fake home folder with a fake terms list. A clean commit passes; a fake term staged is refused, by the provisional hook's line; with the declaration removed, the same commit passes.
4. **The owner's ok for the swap.**
5. The swap: the script moves the provisional hook to `.git/provisional-hook/`, checking its sha256 before and after, declares it, runs the pinned `kit install`, then the session checks (decisions 48 and 49).
6. The close's commits, through the four hooks.

## It went wrong: why, from the most likely to the least, and the answer ready

| Why | What shows it | The answer, and who decides |
|---|---|---|
| the pin's build cannot fetch setuptools from PyPI (no network, PyPI down) | the pin script's `pip exited` line, exit 4 | nothing was swapped: the provisional hook stays and every commit is still checked; the step's commit stands; the pin and the swap wait for the next session (the orchestrator) |
| the pinned kit's `kit install` refuses in the clone or in the repository | its own line, exit 4 | read the line: a hook that exists, a `core.hooksPath`, a Python that does not import the kit; in the repository, the declaration made before it keeps every commit checked; fix the cause, never by `--no-verify` (the orchestrator; the owner if the cause is a setting of the owner's) |
| the swap's proof fails in the clone | its exit codes and lines | the real swap does not run; the question goes to the owner with what failed (the owner) |
| a commit made between the move and the declaration | none would show it | the script moves and declares in one run, and no commit runs until the session checks pass |
| the declaration's path is wrong, so the manual check stops in silence | the session checks' declaration line | the session checks run right after the swap and at each start and close (decision 49, the owner's precision) |
| the kit's hooks block the close's commits | the commit's output | `kit status` and the proof come first; if a hook blocks, its line says why; the hooks are moved away into the session notes, never deleted, and the question goes to the owner (the owner) |
| the pinned installation falls behind the code | the session checks' pinned-commit line | each close pins and records the commit it pinned (decision 48, the owner's precision) |

## What is known already

- What goes in: the step's commit, pinned; the provisional hook's script, sha256 `6e372f77…`, which pins the manual leak check `94171a53…`; Git 2.54's configured hooks, probed at the step's start (decision 49); the kit's hooks, which pass with a "not yet" line until their modes come (decision 50).
- What changes: `.git/hooks/commit-msg` becomes the kit's; the provisional hook runs from `.git/provisional-hook/`, declared in `.git/config`; nothing in the machine folder is written, listed or deleted.
- What failed before in similar steps: a check piped into another command let a commit through by the other command's exit code (decision 29); the provisional hook refused commits on its own term list (P2) and on digits inside hashes (decision 41).

## The questions to the owner

One, asked when the step reaches it: the ok for the swap (step 4), as the owner asked before the session.

## What can stop the step midway

The 5-hour window (it resets at 00:20, by the owner's `/usage`): the pin and the swap are short, and each stops at a closed point, with the provisional hook guarding every commit until the declaration is made. Another session on this machine: none is running.
