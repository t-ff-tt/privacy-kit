"""Rule: the formatted CPF (2.2, the personal data), NNN.NNN.NNN-NN, only
with a valid check digit; equal digits and a wrong check digit pass. The
11 bare digits are the rule bare_11_digits."""

from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "cpf"


def valid(rng):
    return V.fmt_cpf(V.cpf(rng))


def wrong(rng):
    return V.fmt_cpf(V.cpf(rng, valid=False))


def off_by_one(rng):
    s = V.cpf(rng)
    return V.fmt_cpf(s[:10] + str((int(s[10]) + 1) % 10))


def first_off(rng):
    s = V.cpf(rng)
    return V.fmt_cpf(s[:9] + str((int(s[9]) + 1) % 10) + s[10])


def equal(d):
    return lambda rng: V.fmt_cpf(d * 11)


def labelled(rng):
    return "CPF: %s" % valid(rng)


def in_parens(rng):
    return "%s %s (%s)." % (T.cap(T.word(rng)), T.word(rng), valid(rng))


def two_rows(rng):
    """Two valid values on two rows and a wrong one on a third: two findings."""
    from lib import case as C
    from lib import files as F
    rows = [F.embed(rng, "csv", valid(rng)), F.embed(rng, "csv", valid(rng)),
            F.embed(rng, "csv", wrong(rng))]
    f, nums = F.make_file(rng, "csv", rows)
    exp = C.both(C.block([C.finding(TYPE, "content", f["path"], nums[0]),
                          C.finding(TYPE, "content", f["path"], nums[1])]))
    return C.new([f], exp)


CASES = [
    ("01", S.content("md", valid, TYPE)),
    ("02", S.content("csv", valid, TYPE)),
    ("03", S.content("json", valid, TYPE)),
    ("04", S.content("txt", valid, TYPE)),
    ("05", S.content("py", valid, TYPE)),
    ("06", S.content("yaml", valid, TYPE)),
    ("07", S.in_message(valid, TYPE)),
    ("08", S.in_tag(valid, TYPE)),
    ("09", S.in_path(valid, TYPE)),
    ("10", S.content("tsv", valid, TYPE)),
    ("11", S.content("minjs", valid, TYPE)),
    ("12", S.content("sh", valid, TYPE)),
    ("13", S.content("md", wrong, TYPE, block=False)),
    ("14", S.content("csv", wrong, TYPE, block=False)),
    ("15", S.content("json", wrong, TYPE, block=False)),
    ("16", S.content("txt", wrong, TYPE, block=False)),
    ("17", S.in_message(wrong, TYPE, block=False)),
    ("18", S.content("md", equal("1"), TYPE, block=False, near=True)),
    ("19", S.content("csv", equal("7"), TYPE, block=False, near=True)),
    ("20", S.content("json", off_by_one, TYPE, block=False, near=True)),
    ("21", S.content("txt", first_off, TYPE, block=False, near=True)),
    ("22", S.content_line("md", labelled, TYPE, near=True)),
    ("23", S.content_line("txt", in_parens, TYPE, near=True)),
    ("24", S.in_path(equal("3"), TYPE, block=False, near=True)),
    ("25", two_rows),
]

CLOSED = True
