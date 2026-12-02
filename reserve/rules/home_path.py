"""Rule: the absolute path of a home folder (2.2, the personal data), on
macOS, Linux and a Windows drive. The forms <...> and $VAR pass, and so do
the non-personal names of the fixed list, exactly."""

from lib import shapes as S
from lib import text as T
from lib import values as V

TYPE = "home_path"


def hp(style):
    return lambda rng: V.home_path(rng, style)


def under(root, name):
    return lambda rng: root + name + "/" + T.word(rng)


def placeholder(rng):
    return V.MAC + "<user>/" + T.word(rng)


def dollar(rng):
    return V.LINUX + "$USER/" + T.word(rng)


def tilde(rng):
    return "~/" + T.word(rng) + "/" + T.word(rng)


def system(rng):
    return "/usr/local/" + T.word(rng)


CASES = [
    ("01", S.content("md", hp("mac"), TYPE)),
    ("02", S.content("sh", hp("linux"), TYPE)),
    ("03", S.content("txt", hp("win"), TYPE)),
    ("04", S.content("json", hp("mac"), TYPE)),
    ("05", S.content("yaml", hp("linux"), TYPE)),
    ("06", S.content("py", hp("mac"), TYPE)),
    ("07", S.in_message(hp("linux"), TYPE)),
    ("08", S.in_tag(hp("mac"), TYPE)),
    ("09", S.content("ini", hp("win"), TYPE)),
    ("10", S.content("csv", hp("linux"), TYPE)),
    ("11", S.content("toml", hp("mac"), TYPE)),
    ("12", S.content("md", hp("win"), TYPE)),
    ("13", S.content("md", placeholder, TYPE, block=False)),
    ("14", S.content("sh", dollar, TYPE, block=False)),
    ("15", S.content("py", tilde, TYPE, block=False)),
    ("16", S.content("yaml", system, TYPE, block=False)),
    ("17", S.in_message(tilde, TYPE, block=False)),
    ("18", S.content("md", under(V.MAC, V.SHARED), TYPE, block=False, near=True)),
    ("19", S.content("yaml", under(V.LINUX, V.CONTAINER[3]), TYPE, block=False, near=True)),
    ("20", S.content("sh", under(V.LINUX, V.CONTAINER[0]), TYPE, block=False, near=True)),
    ("21", S.content("json", under(V.LINUX, V.CONTAINER[1]), TYPE, block=False, near=True)),
    ("22", S.content("ts", under(V.LINUX, V.CONTAINER[2]), TYPE, block=False, near=True)),
    ("23", S.content("md", under(V.LINUX, V.CONTAINER[3] + "s"), TYPE, near=True)),
    ("24", S.content("txt", under(V.MAC, V.SHARED + "s"), TYPE, near=True)),
]

CLOSED = True
