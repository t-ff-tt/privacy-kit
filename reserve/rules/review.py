"""Review (2.3): a file of 16 MiB or more, and a binary file, with a NUL
byte in its first 8000 bytes, Git's rule. The files hold only lowercase
syllables, spaces, line breaks and control bytes, so nothing else is read.
No case sits near the size limit that P2 measures."""

from lib import case as C
from lib import files as F
from lib import text as T

MIB = 1 << 20
BIG = 17 * MIB
CONTROL = bytes(range(1, 9)) + bytes(range(14, 32))


def filler(rng, n):
    lines = []
    size = 0
    while size < min(n, 1 << 16):
        line = " ".join(T.words(rng, rng.randint(4, 10)))
        lines.append(line)
        size += len(line) + 1
    block = ("\n".join(lines) + "\n").encode("ascii")
    reps = n // len(block) + 1
    return (block * reps)[:n]


def big(ext, with_clean=False):
    def make(rng):
        path = "%s/%s%s" % (rng.choice(["dump", "logs", "data"]), T.word(rng), ext)
        f = {"path": path, "data": filler(rng, BIG)}
        files = [f]
        if with_clean:
            files.append(F.clean_file(rng, "md"))
        return C.new(files, C.both(C.review([path])))
    return make


def binary_bytes(rng, nul_at, size=12000):
    data = bytearray(filler(rng, size))
    for _ in range(40):
        i = rng.randrange(nul_at + 1, size)
        data[i] = rng.choice(CONTROL)
    data[nul_at] = 0
    return bytes(data)


def text_with_nul(rng, nul_at, size=12000):
    data = bytearray(filler(rng, size))
    data[nul_at] = 0
    return bytes(data)


def binary(nul_at, ext, near=False, with_clean=False):
    def make(rng):
        path = "%s/%s%s" % (rng.choice(["assets", "img", "bin"]), T.word(rng), ext)
        f = {"path": path, "data": binary_bytes(rng, nul_at)}
        files = [f]
        if with_clean:
            files.append(F.clean_file(rng, "txt"))
        return C.new(files, C.both(C.review([path])), near_miss=near)
    return make


def late_nul(nul_at):
    def make(rng):
        path = "notes/%s.txt" % T.word(rng)
        f = {"path": path, "data": text_with_nul(rng, nul_at)}
        return C.new([f], C.both(C.passes()), near_miss=True)
    return make


CASES = [
    ("01", big(".txt")),
    ("02", big(".log", with_clean=True)),
    ("03", big(".sql")),
    ("04", binary(0, ".bin")),
    ("05", binary(500, ".dat", with_clean=True)),
    ("06", binary(3000, ".png")),
    ("07", binary(7999, ".bin", near=True)),
    ("08", late_nul(8000)),
    ("09", late_nul(8001)),
]

CLOSED = True
