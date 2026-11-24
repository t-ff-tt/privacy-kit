"""`python -m privacy_kit`, the same as the `kit` command."""
import sys

from privacy_kit.cli import main

if __name__ == "__main__":  # the engine's child, started by spawn, imports this module again
    sys.exit(main())
