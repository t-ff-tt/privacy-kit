"""Rule: the numeric CNPJ (2.2, the personal data), formatted or as 14 bare
digits, only with a valid check digit. Equal digits, a wrong check digit
and 14 bare digits shaped like a date and time pass. The 14 bare digits
carry their result in both branches of the context word."""

from lib import case as C
from lib import files as F
from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "cnpj_numeric"


def valid(rng):
    return V.fmt_cnpj(V.cnpj_num(rng))


def wrong(rng):
    return V.fmt_cnpj(V.cnpj_num(rng, valid=False))


def equal_zeros(rng):
    return V.fmt_cnpj("0" * 14)


def bare(value_fn, kind, with_word, block_without=True, near=False, line_fn=None):
    """Bare digits: with the word near them, both branches block; without
    it, only the branch without the word blocks."""
    def make(rng):
        value = value_fn(rng)
        if line_fn:
            line = line_fn(rng, value)
        elif with_word:
            line = F.embed(rng, kind, value, key="cnpj")
        else:
            line = F.embed(rng, kind, value)
        f, nums = F.make_file(rng, kind, [line])
        hit = C.block([C.finding(TYPE, "content", f["path"], nums[0])])
        without = hit if block_without else C.passes()
        withw = hit if (block_without and with_word) else C.passes()
        return C.new([f], C.branches(without, withw), near_miss=near)
    return make


def header_csv(rng):
    value = V.cnpj_num(rng)
    header = "%s,cnpj,%s" % (T.word(rng), T.word(rng))
    rows = ["%s,%s,%s" % (T.word(rng), V.cnpj_num(rng, valid=False), T.word(rng)) for _ in range(2)]
    i = rng.randint(0, len(rows))
    rows.insert(i, "%s,%s,%s" % (T.word(rng), value, T.word(rng)))
    path = "data/%s.csv" % T.word(rng)
    f = {"path": path, "data": F.join([header] + rows)}
    hit = C.block([C.finding(TYPE, "content", path, i + 2)])
    return C.new([f], C.branches(hit, hit))


def word_far(rng, value):
    pad = " ".join(T.words(rng, 16, 3, 3))
    return "CNPJ %s %s" % (pad, value)


def word_md(rng, value):
    return "%s %s CNPJ %s." % (T.cap(T.word(rng)), T.word(rng), value)


def stamp(rng):
    return V.cnpj_datetime(rng)


CASES = [
    ("01", S.content("md", valid, TYPE)),
    ("02", S.content("csv", valid, TYPE)),
    ("03", S.content("json", valid, TYPE)),
    ("04", S.content("txt", valid, TYPE)),
    ("05", S.content("yaml", valid, TYPE)),
    ("06", S.in_message(valid, TYPE)),
    ("07", S.content("sh", valid, TYPE)),
    ("08", S.content("py", valid, TYPE)),
    ("09", S.in_tag(valid, TYPE)),
    ("10", S.content("tsv", valid, TYPE)),
    ("11", bare(V.cnpj_num, "json", True)),
    ("12", bare(V.cnpj_num, "md", True, line_fn=word_md)),
    ("13", header_csv),
    ("14", bare(V.cnpj_num, "txt", False)),
    ("15", bare(V.cnpj_num, "csv", False)),
    ("16", S.content("md", wrong, TYPE, block=False)),
    ("17", S.content("json", wrong, TYPE, block=False)),
    ("18", bare(lambda rng: V.cnpj_num(rng, valid=False), "txt", True, block_without=False)),
    ("19", S.in_message(wrong, TYPE, block=False)),
    ("20", bare(stamp, "csv", False, block_without=False)),
    ("21", S.content("md", equal_zeros, TYPE, block=False, near=True)),
    ("22", bare(lambda rng: "0" * 14, "txt", True, block_without=False, near=True)),
    ("23", bare(stamp, "json", False, block_without=False, near=True)),
    ("24", bare(lambda rng: V.cnpj_datetime(rng, year=1969), "txt", False, near=True)),
    ("25", bare(lambda rng: V.cnpj_datetime(rng, year=2100), "md", False, near=True)),
    ("26", bare(lambda rng: V.cnpj_datetime(rng, month=13), "csv", False, near=True)),
    ("27", bare(lambda rng: V.cnpj_datetime(rng, hour=25), "txt", False, near=True)),
    ("28", bare(V.cnpj_num, "md", False, near=True, line_fn=word_far)),
]

CLOSED = True
