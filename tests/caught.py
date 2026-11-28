"""The one helper that turns an exception into a value (decision 88): only the types a test names, and any other rises, so
that an unexpected fall reaches the mutants' instrument as a failure line, never hidden at the test's assertion."""


def caught(types, call):
    """What a call returns, or, for an exception of the named types alone, its class's name and its message as one string.
    The types are a tuple, or a function that gives one, read only when an exception comes, so that a name the code lacks
    fails at that moment and never at the test's import."""
    try:
        return call()
    except (types() if callable(types) else types) as error:
        return f"{type(error).__name__}: {error}"
