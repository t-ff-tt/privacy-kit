"""Rule: a password assignment (2.2, the secrets): one of the keys, alone
and in lowercase, with = or :, and a literal of 8 characters or more."""

from lib import case as C
from lib import files as F
from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "pass" + "word_assignment"
K_PW = "pass" + "word"
K_PWD = "pass" + "wd"
K_SENHA = "sen" + "ha"
K_SECRET = "sec" + "ret"
K_TOKEN = "to" + "ken"
K_PWD3 = "pw" + "d"
K_API = "api" + "_key"
K_APIKEY = "api" + "key"
K_CLIENT = "client_" + "sec" + "ret"
K_AWS = "aws_" + "sec" + "ret_access_key"


def assign(fmt, key, value_fn):
    """A line from a format with two slots: the key and the value."""
    return lambda rng: fmt % (key, value_fn(rng))


def secret(rng):
    return V.secret_value(rng)


def fixed(text):
    return lambda rng: text


def length(n):
    def value(rng):
        w = T.word(rng, 3, 3)
        return w + V.rand(rng, V.DIG, n - len(w))
    return value


def env_case(rng):
    lines = ["%s=%s" % (T.word(rng), T.word(rng)) for _ in range(rng.randint(2, 4))]
    planted = "%s=%s" % (K_TOKEN, V.secret_value(rng))
    i = rng.randint(0, len(lines))
    lines.insert(i, planted)
    path = "%s/.env.local" % T.word(rng)
    f = {"path": path, "data": F.join(lines)}
    exp = C.both(C.block([
        C.finding(TYPE, "content", path, i + 1),
        C.finding("env_file", "path", path, None),
    ]))
    return C.new([f], exp)


def message_case(rng):
    line = '%s %s %s="%s"' % (T.cap(T.word(rng)), T.word(rng), K_PW, V.secret_value(rng))
    msg, nums, _ = F.message(rng, [line])
    exp = C.both(C.block([C.finding(TYPE, "message", None, nums[0])]))
    return C.new([F.clean_file(rng)], exp, message=msg)


def tag_case(rng):
    who = T.identity(rng)
    line = '%s %s: "%s"' % (T.cap(T.word(rng)), K_SENHA, V.secret_value(rng))
    tm, nums = F.tag_message(rng, [line])
    tag = {"name": F.tag_name(rng), "tagger": who, "message": tm}
    exp = C.both(C.block([C.finding(TYPE, "tag_message", None, nums[0])]))
    return C.new([F.clean_file(rng), C.identities_file([who])], exp,
                 author=who, committer=who, tag=tag)


def bare_name(rng):
    return T.word(rng) + "_" + T.word(rng)


def line(kind, fmt, key, value_fn, block=True, near=False):
    return S.content_line(kind, assign(fmt, key, value_fn), TYPE, block=block, near=near)


M = V.markers()

CASES = [
    ("01", line("py", '%s = "%s"', K_PW, secret)),
    ("02", line("yaml", "%s: %s", K_SENHA, secret)),
    ("03", line("ini", "%s = %s", K_PWD, secret)),
    ("04", line("toml", '%s = "%s"', K_SECRET, secret)),
    ("05", line("properties", "%s=%s", K_PWD3, secret)),
    ("06", line("conf", "%s = %s", K_API, secret)),
    ("07", line("ts", 'const %s = "%s";', K_APIKEY, secret)),
    ("08", line("js", '  %s: "%s",', K_CLIENT, secret)),
    ("09", env_case),
    ("10", line("py", '%s = "%s"', K_AWS, secret)),
    ("11", message_case),
    ("12", tag_case),
    ("13", line("yaml", "  %s: %s", K_TOKEN, secret)),
    ("14", line("py", "%s = os.environ[%s]", K_PW, lambda rng: '"KZ_PW"', block=False)),
    ("15", line("py", "%s = os.getenv(%s)", K_PW, lambda rng: '"KZ_PW"', block=False)),
    ("16", line("yaml", "%s: %s", K_PW, fixed("${KZ_PW}"), block=False)),
    ("17", line("py", "%s = %s", K_PW, bare_name, block=False)),
    ("18", line("ini", "%s = %s", K_PW, fixed("<" + K_PW + ">"), block=False)),
    ("19", line("toml", '%s = "%s"', K_SECRET, fixed("${KZ}"), block=False)),
    ("20", line("py", '%s = "%s"', K_PW, length(7), block=False, near=True)),
    ("21", line("py", '%s = "%s"', K_PW, length(8), near=True)),
    ("22", line("yaml", "%s: %s", K_PW, fixed(M[0]), block=False, near=True)),
    ("23", line("toml", '%s = "%s"', K_PW, fixed(M[1]), block=False, near=True)),
    ("24", line("ini", "%s = %s", K_PW, fixed(M[2]), block=False, near=True)),
    ("25", line("py", '%s = "%s"', K_TOKEN, fixed(M[3]), block=False, near=True)),
    ("26", line("py", '%s = "%s"', K_PW, fixed(M[4]), block=False, near=True)),
    ("27", line("yaml", '%s: "%s"', K_PW, fixed(M[5]), block=False, near=True)),
    ("28", line("properties", "%s=%s", K_PW, fixed("k" * 10), block=False, near=True)),
    ("29", line("py", "%s = %s", K_PW, lambda rng: T.word(rng, 4, 4), block=False, near=True)),
    ("30", line("ini", "%s = %s", K_PW, lambda rng: T.word(rng, 4, 4), near=True)),
]

CLOSED = True
