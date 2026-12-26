"""A pre-commit gate that stops a commit or a push holding a shape it knows: private keys, tokens of six vendors, password assignments, URLs with credentials, .env files,
CPF and CNPJ (Brazil's tax numbers), Brazilian phone numbers, e-mail addresses, home-folder paths, and the terms of your private list."""
import sys

__version__ = "1.1.0.dev0"


def interrupted(kind, error, trace):
    """What Python calls for an error that nothing took: a Ctrl-C ends the kit with one line and no traceback, and by the signal itself, since
    Python goes on ending so (decision 174); any other is Python's own."""
    if issubclass(kind, KeyboardInterrupt):
        print("kit: interrupted; nothing passed", file=sys.stderr)
    else:
        sys.__excepthook__(kind, error, trace)
