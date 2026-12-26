"""The owner's private terms (PLAN.md, 2.5; decisions 11, 43 and 66).

The list lives outside every repository, at `~/.config/privacy-kit/private-terms.txt` by `Path.home()`, or in the file a
flag names. A line that starts with `#`, after its spaces, is a comment; a blank line is skipped; a term is its line with
the spaces around it stripped, and `word:` before it asks for the whole word. A term matches the text folded as the context
word's is (`personal.fold`: the accents dropped, the case kept, so NFC and NFD match alike), ignoring case; a `word:` term's
two ends are checked by `personal.edge` on that folded text, whose case is the original's, so that a camelCase step still ends
a word (decision 56's function, one source). A term is never printed, nor its length.
"""
import os
import pwd
import re
from pathlib import Path

from privacy_kit import lists, personal
from privacy_kit.findings import Hit

TYPE = "private_term"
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


class PrivateTerms:
    """The terms' rule: one hit per match, of the type `private_term`. A class, so that the engine's child receives it by pickle."""
    type = TYPE

    def __init__(self, terms):
        self.terms = tuple(terms)

    def __call__(self, text, place, path):
        folded, origin = personal.fold(text)
        hits = []
        for term, whole in self.terms:
            # a word: term from every start, so that an occurrence that is no whole word never hides an overlapping one
            # that is (decision 69); a substring term keeps one hit per match
            pattern = f"(?=({re.escape(term)}))" if whole else re.escape(term)
            for m in re.finditer(pattern, folded, re.IGNORECASE):
                start, end = m.span(1) if whole else m.span()
                if whole and not (personal.edge(folded, start) and personal.edge(folded, end)):
                    continue
                hits.append(Hit(start, end, TYPE) if origin is None else Hit(origin[start], origin[end - 1] + 1, TYPE))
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
