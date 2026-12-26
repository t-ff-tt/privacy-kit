"""`python -m privacy_kit`, the same as the `kit` command."""
import sys

from privacy_kit import interrupted

sys.excepthook = interrupted  # before the kit loads, so that a Ctrl-C shows no traceback then either

from privacy_kit.cli import main  # noqa: E402

if __name__ == "__main__":  # the engine's child, started by spawn, imports this module again
    sys.exit(main())
