"""Rule: the alphanumeric CNPJ (2.2, the personal data), formatted with
letters or as 14 bare characters with a letter and the last two numeric,
only with a valid check digit. A wrong check digit and a lowercase letter
pass. The 14 bare characters go with the 14 bare digits, so they carry
their result in both branches of the context word."""

from lib import case as C
from lib import files as F
from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "cnpj_alphanumeric"


def valid(rng):
    return V.fmt_cnpj(V.cnpj_alnum(rng))


def wrong(rng):
    return V.fmt_cnpj(V.cnpj_alnum(rng, valid=False))


def lower_fmt(rng):
    return V.fmt_cnpj(V.lower_one(rng, V.cnpj_alnum(rng)))


def lower_bare(rng):
    return V.lower_one(rng, V.cnpj_alnum(rng))


def letter_tail(rng):
    s = V.cnpj_alnum(rng)
    return V.fmt_cnpj(s[:13] + rng.choice("BDGKPVZ"))


def bare(value_fn, kind, with_word, block_without=True, near=False, line_fn=None):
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


def word_md(rng, value):
    return "%s %s CNPJ: %s" % (T.cap(T.word(rng)), T.word(rng), value)


def word_far(rng, value):
    pad = " ".join(T.words(rng, 16, 3, 3))
    return "cnpj %s %s" % (pad, value)


def header_tsv(rng):
    value = V.cnpj_alnum(rng)
    header = "\t".join([T.word(rng), "CNPJ", T.word(rng)])
    rows = ["\t".join([T.word(rng), V.cnpj_alnum(rng, valid=False), T.word(rng)]) for _ in range(2)]
    i = rng.randint(0, len(rows))
    rows.insert(i, "\t".join([T.word(rng), value, T.word(rng)]))
    path = "data/%s.tsv" % T.word(rng)
    f = {"path": path, "data": F.join([header] + rows)}
    hit = C.block([C.finding(TYPE, "content", path, i + 2)])
    return C.new([f], C.branches(hit, hit))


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
    ("10", S.content("toml", valid, TYPE)),
    ("11", bare(V.cnpj_alnum, "json", True)),
    ("12", bare(V.cnpj_alnum, "md", True, line_fn=word_md)),
    ("13", header_tsv),
    ("14", bare(V.cnpj_alnum, "txt", False)),
    ("15", bare(V.cnpj_alnum, "csv", False)),
    ("16", S.content("md", wrong, TYPE, block=False)),
    ("17", S.content("json", wrong, TYPE, block=False)),
    ("18", bare(lambda rng: V.cnpj_alnum(rng, valid=False), "txt", True, block_without=False)),
    ("19", S.in_message(wrong, TYPE, block=False)),
    ("20", S.content("csv", wrong, TYPE, block=False)),
    ("21", S.content("json", lower_fmt, TYPE, block=False, near=True)),
    ("22", bare(lower_bare, "txt", False, block_without=False, near=True)),
    ("23", S.content("md", letter_tail, TYPE, block=False, near=True)),
    ("24", bare(V.cnpj_alnum, "md", False, near=True, line_fn=word_far)),
    ("25", bare(lower_bare, "json", True, block_without=False, near=True)),
    ("26", S.in_message(lower_fmt, TYPE, block=False, near=True)),
]

CLOSED = True
