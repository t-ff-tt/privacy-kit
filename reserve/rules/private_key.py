"""Rule: a private-key block (2.2, the secrets). Each block is written on
one line, its line breaks escaped, so that its line is never in doubt."""

from lib import files as F
from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "private_key"


def key(kind):
    return lambda rng: V.key_one_line(rng, kind)


def pub(kind):
    return lambda rng: V.pub_one_line(rng, kind)


def ssh_public(rng):
    return "ssh-ed25519 AAAA%s %s" % (V.body(rng, V.B64.replace("/", ""), 64), V.email_reserved(rng))


def pem_lines(rng, kind):
    return [V.pub_header(kind)] + V.b64_lines(rng, 3) + [V.pub_footer(kind)]


def multi_public(kind):
    def make(rng):
        from lib import case as C
        data = ("\n".join(pem_lines(rng, kind)) + "\n").encode("utf-8")
        f = {"path": "certs/%s.pem" % T.word(rng), "data": data}
        return C.new([f], C.both(C.passes()))
    return make


CASES = [
    ("01", S.content("json", key(""), TYPE)),
    ("02", S.content("py", key("RSA"), TYPE)),
    ("03", S.content("yaml", key("OPENSSH"), TYPE)),
    ("04", S.content("toml", key("EC"), TYPE)),
    ("05", S.content("md", key("PGP"), TYPE)),
    ("06", S.content("ts", key("DSA"), TYPE)),
    ("07", S.content("txt", key("RSA"), TYPE)),
    ("08", S.content("sh", key(""), TYPE)),
    ("09", S.in_message(key("OPENSSH"), TYPE)),
    ("10", S.in_tag(key("RSA"), TYPE)),
    ("11", S.content("minjs", key(""), TYPE)),
    ("12", S.content("json", pub(""), TYPE, block=False)),
    ("13", S.content("py", pub("CERT"), TYPE, block=False)),
    ("14", S.content_line("txt", ssh_public, TYPE, block=False)),
    ("15", multi_public("CERT")),
    ("16", multi_public("")),
    ("17", S.content("yaml", lambda rng: V.base64_blob(rng, 88), TYPE, block=False)),
    ("18", S.content("json", pub("RSA"), TYPE, block=False, near=True)),
    ("19", S.content("md", pub("PGP"), TYPE, block=False, near=True)),
    ("20", S.content("json", key("ENCRYPTED"), TYPE, near=True)),
    ("21", S.content("ini", pub("EC"), TYPE, block=False, near=True)),
    ("22", S.in_message(pub(""), TYPE, block=False, near=True)),
    ("23", S.content("md", key("OPENSSH"), TYPE, near=True)),
]

CLOSED = True
