"""The identity check (PLAN.md, 2.8; decisions 12, 66 and 67).

`.privacy-kit/identities` holds one identity a line, `Name <e-mail>`, as Git records it; `#` comment lines and blank lines
are skipped, and any other line is a configuration error. The commit mode compares the author and the committer, as `git var`
gives them, with the list; the message mode, each identity trailer, as `git interpret-trailers --parse` reads the trailers.
The comparison is exact, case included. The list's exact strings pass the e-mail rule and the private terms only inside the
list's own lines and inside a listed trailer's value (`excepted`). Nothing here prints a name or an e-mail.
"""
import re

FILE = ".privacy-kit/identities"
LINE = re.compile(r"\S(?:[^<>\n]*\S)? +<[^<>\s]+>")
TRAILER = re.compile(r"([A-Za-z0-9-]+)[ \t]*:[ \t]*(.*)")
KEYS = {"signed-off-by", "co-authored-by"}
DATED = re.compile(r"(.*) [0-9]+ [+-][0-9]{4}")
EXCEPTED = {"email", "private_term"}
MISSING = ("kit: .privacy-kit/identities: missing: write one identity a line, Name <e-mail>, as Git records it; "
           "git var GIT_AUTHOR_IDENT shows yours")


class Malformed(Exception):
    """A line of the list that is not an identity: its number, never its text."""


def parse(data):
    """The list's identities, as written, from its bytes."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise Malformed("is not UTF-8") from None
    found = set()
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.strip().startswith("#"):
            continue
        if not LINE.fullmatch(line):
            raise Malformed(f"line {number} is not Name <e-mail>")
        found.add(line)
    return found


def spans(text):
    """Where the well-formed identity lines of the list's own text stand: the spans its exception covers."""
    found, at = [], 0
    for line in text.split("\n"):
        if LINE.fullmatch(line):
            found.append((at, at + len(line)))
        at += len(line) + 1
    return found


def excepted(hits, covered):
    """The hits left once those of the e-mail and the terms' types inside a covered span are taken out."""
    return [hit for hit in hits if not (hit.type in EXCEPTED and any(start <= hit.start and hit.end <= end for start, end in covered))]


def undated(ident):
    """An identity as `git var` gives it, its date and zone dropped."""
    found = DATED.fullmatch(ident.strip())
    return found.group(1) if found else ident.strip()


def trailers(message, parsed):
    """Each identity trailer of the message: (its line's number, from 1, its value, the value's span in the message). The
    trailers are Git's (`parsed`, the lines of `git interpret-trailers --parse`), each found back at its line, from the end."""
    lines, starts, at = message.split("\n"), [], 0
    for line in lines:
        starts.append(at)
        at += len(line) + 1
    found, last = [], len(lines)
    for item in reversed([TRAILER.fullmatch(line) for line in parsed if TRAILER.fullmatch(line)]):
        key, value = item.group(1).lower(), item.group(2).strip()
        for n in range(last - 1, -1, -1):
            line = TRAILER.fullmatch(lines[n])
            if line and line.group(1).lower() == key and value.startswith(line.group(2).strip()):
                last = n
                if key in KEYS:
                    begin = starts[n] + line.start(2)
                    found.append((n + 1, value, (begin, begin + len(line.group(2).rstrip()))))
                break
    return sorted(found)
