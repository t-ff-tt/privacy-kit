"""The one reader of the kit's own text files (decision 69; P6's blind reviewer, R-06): the terms list, the identities list,
the configuration and the exceptions list.

A leading byte order mark is dropped and each CRLF becomes a line feed, so that the way an editor saves one of them never turns
a check off in silence; bytes that are not UTF-8 raise UnicodeDecodeError, which each caller takes as unreadable. No other place
of the kit decodes a file's bytes (tests/test_lists.py, RD3): a content and the commit message are read as contents are, by
`engine.decode`.
"""


def text(data):
    """The file's text from its bytes."""
    return data.decode("utf-8-sig").replace("\r\n", "\n")
