"""Rule: a URL with a user and a password before its host (2.2, the
secrets). Every host is in a reserved domain, so no e-mail rule is in play."""

from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "url_credentials"


def creds(rng):
    return V.url_with(rng, T.word(rng), V.secret_value(rng))


def with_marker(i):
    return lambda rng: V.url_with(rng, T.word(rng), V.markers()[i])


def user_only(rng):
    return V.url_user_only(rng, T.word(rng))


def plain(rng):
    return "https://%s/%s/%s" % (T.reserved_domain(rng), T.word(rng), T.word(rng))


def with_port(rng):
    return "https://%s:%d/%s" % (T.reserved_domain(rng), rng.randint(1000, 9999), T.word(rng))


def with_query(rng):
    return "https://%s/%s?%s=%s" % (T.reserved_domain(rng), T.word(rng), T.word(rng), T.word(rng))


def md_link(rng):
    return "[%s](%s)" % (T.word(rng), V.url_with(rng, T.word(rng), V.secret_value(rng)))


CASES = [
    ("01", S.content("py", creds, TYPE)),
    ("02", S.content("yaml", creds, TYPE)),
    ("03", S.content("json", creds, TYPE)),
    ("04", S.content("md", creds, TYPE)),
    ("05", S.content("toml", creds, TYPE)),
    ("06", S.content("sh", creds, TYPE)),
    ("07", S.content("ts", creds, TYPE)),
    ("08", S.in_message(creds, TYPE)),
    ("09", S.in_tag(creds, TYPE)),
    ("10", S.content("ini", creds, TYPE)),
    ("11", S.content("csv", creds, TYPE)),
    ("12", S.content("minjs", creds, TYPE)),
    ("13", S.content("py", plain, TYPE, block=False)),
    ("14", S.content("yaml", with_port, TYPE, block=False)),
    ("15", S.content("md", with_query, TYPE, block=False)),
    ("16", S.content("json", plain, TYPE, block=False)),
    ("17", S.in_message(with_query, TYPE, block=False)),
    ("18", S.content("py", with_marker(0), TYPE, block=False, near=True)),
    ("19", S.content("yaml", with_marker(1), TYPE, block=False, near=True)),
    ("20", S.content("md", with_marker(2), TYPE, block=False, near=True)),
    ("21", S.content("json", with_marker(4), TYPE, block=False, near=True)),
    ("22", S.content("toml", with_marker(5), TYPE, block=False, near=True)),
    ("23", S.content("ts", user_only, TYPE, block=False, near=True)),
    ("24", S.content_line("md", md_link, TYPE, near=True)),
]

CLOSED = True
