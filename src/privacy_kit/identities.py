"""The identity check (PLAN.md, 2.8; decisions 12, 66 and 67).

`.privacy-kit/identities` holds one identity a line, `Name <e-mail>`, as Git records it; `#` comment lines and blank lines
are skipped, and any other line is a configuration error. The commit mode compares the author and the committer, as `git var`
gives them, with the list; the message mode, each identity trailer, as `git interpret-trailers --parse --no-divider` reads the
trailers, as Git reads them with no configuration at all (decision 69, its note; decision 79); the push and whole-repository modes, each commit's
author and committer and each annotated tag's tagger, as the objects record them (P7).
The comparison is exact, case included. The list's exact strings pass the e-mail rule and the private terms only inside the
list's own lines and inside a listed trailer's value (`excepted`). Nothing here prints a name or an e-mail.
"""
import bisect
import posixpath
import re

from privacy_kit import lists

FILE = ".privacy-kit/identities"
TRAILER = re.compile(r"([A-Za-z0-9-]+)[ \t]*:[ \t]*(.*)")
KEYS = {"signed-off-by", "co-authored-by"}
SIGNATURE = re.compile(r"^-----BEGIN (?:PGP SIGNATURE|PGP MESSAGE|SIGNED MESSAGE|SSH SIGNATURE)-----", re.MULTILINE)  # Git's four
STRIPPED = set(",:;<>\"\\'")  # Git strips these at a name's and an e-mail's ends, with every character up to the space
TRIMMED = " \t\r\n"  # what Git trims of a trailer's value, its ASCII white space alone
EXCEPTED = {"email", "private_term"}
MISSING = ("kit: .privacy-kit/identities: missing: write one identity a line, Name <e-mail>, as Git records it; "
           "git var GIT_AUTHOR_IDENT shows yours")


class Malformed(Exception):
    """A line of the list that is not an identity: its number, never its text."""


def stripped(c):
    """Whether Git strips a character at a name's or an e-mail's ends (its `crud`): up to the space, and the signs above."""
    return ord(c) <= 32 or c in STRIPPED


def recorded(text):
    """The text as Git records a name or an e-mail (decision 85): what it strips taken off both ends, and `<`, `>` and the
    line feed taken out of its middle, byte by byte as Git's own rule, a non-ASCII character kept."""
    start, end = 0, len(text)
    while start < end and stripped(text[start]):
        start += 1
    while end > start and stripped(text[end - 1]):
        end -= 1
    return "".join(c for c in text[start:end] if c not in "<>\n")


def is_list(path):
    """Whether a path, as typed or as the index names it, is the identities list (decision 69: `./` and the like)."""
    return posixpath.normpath(path) == FILE


def identity(line):
    """The identity a line of the list holds, or None for a blank line or a comment: one function for the list and for its
    exception (decision 69), so that a comment shaped like an identity is neither. A line's trailing carriage return is no
    part of it. ValueError for any other line."""
    line = line[:-1] if line.endswith("\r") else line
    if not line.strip(TRIMMED) or line.lstrip(TRIMMED).startswith("#"):  # Git's white space alone, never a name's no-break space (decision 96)
        return None
    name, between, rest = line.rpartition(" <")
    if not between or not rest.endswith(">"):
        raise ValueError("shape")
    email = rest[:-1]
    if not name or recorded(name) != name or recorded(email) != email:
        raise ValueError("recorded")  # Git would record it otherwise, so it never matches (decision 85)
    return line


def parse(data):
    """The list's identities, as written, from its bytes, by the one reader of the kit's text files."""
    try:
        text = lists.text(data)
    except UnicodeDecodeError:
        raise Malformed("is not UTF-8") from None
    found = set()
    for number, line in enumerate(text.split("\n"), 1):
        try:
            held = identity(line)
        except ValueError as error:
            raise Malformed(f"line {number} is not Name <e-mail>" if error.args == ("shape",)
                            else f"line {number} is not as Git records it") from None
        if held is not None:
            found.add(held)
    return found


def in_order(data):
    """The list's identities, in its own order, each once: what the whole-repository mode prints (PLAN.md, 2.7). The list is
    one that `parse` has read already."""
    found = []
    for line in lists.text(data).split("\n"):
        held = identity(line)
        if held is not None and held not in found:
            found.append(held)
    return found


def spans(text, people=None):
    """Where the well-formed identity lines of the list's own text stand whose identity is on the list of now (`people`; every
    one, when there is no list of now): the spans its exception covers (decision 79)."""
    found, at = [], 0
    for line in text.split("\n"):
        try:
            held = identity(line)
        except ValueError:
            held = None
        if held is not None and (people is None or held in people):
            found.append((at, at + len(held)))
        at += len(line) + 1
    return found


def excepted(hits, covered):
    """The hits left once those of the e-mail and the terms' types inside a covered span are taken out. The spans lie apart,
    so a hit's one candidate is found by bisection, and the work never grows with the list's length (decision 69)."""
    covered = sorted(covered)
    starts = [start for start, _ in covered]
    kept = []
    for hit in hits:
        at = bisect.bisect_right(starts, hit.start) - 1
        if hit.type in EXCEPTED and at >= 0 and hit.end <= covered[at][1]:
            continue
        kept.append(hit)
    return kept


def undated(ident):
    """An identity as `git var` or an object gives it, its date and zone dropped by their position, after the last `>`
    (decision 85): never by Python's own white space, which would take a name's no-break space."""
    ident = ident.rstrip("\n")
    end = ident.rfind(">")
    return ident[:end + 1] if end >= 0 else ident


def keyed(message):
    """Whether a message holds the key of an identity trailer, in any case and anywhere: with none, Git is not asked for its
    trailers (P12, D)."""
    lowered = message.lower()
    return any(key in lowered for key in KEYS)


def unsigned(message):
    """A tag's message up to its signature, which Git keeps at its end: cut, as Git cuts it, at the last line that opens one."""
    starts = [found.start() for found in SIGNATURE.finditer(message)]
    return message[:starts[-1]] if starts else message


def trailers(message, parsed):
    """Each identity trailer of the message, and how many identity trailers Git reads that the kit cannot place. A trailer
    found is (its line's number, from 1, its value, the value's span in the message, over its continuation lines when Git
    folds it). The trailers are Git's (`parsed`, the lines of `git interpret-trailers --parse --no-divider`), each found back
    at its line, from the end; an identity trailer not found back is counted, never dropped in silence (decision 69)."""
    lines, starts, at = message.split("\n"), [], 0
    for line in lines:
        starts.append(at)
        at += len(line) + 1
    found, unplaced, last = [], 0, len(lines)
    for item in reversed([item for line in parsed if (item := TRAILER.fullmatch(line))]):
        key, value = item.group(1).lower(), item.group(2).strip(TRIMMED)
        for n in range(last - 1, -1, -1):
            line = TRAILER.fullmatch(lines[n])
            if line and line.group(1).lower() == key and value.startswith(line.group(2).strip(TRIMMED)):
                last = n
                if key in KEYS:
                    begin = starts[n] + line.start(2)
                    end = begin + len(line.group(2).rstrip(TRIMMED))
                    for k in range(n + 1, len(lines)):  # a folded trailer's continuation lines start with a space or a tab
                        if lines[k][:1] not in (" ", "\t") or not lines[k].strip(TRIMMED):
                            break
                        end = starts[k] + len(lines[k].rstrip(TRIMMED))
                    found.append((n + 1, value, (begin, end)))
                break
        else:
            unplaced += key in KEYS
    return sorted(found), unplaced
