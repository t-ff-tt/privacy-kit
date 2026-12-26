"""The owner's private terms (PLAN.md, 2.5; decisions 11, 43 and 66).

The list lives outside every repository, at `~/.config/privacy-kit/private-terms.txt` by `Path.home()`, or in the file a
flag names. A line that starts with `#`, after its spaces, is a comment; a blank line is skipped; a term is its line with
the spaces around it stripped, and `word:` before it asks for the whole word. A term matches the text folded as the context
word's is (`personal.fold`: the accents dropped, the case kept, so NFC and NFD match alike), ignoring case; a `word:` term's
two ends are checked by `personal.edge` on that folded text, whose case is the original's, so that a camelCase step still ends
a word (decision 56's function, one source). A term is never printed, nor its length.

What a program writes another way is found too, and only adds to that look (decision 186): the term's space and its quotes, around the whole term alone;
and a letter written by an escape, by its bytes or by an entity, in a second reading of the text that puts each one whole.
"""
import bisect
import functools
import os
import pwd
import re
from pathlib import Path

from privacy_kit import lists, personal
from privacy_kit.findings import Hit

TYPE = "private_term"
GAP = re.compile(r"[^\S\n]*\n[^\S\n]*(?:(?:#+|//+|\*|>+)[^\S\n]+)?|[^\S\n]+|[+_-]")  # a term's space: any run of blanks, or one line's break with the mark of a comment or of a
#   quotation after it; a link's +; and, as a file's or a variable's name has them, one _ or one -
PLAIN = str.maketrans("\u2018\u2019\u201c\u201d\u2010\u2011\u2012\u2013\u2014", "''\"\"-----")  # a word processor's quotes and hyphens
MARK = "\u0300"  # what the fold drops: it fills a written character's place, so that every other one stays where it was
HEX, BARS = "[0-9A-Fa-f]", r"(?<!\\)\\++"  # a run of bars, from its first alone, so that a long one is read once
HIGH = "[89A-Fa-f]" + HEX  # a byte past ASCII
RAW = "[\x80-\xbf\u20ac\u201a\u0192\u201e\u2026\u2020\u2021\u02c6\u2030\u0160\u2039\u0152\u017d\u2018\u2019\u201c\u201d\u2022\u2013\u2014\u02dc\u2122\u0161\u203a\u0153\u017e\u0178]"  # one that goes on a
#   letter of UTF-8, read alone, by Latin-1 or by cp1252
WRITTEN = re.compile(rf"(?P<bytes>(?:[\xc2-\xdf]{RAW}|\xe2{RAW}{{2}}|{BARS}(?:[x']{HIGH}|[23][0-7]{{2}})|%(?:25)?(?:{HIGH}|2{HEX})|=[89A-F][0-9A-F](?:=\r?\n(?==[89A-F]))?)+)"
                     rf"|(?P<point>{BARS}u(?:{HEX}{{4}}|\{{{HEX}{{2,6}}\}}))|(?P<html>&(?:#\d{{1,6}}|#[xX]{HEX}{{1,5}}|[A-Za-z]{{2,8}});)|(?P<soft>=\r?\n)"
                     "|(?P<sign>[\u2018\u2019\u201c\u201d\u2010-\u2014])")  # the bytes of a crooked file, of a program, of RTF, of Git's own paths, of a link and of a saved e-mail;
#   JSON's and a program's own; HTML's; a saved e-mail's broken line; and a word processor's
BYTE = re.compile(rf"\\+(?P<octal>[0-7]{{3}})|(?:\\+(?=[x'])|%25(?={HEX}{{2}})|(?=[%=]))(?P<kind>[x'%=]?)(?P<hex>{HEX}{{2}})(?:=\r?\n)?|[^\x00-\x7f]")
TERMINAL = re.compile("(?<=[A-Za-z\xc0-\xff])[\x80-\x84\x87\x88\x93](?=[A-Za-z\xc0-\xff])|(?<=[A-Za-z])\xc6(?=[a-z])")  # what a file in cp850, read by Latin-1, holds inside a word: there
#   cp1252 has a quote, a dash or none, and Latin-1's capital stands before no small letter
SHOWN = "~/.config/privacy-kit/private-terms.txt"


def default_path():
    return home() / ".config" / "privacy-kit" / "private-terms.txt"


def home():
    """The home folder; an empty HOME, or a relative one, names none, so the account's own is taken, as when there is no HOME."""
    if os.path.isabs(os.environ.get("HOME", "/")):
        return Path.home()
    try:
        return Path(pwd.getpwuid(os.getuid()).pw_dir)
    except KeyError:  # an account that the system does not know: no home, and so no list
        return Path(os.devnull)


def parse(data):
    """The list's terms from its bytes, each as (its folded text, whether it is a whole word); UnicodeDecodeError when the
    bytes are not UTF-8, and Unreadable when a term holds a NUL: the caller takes both as unreadable."""
    found = []
    for line in lists.text(data).split("\n"):  # the reader turns each CRLF into a line feed: one rule for the line ends
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        whole = line.startswith("word:")
        term = line[len("word:"):].strip() if whole else line
        if "\0" in term:  # UTF-16 with no mark, read as UTF-8: no text would match it (decision 174)
            raise lists.Unreadable
        if term:
            found.append((personal.fold(term)[0], whole))
    return found


def lowered(folded):
    """A folded text in small letters, each in its place, with the two signs that a search ignoring case takes for a letter of ASCII, and lower() leaves."""
    return folded.lower().replace("\u0131", "i").replace("\u017f", "s")


def places(text, word, every):
    """Where a word stands, by a plain search, which costs far less than an expression: from every start, or one after the other."""
    at = text.find(word)
    while at >= 0:
        yield at
        at = text.find(word, at + (1 if every else len(word)))


def padded(plain, said):
    """A character, and marks up to the length of what wrote it; or that itself, when it writes a plain letter or a digit, since no program does."""
    plain = plain.translate(PLAIN)
    return said if plain.isascii() and plain.isalnum() else plain[:len(said)].ljust(len(said), MARK)


def put_whole(kind, said, alone):
    """What a text wrote another way, each character at the start of its own signs. A byte that is no part of a character of UTF-8 is Latin-1's, when its sign
    is one of `alone`."""
    if kind == "html":
        from html import unescape  # here, since few texts ask for it
        return padded(unescape(said), said)
    if kind != "bytes":
        return padded("" if kind == "soft" else said if kind == "sign" else chr(min(int(said.strip("\\u{}"), 16), 0x10FFFF)), said)
    from urllib.parse import unquote
    found = list(BYTE.finditer(said))
    values = [int(b["octal"], 8) if b["octal"] else int(b["hex"], 16) if b["hex"] else ord(b[0]) if b[0] < "\u0100" else b[0].encode("cp1252")[0] for b in found]
    shown, at, n = "", 0, 0
    for char in unquote("".join(f"%{value:02X}" for value in values), errors="surrogateescape"):
        lone = "\udc80" <= char <= "\udcff"
        n += 1 if lone else len(char.encode())
        own, at = said[at:found[n - 1].end()], found[n - 1].end()
        shown += own if lone and (found[n - 1]["kind"] or " ") not in alone else padded(chr(ord(char) - 0xDC00) if lone else char, own)
    return shown


@functools.cache
def terminal():
    """cp850's letters, by the character that Latin-1 gives the same byte."""
    from urllib.parse import unquote
    return str.maketrans("".join(map(chr, range(128, 256))), unquote("".join(f"%{byte:02X}" for byte in range(128, 256)), "cp850"))


def readings(text):
    """What a text says when each character that it writes another way is put whole; and as a file in cp850, when it holds what only one has."""
    alone = "x%" + "'" * text.startswith("{\\rtf") + "=" * bool(re.search(r"=\r?\n", text))
    known: dict[str, str] = {}  # a text writes the same few letters over and over
    if (again := WRITTEN.sub(lambda m: known.get(m[0]) or known.setdefault(m[0], put_whole(m.lastgroup, m[0], alone)), text)) != text:
        yield again
    if TERMINAL.search(text):
        yield text.translate(terminal())


class Spaced:
    """A text with each gap that a term's space takes as one space, where a plain search finds a term of two words; and where each place of it was."""

    def __init__(self, low):
        self.text, self.after, self.moved, moved = GAP.sub(" ", low), [0], [0], 0
        for m in GAP.finditer(low):
            if len(m[0]) > 1:
                moved += len(m[0]) - 1
                self.after.append(m.end() - moved)
                self.moved.append(moved)

    def place(self, at):
        return at + self.moved[bisect.bisect_right(self.after, at) - 1]


class PrivateTerms:
    """The terms' rule: one hit per match, of the type `private_term`. A class, so that the engine's child receives it by pickle."""
    type = TYPE

    def __init__(self, terms):
        self.terms = []
        for term, whole in terms:
            low, plain = lowered(term), lowered(term.translate(PLAIN))
            other = GAP.sub(" ", plain) if len(term.split()) > 1 or plain != low else ""
            solid = other and term.isascii() and term[0].isalnum() and term[-1].isalnum()  # where the list's own way of writing it is one of the others
            self.terms.append((term, whole, low, max(GAP.split(low), key=len) if term.isascii() else "", other, solid))

    def __call__(self, text, place, path):
        hits = self.look(text)  # today's, which nothing below takes a hit from
        for reading in readings(text):
            hits += self.look(reading, again=True)
        return list(dict.fromkeys(hits))

    def look(self, text, again=False):
        """A text's hits: a term as the list has it; and, whole words alone, with its space and its quotes written another way. In a second reading, each one goes up
        to the end of what wrote its last letter."""
        folded, origin = personal.fold(text)
        low, hits = lowered(folded), []
        spaced: Spaced | None = None

        def is_word(span):
            return personal.edge(folded, span[0]) and personal.edge(folded, span[1])
        for term, whole, small, longest, other, solid in self.terms:
            if longest not in low:  # no more is the term, then
                continue
            # a word: term from every start, so that an occurrence that is no whole word never hides an overlapping one
            # that is (decision 69); a substring term keeps one hit per match
            if solid:
                spans = []
            elif longest:
                spans = [(at, at + len(small)) for at in places(low, small, whole)]
            else:
                pattern = f"(?=({re.escape(term)}))" if whole else re.escape(term)
                spans = [m.span(1) if whole else m.span() for m in re.finditer(pattern, folded, re.IGNORECASE)]
            spans = [span for span in spans if not whole or is_word(span)]
            if other:
                spaced = spaced or Spaced(low)
                for at in places(spaced.text, other, True):
                    span = spaced.place(at), spaced.place(at + len(other) - 1) + 1
                    if is_word(span) or not whole and low[slice(*span)] == small:
                        spans.append(span)
            for start, end in spans:
                if origin is not None:
                    end = origin[end - 1] + 1 if not again else origin[end] if end < len(origin) else len(text)
                    start = origin[start]
                hits.append(Hit(start, end, TYPE))
        return hits


def load(flag_path, required):
    """The terms' rule, or why there is none: (the rule or None, a line for the standard error or None, a review line or None)."""
    path, shown = (flag_path, flag_path) if flag_path is not None else (default_path(), SHOWN)
    try:
        data = None if flag_path is None and os.path.exists(home()) and not os.path.isdir(home()) else lists.found(path)  # HOME=/dev/null: no home, so no list
        if data is None and flag_path is None and not os.path.isabs(os.environ.get("HOME", "/")):
            data = lists.found(Path.home() / ".config" / "privacy-kit" / "private-terms.txt")  # where v1.0.0, and a shell's `~`, look with such a HOME
        found = None if data is None else parse(data)
    except (lists.Unreadable, UnicodeDecodeError):
        return None, None, f"{shown}: review: the private terms list is unreadable; make it readable"
    if found is None:
        if flag_path is None and not required:
            return None, f"kit: private terms: off: no list at {SHOWN}", None
        why = "missing, and this repository requires it" if flag_path is None else "missing"
        return None, None, f"{shown}: review: the private terms list is {why}; write it, one term a line"
    if not found:
        return None, None, f"{shown}: review: the private terms list is empty; write one term a line"
    return PrivateTerms(found), None, None
