"""Rule: a vendor token (2.2, the secrets). Bodies are as long as the
vendor issues them; near misses differ in the prefix or the form only."""

from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "to" + "ken"


def tok(kind):
    return lambda rng: V.token(rng, kind)


def near(kind):
    return lambda rng: V.token_near(rng, kind)


def sentence_end(kind):
    def line(rng):
        return "%s %s %s." % (T.cap(T.word(rng)), T.word(rng), V.token(rng, kind))
    return line


def csv_cell(kind):
    def line(rng):
        return "%s,%s,%s" % (T.word(rng), V.token(rng, kind), T.word(rng))
    return line


def random_id(rng):
    return T.word(rng) + "_" + V.body(rng, V.LETDIG, 24)


def two_files(rng):
    """A token in one file and a private-key block in another, with a token
    in the message too: three findings."""
    from lib import case as C
    from lib import files as F
    a, na = F.make_file(rng, "py", [F.embed(rng, "py", V.token(rng, "gh" + "p_"))])
    b, nb = F.make_file(rng, "json", [F.embed(rng, "json", V.key_one_line(rng, "RSA"))])
    line = "%s %s %s" % (T.cap(T.word(rng)), T.word(rng), V.token(rng, "xo" + "xb-"))
    msg, nm, _ = F.message(rng, [line])
    exp = C.both(C.block([C.finding(TYPE, "content", a["path"], na[0]),
                          C.finding("private_key", "content", b["path"], nb[0]),
                          C.finding(TYPE, "message", None, nm[0])]))
    return C.new([a, b], exp, message=msg)


CASES = [
    ("01", S.content("py", tok("gh" + "p_"), TYPE)),
    ("02", S.content("yaml", tok("gh" + "o_"), TYPE)),
    ("03", S.content("json", tok("gh" + "u_"), TYPE)),
    ("04", S.content("sh", tok("gh" + "s_"), TYPE)),
    ("05", S.content("md", tok("gh" + "r_"), TYPE)),
    ("06", S.content("toml", tok("github_pat"), TYPE)),
    ("07", S.content("ts", tok("ant"), TYPE)),
    ("08", S.content("js", tok("proj"), TYPE)),
    ("09", S.content("ini", tok("AK" + "IA"), TYPE)),
    ("10", S.content("properties", tok("AS" + "IA"), TYPE)),
    ("11", S.content("yaml", tok("xo" + "xb-"), TYPE)),
    ("12", S.in_message(tok("xo" + "xp-"), TYPE)),
    ("13", S.in_tag(tok("xa" + "pp-"), TYPE)),
    ("14", S.content("minjs", tok("hub"), TYPE)),
    ("15", S.content("csv", tok("gh" + "p_"), TYPE)),
    ("16", S.content("py", lambda rng: V.hexdigest(rng, 40), TYPE, block=False)),
    ("17", S.content("json", lambda rng: V.hexdigest(rng, 64), TYPE, block=False)),
    ("18", S.content("yaml", lambda rng: V._uuid(rng), TYPE, block=False)),
    ("19", S.content("md", lambda rng: V.base64_blob(rng, 60), TYPE, block=False)),
    ("20", S.content("txt", random_id, TYPE, block=False)),
    ("21", S.content("py", near("gh"), TYPE, block=False, near=True)),
    ("22", S.content("js", near("gh_dash"), TYPE, block=False, near=True)),
    ("23", S.content("toml", near("github_pa"), TYPE, block=False, near=True)),
    ("24", S.content("ts", near("ant"), TYPE, block=False, near=True)),
    ("25", S.content("json", near("proj"), TYPE, block=False, near=True)),
    ("26", S.content("ini", near("aws_lower"), TYPE, block=False, near=True)),
    ("27", S.content("yaml", near("aws_prefix"), TYPE, block=False, near=True)),
    ("28", S.content("md", near("slack"), TYPE, block=False, near=True)),
    ("29", S.content("sh", near("slack_us"), TYPE, block=False, near=True)),
    ("30", S.content("py", near("hub"), TYPE, block=False, near=True)),
    ("31", S.content("json", near("hub_us"), TYPE, block=False, near=True)),
    ("32", S.content_line("md", sentence_end("gh" + "p_"), TYPE, near=True)),
    ("33", S.content_line("csv", csv_cell("AK" + "IA"), TYPE, near=True)),
    ("34", two_files),
]

CLOSED = True
