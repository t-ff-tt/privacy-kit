"""Words, names, domains and filler, built from syllables at run time.

The filler's consonants leave out the letters of the context words and of
the fake terms, so no filler word can form one of them.
"""

CONS = "bdgkpvz"
VOWELS = "aeiou"
# The fake terms always hold a syllable with one of these, never in filler.
TERM_CONS = "wy"


def syl(rng, cons=CONS):
    return rng.choice(cons) + rng.choice(VOWELS)


def word(rng, lo=2, hi=3):
    return "".join(syl(rng) for _ in range(rng.randint(lo, hi)))


def cap(w):
    return w[:1].upper() + w[1:]


def words(rng, n, lo=2, hi=3):
    return [word(rng, lo, hi) for _ in range(n)]


def sentence(rng, n=None):
    n = n or rng.randint(4, 8)
    ws = words(rng, n)
    return cap(" ".join(ws)) + "."


def person(rng):
    return cap(word(rng)) + " " + cap(word(rng, 2, 4))


TLDS = (".com", ".com.br", ".net", ".org", ".io", ".net.br")
RESERVED_TLDS = (".test", ".example", ".invalid", ".localhost")
RESERVED_BASES = ("example" + ".com", "example" + ".net", "example" + ".org")


def domain(rng):
    """A domain outside the reserved ones."""
    return word(rng) + rng.choice(TLDS)


def reserved_domain(rng):
    k = rng.randint(0, 2)
    if k == 0:
        return word(rng) + rng.choice(RESERVED_TLDS)
    if k == 1:
        return rng.choice(RESERVED_BASES)
    return word(rng) + "." + rng.choice(RESERVED_BASES)


def local_part(rng):
    k = rng.randint(0, 2)
    if k == 0:
        return word(rng)
    if k == 1:
        return word(rng) + "." + word(rng)
    return word(rng) + "_" + word(rng)


AT = chr(64)


def address(rng, dom):
    return local_part(rng) + AT + dom


def identity(rng):
    """A Git identity whose e-mail is in a reserved domain."""
    return "%s <%s>" % (person(rng), word(rng) + AT + reserved_domain(rng))


def fake_term(rng):
    """A fake private term: syllables, one of them with a term consonant."""
    n = 3
    pos = rng.randrange(n)
    parts = []
    for i in range(n):
        parts.append(syl(rng, TERM_CONS if i == pos else CONS))
    return "".join(parts)


CLOSED = True
