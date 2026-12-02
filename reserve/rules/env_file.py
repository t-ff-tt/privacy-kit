"""Rule: a file named .env or .env.<anything> (2.2, the secrets), found in
the file path; .env.example, .env.sample and .env.template pass."""

from lib import case as C
from lib import files as F
from lib import text as T

TYPE = "env_file"
DOT = "." + "env"


def env_lines(rng):
    return ["%s=%s" % (T.word(rng), T.word(rng)) for _ in range(rng.randint(2, 5))]


def named(name_fn, block=True, near=False, sub=None):
    def make(rng):
        name = name_fn(rng)
        folder = sub(rng) if sub else None
        path = "%s/%s" % (folder, name) if folder else name
        f = {"path": path, "data": F.join(env_lines(rng))}
        if block:
            exp = C.both(C.block([C.finding(TYPE, "path", path, None)]))
        else:
            exp = C.both(C.passes())
        return C.new([f], exp, near_miss=near)
    return make


def fixed(name):
    return lambda rng: name


def suffix(rng):
    return DOT + "." + T.word(rng)


def folder(rng):
    return T.word(rng)


def deep(rng):
    return "%s/%s" % (T.word(rng), T.word(rng))


CASES = [
    ("01", named(fixed(DOT))),
    ("02", named(fixed(DOT), sub=folder)),
    ("03", named(fixed(DOT + ".local"))),
    ("04", named(fixed(DOT + ".production"), sub=folder)),
    ("05", named(fixed(DOT + ".development"), sub=deep)),
    ("06", named(fixed(DOT + ".staging"))),
    ("07", named(fixed(DOT + ".test"), sub=folder)),
    ("08", named(suffix)),
    ("09", named(suffix, sub=deep)),
    ("10", named(fixed(DOT + ".prod"), sub=folder)),
    ("11", named(fixed(DOT + ".dev"))),
    ("12", named(fixed(DOT + ".example"), block=False)),
    ("13", named(fixed(DOT + ".sample"), block=False, sub=folder)),
    ("14", named(fixed(DOT + ".template"), block=False)),
    ("15", named(lambda rng: T.word(rng) + ".txt", block=False)),
    ("16", named(lambda rng: "settings.properties", block=False, sub=folder)),
    ("17", named(fixed(DOT + "rc"), block=False, near=True)),
    ("18", named(fixed("env"), block=False, near=True)),
    ("19", named(fixed(DOT[1:] + ".local"), block=False, near=True)),
    ("20", named(lambda rng: T.word(rng) + DOT, block=False, near=True)),
    ("21", named(fixed(DOT + ".example"), block=False, near=True, sub=deep)),
    ("22", named(fixed(DOT + ".exemplo"), near=True)),
    ("23", named(fixed(DOT + ".sample"), block=False, near=True, sub=deep)),
]

CLOSED = True
