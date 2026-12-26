"""A private term written another way than the list has it, or hidden by a file's own bytes (the expectation of P13c; decision 186): what the rule finds besides, each form with its excerpt; what it goes on
letting by; and that nothing of today's look is lost, whose code stands here as it was. Every name is invented.
"""
import random
import re

import pytest

from privacy_kit import cli, engine, findings, personal, terms
from privacy_kit.engine import Engine
from privacy_kit.findings import Hit

ONE, TWO, QUOTED, LAST = "Itapuama\u00e7u", "Blue Heron", "Sant'Elmo", "Arau\u00e1"  # an accent inside; two words; an apostrophe; an accent at the end
FOUND = {  # name: (what the list has, the text, the excerpt)
    **{name: (ONE, f"see {said} here", said) for name, said in {
        "JSON's escape": "Itapuama\\u00e7u", "the same inside another JSON": "Itapuama\\\\u00e7u", "a program's, in two digits": "Itapuama\\xe7u", "its bytes": "Itapuama\\xc3\\xa7u", "a point between braces": "Itapuama\\u{e7}u", "a link's": "Itapuama%C3%A7u",
        "a link's, twice": "Itapuama%25C3%25A7u", "a link's in one byte": "Itapuama%E7u", "an entity by name": "Itapuama&ccedil;u", "in decimal": "Itapuama&#231;u", "in hexadecimal": "Itapuama&#xe7;u", "a saved e-mail's": "Itapuama=C3=A7u",
        "Git's own of a path": "Itapuama\\303\\247u", "its bytes read one by one": "Itapuama\u00c3\u00a7u", "a capital so, by cp1252": "ITAPUAMA\u00c3\u2021U", "a letter and its mark, each escaped": "Itapuamac\\u0327u",
    }.items()},
    "a saved e-mail's broken line, inside a letter": (ONE, "Itapuama=C3=\n=A7u", "Itapuama=C3=\n=A7u"), "between two letters": (ONE, "Itapu=\r\nama=C3=A7u", "Itapu=\r\nama=C3=A7u"), "a saved e-mail's in one byte": (ONE, "Itapuama=E7u =\nx", "Itapuama=E7u"),
    "RTF's": (ONE, "{\\rtf1 Itapuama\\'e7u}", "Itapuama\\'e7u"), "a byte that is not UTF-8, on another line": (ONE, b"caf\xe9\n" + ONE.encode(), "Itapuama\u00c3\u00a7u"), "a file cut inside a letter": (ONE, (ONE + " \u00e7").encode()[:-1], "Itapuama\u00c3\u00a7u"),
    "a terminal's old letters": (ONE, ONE.encode("cp850"), "Itapuama\x87u"), "the same, by another word": (LAST, "Arau\u00e1 e a\u00e7\u00e3o".encode("cp850"), "Arau\xa0"), "a letter outside the list's own case": (ONE, "ITAPUAMA\\u00c7U", "ITAPUAMA\\u00c7U"),
    "the last letter, up to its end": (LAST, "Arau%C3%A1%20x", "Arau%C3%A1"), "the last letter, at the text's end": (LAST, "Arau\\u00e1", "Arau\\u00e1"),
    **{f"its space: {name}": (TWO, f"see {said} here", said) for name, said in {
        "two of them": "Blue  Heron", "one that does not break": "Blue\u00a0Heron", "a tab": "Blue\tHeron", "a link's": "Blue%20Heron", "a link's plus": "Blue+Heron", "an entity": "Blue&nbsp;Heron", "a hyphen": "blue-heron", "an underscore": "BLUE_HERON", "a dash": "Blue\u2013Heron",
        "a line's break": "Blue\nHeron", "with Windows' own": "Blue\r\nHeron", "in a comment": "Blue\n# Heron", "in a comment of two bars": "Blue\n  // Heron", "in a block's": "Blue\n * Heron", "in a quotation": "Blue\n> Heron", "a break written in JSON": "Blue\\nHeron",
    }.items()},
    **{f"its apostrophe: {name}": (QUOTED, f"see {said} here", said) for name, said in {
        "a curly one": "Sant\u2019Elmo", "in JSON": "Sant\\u2019Elmo", "an entity": "Sant&rsquo;Elmo", "a plain one's entity": "Sant&#39;Elmo", "a link's": "Sant%E2%80%99Elmo", "its bytes read one by one": "Sant\u00e2\u20ac\u2122Elmo",
    }.items()},
    "the list's own is curly": ("Sant\u2019Elmo", "see Sant'Elmo here", "Sant'Elmo"), "the list's own has two spaces": ("Blue  Heron", "see Blue Heron here", "Blue Heron"), "a whole word's mark": ("word:Blue Heron", "x/blue_heron.txt", "blue_heron"),
    "an accent and a space": ("Itapuama\u00e7u do Sul", "Itapuama%C3%A7u%20do+Sul", "Itapuama%C3%A7u%20do+Sul"), "after one that is no whole word": (TWO, "xblue-heron blue-heron", "blue-heron"), "three words, a gap of each kind": ("Blue Heron Bay", "Blue\n# Heron_Bay", "Blue\n# Heron_Bay"),
}
SILENT = {  # name: (what the list has, the text): each stays so, by its name on the public list or because it is none
    "the two words glued": (TWO, "BlueHeron"), "two signs": (TWO, "Blue--Heron"), "a period": (TWO, "blue.heron"), "an empty line between": (TWO, "Blue\n\nHeron"), "two items of a list": (TWO, "- Blue\n- Heron"), "two numbered items": (TWO, "1. Blue\n2. Heron"),
    "a hyphen inside a run of blanks": (TWO, "Blue - Heron"), "a longer word, before": (TWO, "xblue_heron"), "a longer word, after": (TWO, "blue-herons"), "tags between the words": (TWO, "Blue <b>Heron</b>"),
    "a period that stands for itself, beside a letter outside ASCII": ("stra\u00dfe.x", "stra\u00dfeyx"), "LaTeX's accent": (ONE, "Itapuama\\c{c}u"), "a syllable's hyphen at a line's end": (ONE, "Itapua-\nma\u00e7u"), "a plain letter's number": ("vale", "val=65 val\\x65 val%65 val&#101; val\\u0065"), "a color in a link": ("Lora", "?color=E3 lor=E0"),
    "a quote in a program's text": ("word:Inter", "echo '<td align=\\'center\\'>';"), "a byte in octal, alone": (ONE, "Itapuama\\347u"), "a quote of RTF's in another file": (ONE, "Itapuama\\'e7u"), "a curly quote that opens another word": ("word:Elmo", "sant\u2019elmos"),
    "Latin-1's noise, taken for a terminal's": ("Ruy", "O ru\u00eddo\u2013e a rua".encode("cp1252")), "a capital of Latin-1 before a capital": ("SAO", "S\u00c6O".encode("latin-1")), "a point that no letter has": ("vale", "val\\u{ffffff}"),
}
SCREEN = {"Arau%C3%A1.pdf": "[private_term].pdf", "Arau%C3%A1%C3%A9.pdf": "[private_term]%C3%A9.pdf", "x_Itapuama\\303\\247u_y.pdf": "x_[private_term]_y.pdf", "blue_heron-2.pdf": "[private_term]-2.pdf", "arau\u0061\u0301b.pdf": "[private_term]b.pdf"}  # a path as shown


def rule(*listed):
    return terms.PrivateTerms(terms.parse("\n".join(listed).encode()))


def searched(listed, text):
    text = engine.decode(text) if isinstance(text, bytes) else text
    detect = [rule(listed)]
    return {text[hit.start:hit.end] for hit in engine.read_again(detect, text, "content", "a.txt", detect[0](text, "content", "a.txt"))}


def before(listed, text):
    """The terms' look as it was before P13c, letter by letter: every hit of it has to stay."""
    folded, origin = personal.fold(text)
    hits = []
    for term, whole in listed:
        pattern = f"(?=({re.escape(term)}))" if whole else re.escape(term)
        for m in re.finditer(pattern, folded, re.IGNORECASE):
            start, end = m.span(1) if whole else m.span()
            if whole and not (personal.edge(folded, start) and personal.edge(folded, end)):
                continue
            hits.append(Hit(start, end, "private_term") if origin is None else Hit(origin[start], origin[end - 1] + 1, "private_term"))
    return hits


@pytest.mark.parametrize("name", FOUND)
def test_a_term_written_another_way_is_found(name):  # T1
    listed, text, excerpt = FOUND[name]
    assert searched(listed, text) == {excerpt}


@pytest.mark.parametrize("name", SILENT)
def test_what_goes_on_passing(name):  # T2
    assert searched(*SILENT[name]) == set()


PIECES = ["blue", "heron", "s\u00e3o", "elmo", "sant", "ita\u00fa", "amp", "xe3", "aa", "aaa", "20", "nbsp", "stra\u00dfe", "\u03c3\u03bf\u03c6\u03bf\u03c2", "rio-sul", "ilha", "kis", "\u0131lha", "k\u0131\u017f", "\u212ais"]
SIGNS = [" ", "  ", "\u00a0", "-", "_", "+", "\n", "\n# ", "'", "\u2019", "%20", "=\n", "&", ";", "\\", "", "", "\u0300", "\u212a", "\u0131", "\u017f", "&atilde;", "\\u00e3", "%C3%A3", "\\xe3"]


def test_nothing_of_the_look_of_before_is_lost():  # T3: the step's second worst error; the lists and the texts are drawn, with what overlaps, what stands inside an escape, and what case ignores in another letter
    lost = []
    for seed in range(1500):
        rng = random.Random(f"P13c:T3:{seed}")
        listed = "\n".join(rng.choice(["", "word:"]) + rng.choice([" ", " ", "\u2019", "\u00a0", "-", "", "  "]).join(rng.choices(PIECES, k=rng.choice([1, 1, 2, 3]))) for _ in range(4))
        text = "".join(rng.choice([rng.choice(PIECES), rng.choice(SIGNS), rng.choice(listed.split("\n")).removeprefix("word:")]) for _ in range(30))
        kept = set(rule(listed)(text, "content", "a.txt"))
        lost += [seed for hit in before(terms.parse(listed.encode()), text) if hit not in kept][:1]
    assert lost == []


def test_the_fold_is_the_one_of_before():  # T4: by runs, and not letter by letter
    import unicodedata
    text = "".join(map(chr, [*range(0x250), *range(0x300, 0x500), *range(0x1E00, 0x2000), 0x212A, 0xAC00, 0x1D11E])) + "abc \u00e7 abc"
    pairs = [(part, at) for at, char in enumerate(text) for part in unicodedata.normalize("NFD", char) if not unicodedata.combining(part)]
    assert personal.fold(text) == ("".join(part for part, _ in pairs), [at for _, at in pairs])


@pytest.mark.parametrize("path", SCREEN)
def test_no_piece_of_a_term_stays_on_the_screen(path):  # T5
    detect = [rule(LAST, ONE, TWO)]
    hits = engine.read_again(detect, path, "path", path, detect[0](path, "path", path))
    assert findings.redact_path(path, hits) == SCREEN[path]


HOSTILE = {"JSON's escapes": "Itapuama\\u00e7u Blue Heron ", "a link's": "Itapuama%C3%A7u%20Blue%20Heron+", "bars": "\\", "bytes read one by one": "Itapuama\u00c3\u00a7u Blue\u00a0Heron ", "entities": "&atilde;&amp;", "a saved e-mail": "Itapuama=C3=A7u =\nBlue ",
           "a gap at each sign": "blue heron_blue-heron+", "blanks": " " * 50 + "\n", "a terminal's": "a\x87u Blue Heron ", "one word over and over": "blue "}


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_text_ends_in_time(monkeypatch, name):  # T6: every rule, with 500 terms; a quarter of the size limit, with ten times the search's
    monkeypatch.setattr(engine, "TIMEOUT", 20)
    text = HOSTILE[name] * (engine.SIZE_LIMIT // 4 // len(HOSTILE[name]))
    with Engine([*cli.RULES, rule(ONE, TWO, *(f"Heron {n} Blue" for n in range(498)))]) as searcher:
        assert searcher.search(text, "content", "a.txt")[1] is None


def test_a_term_that_is_nowhere_asks_for_no_expression(monkeypatch):  # T7: counted, with no clock: what lets a long list end in time
    asked, real = [], terms.Spaced
    monkeypatch.setattr(terms, "Spaced", lambda low: asked.append(1) or real(low))
    rule(*(f"Heron {n} Blue" for n in range(50)))("a plain text of blue and of no other\n" * 50, "content", "a.txt")
    rule(TWO, "Blue Bay")("the blue heron of the blue bay", "content", "a.txt")
    assert len(asked) == 1


def test_a_text_s_letters_are_put_whole_once_each(monkeypatch):  # T8: counted, with no clock; and nothing is kept from one text to the next
    asked, real = [], terms.put_whole
    monkeypatch.setattr(terms, "put_whole", lambda *args: asked.append(args[1]) or real(*args))
    for _ in range(2):
        rule(ONE)("Itapuama\\u00e7u \\u00e7 \\u00e3 " * 30, "content", "a.txt")
    assert asked == ["\\u00e7", "\\u00e3"] * 2
