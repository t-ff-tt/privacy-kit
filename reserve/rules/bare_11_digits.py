"""Rule: the 11 bare digits (2.2, the personal data): the label cpf with a
valid CPF check digit, the label phone with a valid DDD followed by 9, one
finding with both labels when both hold. In the branch with the word, each
label needs its own word near the digits; the result is written for both."""

from lib import case as C
from lib import digits as D
from lib import files as F
from lib import text as T
from lib import values as V

LINE_KINDS = ("md", "txt")


def lab(*labels):
    return lambda rng: V.bare11(rng, labels)


def worded_line(rng, kind, word, value):
    if kind in LINE_KINDS:
        return "%s %s %s: %s" % (T.cap(T.word(rng)), T.word(rng), word, value)
    return F.embed(rng, kind, value, key=word)


def case(value_fn, kind, word=None, labels_without=(), labels_with=(), near=False,
         line_fn=None):
    """A value on one line, with the word given near it, or none."""
    def make(rng):
        value = value_fn(rng)
        if line_fn:
            line = line_fn(rng, value)
        elif word:
            line = worded_line(rng, kind, word, value)
        else:
            line = F.embed(rng, kind, value)
        f, nums = F.make_file(rng, kind, [line])
        return C.new([f], _expect("content", f["path"], nums[0], labels_without, labels_with),
                     near_miss=near)
    return make


def _expect(place, path, line, without, withw):
    a = C.block([C.finding(list(without), place, path, line)]) if without else C.passes()
    b = C.block([C.finding(list(withw), place, path, line)]) if withw else C.passes()
    return C.branches(a, b)


def header(value_fn, word, labels):
    def make(rng):
        value = value_fn(rng)
        head = "%s,%s,%s" % (T.word(rng), word, T.word(rng))
        rows = [",".join(T.words(rng, 3)) for _ in range(rng.randint(1, 3))]
        i = rng.randint(0, len(rows))
        rows.insert(i, "%s,%s,%s" % (T.word(rng), value, T.word(rng)))
        path = "data/%s.csv" % T.word(rng)
        f = {"path": path, "data": F.join([head] + rows)}
        return C.new([f], _expect("content", path, i + 2, labels, labels))
    return make


def message(value_fn, word, labels):
    def make(rng):
        value = value_fn(rng)
        line = "%s %s %s: %s" % (T.cap(T.word(rng)), T.word(rng), word, value)
        msg, nums, _ = F.message(rng, [line])
        return C.new([F.clean_file(rng)], _expect("message", None, nums[0], labels, labels),
                     message=msg)
    return make


def two_words(rng, value):
    return "%s CPF e tel: %s" % (T.cap(T.word(rng)), value)


def far(rng, value):
    return "CPF %s %s" % (" ".join(T.words(rng, 16, 3, 3)), value)


def ddd_then(first):
    def value(rng):
        while True:
            s = "%02d" % rng.choice(sorted(D.DDDS)) + first + V.rand(rng, V.DIG, 8)
            if not D.bare11_labels(s):
                return s
    return value


def twelve(rng):
    return V.cpf(rng) + rng.choice(V.DIG)


CPF = ("cpf",)
PH = ("phone",)
BOTH = ("cpf", "phone")

CASES = [
    ("01", case(lab("cpf"), "md", "CPF", CPF, CPF)),
    ("02", case(lab("cpf"), "json", "cpf", CPF, CPF)),
    ("03", header(lab("cpf"), "cpf", CPF)),
    ("04", case(lab("phone"), "txt", "tel", PH, PH)),
    ("05", case(lab("phone"), "yaml", "celular", PH, PH)),
    ("06", case(lab("phone"), "json", "whatsapp", PH, PH)),
    ("07", case(lab("cpf", "phone"), "md", None, BOTH, BOTH, line_fn=two_words)),
    ("08", case(lab("cpf", "phone"), "txt", "CPF", BOTH, CPF)),
    ("09", case(lab("cpf", "phone"), "yaml", "fone", BOTH, PH)),
    ("10", header(lab("phone"), "telefone", PH)),
    ("11", message(lab("cpf"), "CPF", CPF)),
    ("12", case(lab("phone"), "md", "Mobile", PH, PH)),
    ("13", case(lab("cpf"), "txt", None, CPF, ())),
    ("14", case(lab("phone"), "csv", None, PH, ())),
    ("15", case(lab("cpf", "phone"), "json", None, BOTH, ())),
    ("16", case(lab(), "txt")),
    ("17", case(lab(), "md", "CPF")),
    ("18", case(lab(), "txt", "tel")),
    ("19", case(lab(), "json", "cpf")),
    ("20", header(lab(), "cpf", ())),
    ("21", case(lambda rng: "9" * 11, "md", "tel", near=True)),
    ("22", case(lambda rng: "1" * 11, "txt", "CPF", near=True)),
    ("23", case(lab("cpf"), "md", "CNPJ", CPF, (), near=True)),
    ("24", case(lab("phone"), "txt", "CPF", PH, (), near=True)),
    ("25", case(ddd_then("8"), "md", "celular", near=True)),
    ("26", case(lab("cpf"), "md", None, CPF, (), near=True, line_fn=far)),
    ("27", case(twelve, "txt", "CPF", near=True)),
    ("28", case(V.landline10, "json", "telefone", near=True)),
]

CLOSED = True
