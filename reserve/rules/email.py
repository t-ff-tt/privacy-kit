"""Rule: an e-mail address (2.2, the personal data), except the reserved
domains of RFC 2606 and RFC 6761, with any subdomain of them."""

from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "e" + "mail"


def addr(rng):
    return V.email(rng)


def at(dom_fn):
    return lambda rng: T.address(rng, dom_fn(rng))


def tld(t):
    return lambda rng: T.word(rng) + t


def fixed(d):
    return lambda rng: d


def sub_of(base):
    return lambda rng: T.word(rng) + "." + base


EX = "example"


def contacts(rng):
    """A contact list: an address, a phone and a reserved address, each on
    its own line: two findings."""
    from lib import case as C
    from lib import files as F
    lines = ["- %s: %s" % (T.word(rng), V.email(rng)),
             "- %s: %s" % (T.word(rng), V.phone(rng)),
             "- %s: %s" % (T.word(rng), V.email_reserved(rng))]
    f, nums = F.make_file(rng, "md", lines)
    exp = C.both(C.block([C.finding(TYPE, "content", f["path"], nums[0]),
                          C.finding("phone", "content", f["path"], nums[1])]))
    return C.new([f], exp)

CASES = [
    ("01", S.content("md", addr, TYPE)),
    ("02", S.content("csv", addr, TYPE)),
    ("03", S.content("json", addr, TYPE)),
    ("04", S.content("py", addr, TYPE)),
    ("05", S.content("txt", addr, TYPE)),
    ("06", S.content("yaml", addr, TYPE)),
    ("07", S.in_message(addr, TYPE)),
    ("08", S.in_tag(addr, TYPE)),
    ("09", S.in_path(addr, TYPE)),
    ("10", S.content("minjs", addr, TYPE)),
    ("11", S.content("ts", addr, TYPE)),
    ("12", S.content("toml", addr, TYPE)),
    ("13", S.content("md", at(tld(".test")), TYPE, block=False)),
    ("14", S.content("json", at(fixed(EX + ".com")), TYPE, block=False)),
    ("15", S.content("py", at(tld(".invalid")), TYPE, block=False)),
    ("16", S.content("csv", at(tld("." + EX)), TYPE, block=False)),
    ("17", S.in_message(at(tld(".localhost")), TYPE, block=False)),
    ("18", S.content("yaml", at(fixed(EX + ".org")), TYPE, block=False)),
    ("19", S.content("md", at(fixed(EX + ".com.br")), TYPE, near=True)),
    ("20", S.content("txt", at(fixed("test" + ".com")), TYPE, near=True)),
    ("21", S.content("json", at(sub_of(EX + ".net")), TYPE, block=False, near=True)),
    ("22", S.content("csv", at(lambda rng: T.word(rng) + EX + ".com"), TYPE, near=True)),
    ("23", S.content("py", at(fixed(EX + ".co")), TYPE, near=True)),
    ("24", S.content("md", at(lambda rng: T.word(rng) + "." + EX + ".com.br"), TYPE, near=True)),
    ("25", S.in_path(at(tld(".test")), TYPE, block=False, near=True)),
    ("26", contacts),
]

CLOSED = True
