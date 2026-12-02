"""Rule: the formatted phone (2.2, the personal data): parentheses, a space,
a hyphen or +55, a valid DDD, and eight digits from 2 to 6 first or nine
from 6 to 9 first. Only the plain forms are used."""

from lib import shapes as S
from lib import values as V

TYPE = "phone"


def ph(form=None, nine=None, ddd_ok=True, first_ok=True):
    return lambda rng: V.phone(rng, form, ddd_ok, first_ok, nine)


def equal(d, n):
    return lambda rng: V.fmt_phone("paren", d * 2, d * n)


def first(form, digit, length, ddd=None):
    def value(rng):
        while True:
            dd = ddd or "%02d" % rng.choice(sorted(V.D.DDDS))
            num = digit + V.rand(rng, V.DIG, length - 1)
            if not V.D.all_equal(num) and not V.D.all_equal(dd + num):
                return V.fmt_phone(form, dd, num)
    return value


def ten_bare(rng):
    return V.landline10(rng)


CASES = [
    ("01", S.content("md", ph("paren", True), TYPE)),
    ("02", S.content("csv", ph("paren", False), TYPE)),
    ("03", S.content("json", ph("plus", True), TYPE)),
    ("04", S.content("txt", ph("plusparen", True), TYPE)),
    ("05", S.content("yaml", ph("space", True), TYPE)),
    ("06", S.in_message(ph("paren", True), TYPE)),
    ("07", S.in_tag(ph("plus", False), TYPE)),
    ("08", S.content("py", ph("paren", False), TYPE)),
    ("09", S.content("tsv", ph("plusparen", False), TYPE)),
    ("10", S.content("ts", ph("space", False), TYPE)),
    ("11", S.content("md", ph("plus", True), TYPE)),
    ("12", S.content("minjs", ph("paren", True), TYPE)),
    ("13", S.content("md", ph("paren", True, ddd_ok=False), TYPE, block=False)),
    ("14", S.content("csv", ph("plus", False, ddd_ok=False), TYPE, block=False)),
    ("15", S.content("json", ph("plusparen", True, ddd_ok=False), TYPE, block=False)),
    ("16", S.content("txt", ten_bare, TYPE, block=False)),
    ("17", S.in_message(ph("space", True, ddd_ok=False), TYPE, block=False)),
    ("18", S.content("md", equal("9", 9), TYPE, block=False, near=True)),
    ("19", S.content("json", equal("6", 8), TYPE, block=False, near=True)),
    ("20", S.content("txt", first("paren", "5", 9), TYPE, block=False, near=True)),
    ("21", S.content("csv", first("paren", "7", 8), TYPE, block=False, near=True)),
    ("22", S.content("md", first("paren", "6", 9), TYPE, near=True)),
    ("23", S.content("yaml", first("plus", "6", 8), TYPE, near=True)),
    ("24", S.content("json", first("paren", "9", 9, ddd="20"), TYPE, block=False, near=True)),
    ("25", S.content("txt", first("paren", "9", 9, ddd="21"), TYPE, near=True)),
    ("26", S.content("md", first("space", "2", 8, ddd="19"), TYPE, near=True)),
]

CLOSED = True
