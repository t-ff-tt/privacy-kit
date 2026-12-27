"""The Git that runs the tests, and the one that a test asks for (decision 184; the expectation of P14, B). The kit accepts 2.36, the oldest whose `git worktree list` has the `-z` that `kit install` asks for; what some tests ask of
Git came later, by its own release notes and history: a hook's output while the hook runs, 2.37; `safe.directory` read from the environment, 2.38; a name's last period recorded, 2.42; `core.commentString`, 2.45."""
import re
import subprocess

import pytest

VERSION = tuple(int(n) for n in re.search(r"(\d+)\.(\d+)", subprocess.run(["git", "--version"], capture_output=True, text=True).stdout).groups())
SINCE_2_45 = pytest.mark.skipif(VERSION < (2, 45), reason="it asks for Git 2.45 or newer")  # the mark of a case that an older Git cannot be asked
