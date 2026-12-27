#!/bin/bash
# The CI's one script (PLAN.md, 2.10; decisions 73 and 79): the workflow's one command step runs it on each Python of its
# matrix, and the acceptance runs it before each push, in a throwaway clone of HEAD (tools/ci_steps.py); so no step of the CI
# is left out of the acceptance, nor run otherwise. It stops at its first failing command, a pipe's included, as Actions'
# own `bash -e` would. The tests run with plain assertions and short tracebacks, and no --showlocals, so that no planted
# value reaches the log; the whole-repository mode runs without the private terms, which the CI does not have.
set -euo pipefail
python -m pip install ".[dev]"
kit --version
# What fails in seconds comes before the suite (P11's F): the linter, the type checker, the times typed, the mutants' excerpts, the README's numbers
ruff check src tests tools evaluation
mypy src
python tools/clock_times.py
python tools/excerpts.py
python tools/readme.py
python -m pytest --assert=plain --tb=short
python tools/none_check.py
kit --no-private-terms repository
# The README's install, to the letter, from this checkout (P10's G)
python tools/clean_clone.py --from-checkout .
# And the command blocks of the pages that whoever adopts the kit follows, with the example of a CI on three clones (P14's D; decisions 173 and 176)
python tools/pages.py --from-checkout .
