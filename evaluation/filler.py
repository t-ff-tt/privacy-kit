"""The text that cannot form a value (P1; the expectation of P1).

Words of consonant-vowel syllables from d g l m n r v and a e i o u: with no digit, no @,
no /, no - and no _, they form no document, address, path or token; with those consonants
they spell no context word, password key, token prefix, "begin", "users" or "home". The
private terms come from b and j, which the filler never uses, so a term occurs only where
it is planted. quiet() is the check that a drawn noise value (a hash, a UUID, base64, a
token's body) keeps away from every rule and every edge of PLAN.md, 4.4.
"""
from evaluation.digits import edge_free

SYLLABLES = tuple(consonant + vowel for consonant in "dglmnrv" for vowel in "aeiou")
TERM_SYLLABLES = tuple(consonant + vowel for consonant in "bj" for vowel in "aeiou")
FORBIDDEN = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "sk-", "akia", "asia", "xoxb-", "xoxp-", "xapp-",
             "pat-", "cpf", "cnpj", "tel", "fone", "cel", "whats", "zap", "phone", "mobile", "senha", "passw", "pwd",
             "token", "secret", "api_key", "apikey", "/home/", "/users/", "begin", "@", "://")


def word(rng, syllables=(2, 3)):
    return "".join(rng.choice(SYLLABLES) for _ in range(rng.randint(*syllables)))


def sentence(rng, words=(3, 6)):
    return " ".join(word(rng) for _ in range(rng.randint(*words)))


def name(rng):
    """A person's name, two capitalized words."""
    return f"{word(rng).capitalize()} {word(rng).capitalize()}"


def term(rng):
    return "".join(rng.choice(TERM_SYLLABLES) for _ in range(3))


def quiet(text):
    lowered = text.lower()
    return edge_free(text) and not any(part in lowered for part in FORBIDDEN)
