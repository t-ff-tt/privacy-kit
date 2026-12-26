"""A private term written another way than the list has it (the expectation of P13c; decision 186). First the proof of what must not be lost, before any code of the step: every hit of the
terms' look, whose code of before stands here as it was, and every place of the fold. Every name is invented.
"""
import random
import re

from privacy_kit import personal, terms
from privacy_kit.findings import Hit


def rule(*listed):
    return terms.PrivateTerms(terms.parse("\n".join(listed).encode()))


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


def test_the_fold_is_the_one_of_before():  # T4: each letter, and the place that it came from
    import unicodedata
    text = "".join(map(chr, [*range(0x250), *range(0x300, 0x500), *range(0x1E00, 0x2000), 0x212A, 0xAC00, 0x1D11E])) + "abc \u00e7 abc"
    pairs = [(part, at) for at, char in enumerate(text) for part in unicodedata.normalize("NFD", char) if not unicodedata.combining(part)]
    assert personal.fold(text) == ("".join(part for part, _ in pairs), [at for _, at in pairs])
