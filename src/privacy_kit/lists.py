"""The one reader of the kit's own text files (decision 69; P6's blind reviewer, R-06): the terms list, the identities list,
the configuration and the exceptions list.

A leading byte order mark is dropped and each CRLF becomes a line feed, so that the way an editor saves one of them never turns
a check off in silence; bytes that are not UTF-8 raise UnicodeDecodeError, which each caller takes as unreadable. No other place
of the kit decodes a file's bytes (tests/test_lists.py, RD3): a content and the commit message are read as contents are, by
`engine.decode`.

And the one place that says whether a file the kit looks for is there (`found`): what could not be read is never taken for what is
not there (decision 174).
"""
import os
from pathlib import Path


class Unreadable(Exception):
    """A file that the kit looks for and could not read, whatever the reason but one: that it is not there."""


def absent(path, error):
    """Whether this refusal says that the file is not there: the system says it of the file, or of a folder above it, and no link on the way leads
    nowhere, as an unmounted disk's (decision 174). A file where a folder should stand is no such answer: Git writes one for a link, with
    `core.symlinks` off."""
    return isinstance(error, FileNotFoundError) and not any(
        os.path.islink(step) and not os.path.exists(step) for step in (path, *Path(path).parents))


def found(path):
    """The bytes of a file on disk, or None when it is not there; for any other refusal, Unreadable."""
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as error:
        if absent(path, error):
            return None
        raise Unreadable from None


def text(data):
    """The file's text from its bytes."""
    return data.decode("utf-8-sig").replace("\r\n", "\n")
