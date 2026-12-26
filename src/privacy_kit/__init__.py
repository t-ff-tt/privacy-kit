"""The privacy kit: a pre-commit gate that blocks secrets and personal data (PLAN.md, 1)."""
import sys

__version__ = "1.1.0.dev0"


def interrupted(kind, error, trace):
    """What Python calls for an error that nothing took: a Ctrl-C ends the kit with one line and no traceback, and by the signal itself, since
    Python goes on ending so (decision 174); any other is Python's own."""
    if issubclass(kind, KeyboardInterrupt):
        print("kit: interrupted; nothing passed", file=sys.stderr)
    else:
        sys.__excepthook__(kind, error, trace)
