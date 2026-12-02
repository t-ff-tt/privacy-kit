"""The generator's own checks of 2.2, 2.3, 2.5 and 2.8, in two readings.

The strict reading hits only what every reading of the promise would hit;
the loose one hits whatever some reading might hit. The self-check asks
each case's expected findings to equal both, so that no expected result
rests on an edge the promise leaves open. Each hit is a location and the
set of its types; two hits on one location are an error of the case.
"""

import re
import unicodedata

from . import digits as D
from . import values as V
from . import text as T
from .case import IDENTITIES

AT = T.AT
ALNUM_US = set(V.LETDIG + "_")


def fold(s):
    nf = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nf if not unicodedata.combining(c)).casefold()


def basename(path):
    return path.rsplit("/", 1)[-1]


def extension(path):
    b = basename(path)
    if b.startswith(".env"):
        return ".env"
    if b.endswith(".min.js"):
        return ".min.js"
    i = b.rfind(".")
    return b[i:] if i > 0 else ""


CONFIG_EXT = {".ini", ".yaml", ".yml", ".toml", ".properties", ".conf", ".env"}
CODE_EXT = {".py", ".js", ".ts", ".min.js"}


class Ctx:
    def __init__(self, path=None, lines=None):
        self.path = path
        ext = extension(path) if path else ""
        self.config = ext in CONFIG_EXT
        self.code = ext in CODE_EXT
        self.sep = {".csv": ",", ".tsv": "\t"}.get(ext)
        self.header = lines[0] if (self.sep and lines) else None


# ---------------------------------------------------------------- edges

BEFORE_OK = set(" \t\"'`:=,;[{(/")
AFTER_OK = set(" \t\"'`,;]}).:/")


def clean_before(line, i):
    if i == 0:
        return True
    c = line[i - 1]
    if c not in BEFORE_OK:
        return False
    if c in ",/(" and i >= 2 and line[i - 2].isdigit():
        return False
    return True


def clean_after(line, j):
    if j >= len(line):
        return True
    c = line[j]
    if c not in AFTER_OK:
        return False
    if c in ".,:/)" and j + 1 < len(line) and line[j + 1].isdigit():
        return False
    return True


# ---------------------------------------------------------------- words

CONTEXT = {
    "cpf": ("cpf",),
    "cnpj": ("cnpj",),
    "phone": ("tel", "telefone", "fone", "celular", "cel", "whatsapp",
              "whats", "zap", "phone", "mobile", "cell"),
}


def _word_ok(fl, a, b, strict):
    before = fl[a - 1] if a > 0 else ""
    after = fl[b] if b < len(fl) else ""
    if strict:
        bad = lambda c: c != "" and (c.isalnum() or c in "_-")
    else:
        bad = lambda c: c != "" and c.isalpha()
    return not bad(before) and not bad(after)


def word_near(line, start, end, label, strict, ctx):
    fl = fold(line)
    words = CONTEXT[label]
    if len(fl) != len(line):
        return not strict
    for w in words:
        for m in re.finditer(re.escape(w), fl):
            a, b = m.start(), m.end()
            if not _word_ok(fl, a, b, strict):
                continue
            if b <= start:
                gap = start - b
            elif a >= end:
                gap = a - end
            else:
                continue
            if gap <= (20 if strict else 80):
                return True
    if ctx is not None and ctx.header is not None:
        head = fold(ctx.header)
        if strict:
            cells = line.split(ctx.sep)
            hcells = head.split(ctx.sep)
            value = line[start:end]
            for i, cell in enumerate(cells):
                if cell == value and i < len(hcells) and hcells[i] in words:
                    return True
        else:
            for w in words:
                for m in re.finditer(re.escape(w), head):
                    if _word_ok(head, m.start(), m.end(), False):
                        return True
    return False


# ---------------------------------------------------------------- secrets

def _pk_strict():
    d = re.escape(V.DASH)
    kinds = "(?:(?:RSA|EC|DSA|ENCRYPTED|OPENSSH) )?"
    return re.compile(d + "BEGIN " + kinds + V.PK + " KEY" + d
                      + "|" + d + "BEGIN PGP " + V.PK + " KEY BLOCK" + d)


PK_STRICT = _pk_strict()
PK_LOOSE = re.compile("(?i)BEGIN[A-Z ]{0,40}" + V.PK + " KEY")

BODY = "[A-Za-z0-9_-]"
_GH = "g" + "h"
VENDOR_STRICT = [re.compile(p) for p in (
    "(?<![A-Za-z0-9_-])" + _GH + "[pousr]_[A-Za-z0-9]{20,}(?![A-Za-z0-9_])",
    "(?<![A-Za-z0-9_-])git" + "hub_pat_[A-Za-z0-9_]{20,}(?![A-Za-z0-9_])",
    "(?<![A-Za-z0-9_-])s" + "k-(?:ant|proj)-" + BODY + "{20,}",
    "(?<![A-Za-z0-9_-])(?:AK" + "IA|AS" + "IA)[A-Z0-9]{16}(?![A-Za-z0-9])",
    "(?<![A-Za-z0-9_-])(?:xo" + "xb|xo" + "xp|xa" + "pp)-[A-Za-z0-9-]{10,}",
    "(?<![A-Za-z0-9_-])pa" + "t-na1-[0-9a-f-]{30,}",
)]
LOOSE_PREFIXES = ("git" + "hub_pat_", _GH + "p_", _GH + "o_", _GH + "u_",
                  _GH + "s_", _GH + "r_", "s" + "k-", "xo" + "xb-",
                  "xo" + "xp-", "xa" + "pp-", "pa" + "t-")
AWS_LOOSE = re.compile("(?i:ak" + "ia|as" + "ia)[A-Z0-9]{12}")
BODY_RE = re.compile(BODY + "*")


def token_spans(line, strict):
    spans = []
    if strict:
        for rx in VENDOR_STRICT:
            for m in rx.finditer(line):
                spans.append((m.start(), m.end()))
    else:
        low = line.lower()
        for p in LOOSE_PREFIXES:
            i = low.find(p)
            while i >= 0:
                b = BODY_RE.match(line, i + len(p))
                if b.end() - b.start() >= 8:
                    spans.append((i, b.end()))
                i = low.find(p, i + 1)
        for m in AWS_LOOSE.finditer(line):
            spans.append((m.start(), m.end()))
    return _merge(spans)


def _merge(spans):
    out = []
    for a, b in sorted(spans):
        if out and a < out[-1][1]:
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        else:
            out.append((a, b))
    return out


KEYS = ("aws_" + "sec" + "ret_access_key", "client_" + "sec" + "ret",
        "api" + "_key", "api" + "key", "pass" + "word", "pass" + "wd",
        "sen" + "ha", "sec" + "ret", "to" + "ken", "pw" + "d")
_KEYALT = "|".join(KEYS)
PW_STRICT = re.compile("(?<![A-Za-z0-9_\"'.$-])(" + _KEYALT + ")[ \t]*[:=](?![=])[ \t]*(.*)$")
PW_LOOSE = re.compile("(?i)(" + _KEYALT + ")[A-Za-z0-9_]*[\"']?[ \t]*[:=][ \t]*(.*)$")
YOUR = re.compile("(?i)^your[-_.]?(?:pass" + "word|to" + "ken|key|sec" + "ret)(?:[-_.]?here)?$")
ENV_READ = ("os.environ", "os.getenv", "getenv", "$")


def settled_pass(value):
    """The values the promise says pass, in a password assignment."""
    if value in ("change" + "me", "change" + "-me"):
        return True
    if YOUR.match(value):
        return True
    if re.fullmatch("[xX]+", value) or re.fullmatch(r"\*+", value):
        return True
    if value.startswith("<") and value.endswith(">"):
        return True
    if len(set(value)) == 1:
        return True
    return False


def _literal(rest):
    """The value after the key: (quoted, text) or None."""
    if not rest:
        return None
    q = rest[0]
    if q in "\"'":
        j = rest.find(q, 1)
        if j < 0:
            return None
        return True, rest[1:j]
    return False, rest


def password_hit(line, ctx, strict):
    rx = PW_STRICT if strict else PW_LOOSE
    found = False
    for m in rx.finditer(line):
        lit = _literal(m.group(2))
        if lit is None:
            continue
        quoted, value = lit
        if any(value.startswith(e) for e in ENV_READ) and quoted is False:
            continue
        if not quoted:
            if strict:
                if not ctx.config or re.search(r"\s", value.strip()) or value != value.strip():
                    continue
            else:
                value = value.split()[0] if value.split() else ""
                if ctx.code:
                    continue
                if any(value.startswith(e) for e in ENV_READ):
                    continue
        if len(value) < 8 or settled_pass(value):
            continue
        found = True
    return found


URL_LOOSE = re.compile("(?i)[a-z][a-z0-9+.-]*://([^\\s/" + AT + ":]*):([^\\s/" + AT + "]*)" + AT)
URL_STRICT = re.compile("(?<![A-Za-z0-9+.-])[a-z][a-z0-9+.-]*://([A-Za-z0-9._-]+):([^\\s/" + AT + ":\"']+)" + AT + "[A-Za-z0-9.-]+")


def url_hit(line, strict):
    rx = URL_STRICT if strict else URL_LOOSE
    for m in rx.finditer(line):
        pw = m.group(2)
        markers = V.markers()
        if pw in markers:
            continue
        if strict and (settled_pass(pw) or pw.startswith("$")):
            continue
        return True
    return False


# ---------------------------------------------------------------- documents

CPF_F = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")
CNPJ_F = re.compile(r"[A-Za-z0-9]{2}\.[A-Za-z0-9]{3}\.[A-Za-z0-9]{3}/[A-Za-z0-9]{4}-\d{2}")
DIGITS = re.compile(r"\d+")
UPRUN = re.compile(r"[A-Z0-9]+")
IDENT = re.compile(r"[A-Za-z0-9_]+")


def formatted_hits(line, strict):
    out = []
    for m in CPF_F.finditer(line):
        s = re.sub(r"\D", "", m.group())
        if strict and not (clean_before(line, m.start()) and clean_after(line, m.end())):
            continue
        if D.cpf_valid(s) and not D.all_equal(s):
            out.append(({"cpf"}, m.start()))
    for m in CNPJ_F.finditer(line):
        s = re.sub(r"[./-]", "", m.group())
        if strict and not (clean_before(line, m.start()) and clean_after(line, m.end())):
            continue
        if any(c.isalpha() for c in s):
            if s[:12] == s[:12].upper() and D.cnpj_valid(s):
                out.append(({"cnpj_alphanumeric"}, m.start()))
        elif D.cnpj_valid(s) and not D.all_equal(s):
            if strict and D.is_datetime14(s, 60):
                continue
            out.append(({"cnpj_numeric"}, m.start()))
    return out


def bare_hits(line, ctx, branch, strict):
    out = []
    for m in DIGITS.finditer(line):
        s = m.group()
        a, b = m.start(), m.end()
        if strict and not (clean_before(line, a) and clean_after(line, b)):
            continue
        if len(s) == 11:
            labels = D.bare11_labels(s)
        elif len(s) == 14:
            ok = D.cnpj_valid(s) and not D.all_equal(s)
            dt = D.is_datetime14(s, 60 if strict else 59)
            labels = {"cnpj_numeric"} if ok and not dt else set()
        else:
            continue
        if branch == "with_word":
            labels = {l for l in labels if word_near(
                line, a, b, "cnpj" if l == "cnpj_numeric" else l, strict, ctx)}
        if labels:
            out.append((labels, a))
    runs = IDENT.finditer(line) if strict else UPRUN.finditer(line)
    for m in runs:
        s = m.group()
        a = m.start()
        if strict:
            if len(s) != 14 or not UPRUN.fullmatch(s):
                continue
            if not (clean_before(line, a) and clean_after(line, m.end())):
                continue
            windows = [(s, a)]
        else:
            windows = [(s[i:i + 14], a + i) for i in range(len(s) - 13)]
        for w, wa in windows:
            if w.isdigit() or not D.cnpj_valid(w):
                continue
            if branch == "with_word" and not word_near(line, wa, wa + 14, "cnpj", strict, ctx):
                continue
            out.append(({"cnpj_alphanumeric"}, wa))
    return out


PH_LOOSE = re.compile(r"(?<!\d)(\+55[ -]?)?(\(\d{2}\)|\d{2})[ -]?(\d{4,5})[ -]?(\d{4})(?!\d)")
PH_STRICT = re.compile(r"(\+55 \(\d{2}\) |\+55 \d{2} |\(\d{2}\) |\d{2} )(\d{4,5})-(\d{4})(?!\d)")


def phone_hits(line, strict):
    out = []
    if strict:
        for m in PH_STRICT.finditer(line):
            if not clean_before(line, m.start()) or (m.start() > 0 and line[m.start() - 1] in "+("):
                continue
            if m.start() > 0 and line[m.start() - 1].isdigit():
                continue
            ddd = re.sub(r"\D", "", m.group(1))[-2:]
            num = m.group(2) + m.group(3)
            if not clean_after(line, m.end()):
                continue
            if D.phone_ok(ddd, num) and not D.all_equal(num):
                out.append(({"phone"}, m.start()))
    else:
        for m in PH_LOOSE.finditer(line):
            text = m.group()
            if not any(c in text for c in "( -+"):
                continue
            ddd = re.sub(r"\D", "", m.group(2))
            num = m.group(3) + m.group(4)
            if D.phone_ok(ddd, num):
                out.append(({"phone"}, m.start()))
    return out


# ---------------------------------------------------------------- e-mail, home

EM_LOOSE = re.compile("[A-Za-z0-9._%+-]+" + AT + "([A-Za-z0-9-]+(?:\\.[A-Za-z0-9-]+)*)")
EM_STRICT = re.compile("(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+" + AT
                       + "([A-Za-z0-9-]+(?:\\.[A-Za-z0-9-]+)+)(?![A-Za-z0-9-])")


def reserved(dom):
    d = dom.lower().rstrip(".")
    labels = d.split(".")
    if labels[-1] in ("test", "example", "invalid", "localhost"):
        return True
    for base in T.RESERVED_BASES:
        if d == base or d.endswith("." + base):
            return True
    return False


def email_hits(line, strict):
    out = []
    rx = EM_STRICT if strict else EM_LOOSE
    for m in rx.finditer(line):
        dom = m.group(1)
        if strict and not re.fullmatch("[a-z]{2,}", dom.rsplit(".", 1)[-1]):
            continue
        if not reserved(dom):
            out.append(({"email"}, m.start()))
    return out


_U = "us" + "ers"
_H = "ho" + "me"
HOME_LOOSE = re.compile("(?i)(/" + _U + "/|/" + _H + "/|" + _U + "\\\\)([^/\\\\\\s\"'`]*)")
HOME_STRICT = re.compile("(?<![A-Za-z0-9_.~-])(/" + "Us" + "ers/|/" + _H + "/|[A-Za-z]:\\\\" + "Us" + "ers\\\\)([A-Za-z0-9._-]+)")


def home_hits(line, strict):
    out = []
    rx = HOME_STRICT if strict else HOME_LOOSE
    for m in rx.finditer(line):
        root, name = m.group(1), m.group(2)
        if strict:
            end = m.end()
            if end < len(line) and line[end] not in "/\\ \t\"'`:,;)":
                continue
        if name.startswith("<") or name.startswith("$"):
            continue
        if root.lower().startswith("/" + _U) and name == V.SHARED:
            continue
        if root.lower().startswith("/" + _H) and name in V.CONTAINER:
            continue
        out.append(({"home_path"}, m.start()))
    return out


# ---------------------------------------------------------------- terms

def parse_terms(text):
    subs, whole = [], []
    for raw in text.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("word:"):
            whole.append(fold(raw[5:]))
        else:
            subs.append(fold(raw))
    return subs, whole


def term_hits(line, terms, strict):
    if not terms:
        return []
    subs, whole = terms
    fl = fold(line)
    out = []
    for t in subs:
        i = fl.find(t)
        if i >= 0:
            out.append(({"private_term"}, i))
    for t in whole:
        for m in re.finditer(re.escape(t), fl):
            if _word_ok(fl, m.start(), m.end(), strict):
                out.append(({"private_term"}, m.start()))
    return out


# ---------------------------------------------------------------- lines

def line_hits(line, ctx, branch, strict, terms):
    hits = []
    if (PK_STRICT if strict else PK_LOOSE).search(line):
        hits.append({"private_key"})
    for _ in token_spans(line, strict):
        hits.append({"token"})
    if password_hit(line, ctx, strict):
        hits.append({"password_assignment"})
    if url_hit(line, strict):
        hits.append({"url_credentials"})
    for labels, _ in formatted_hits(line, strict):
        hits.append(labels)
    for labels, _ in bare_hits(line, ctx, branch, strict):
        hits.append(labels)
    for labels, _ in phone_hits(line, strict):
        hits.append(labels)
    for labels, _ in email_hits(line, strict):
        hits.append(labels)
    for labels, _ in home_hits(line, strict):
        hits.append(labels)
    for labels, _ in term_hits(line, terms, strict):
        hits.append(labels)
    return hits


def env_file_hit(path):
    b = basename(path)
    if b in (".env.example", ".env.sample", ".env.template"):
        return False
    return b == ".env" or b.startswith(".env.")


MIB = 1 << 20


def review_strict(data):
    return len(data) >= 16 * MIB or b"\x00" in data[:8000]


def review_loose(data):
    if len(data) > MIB // 2 or b"\x00" in data[:8000]:
        return True
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False


TRAILER = re.compile("^(Signed-off-by|Co-authored-by): (.*)$")
TRAILER_LOOSE = re.compile("(?i)^\\s*(signed-off-by|co-authored-by)\\s*:\\s*(.*)$")


def identities_of(case):
    for f in case["files"]:
        if f["path"] == IDENTITIES:
            return [l for l in f["data"].decode("utf-8").split("\n") if l]
    return None


def scan(case, branch, strict):
    """Return (hits by location, review paths, problems)."""
    hits = {}
    problems = []

    def add(loc, labels):
        if loc in hits:
            problems.append("two hits on one location")
            hits[loc] = hits[loc] | frozenset(labels)
        else:
            hits[loc] = frozenset(labels)

    terms = parse_terms(case["terms"]) if case["terms"] else None
    review = set()
    for f in case["files"]:
        data = f["data"]
        path = f["path"]
        is_review = review_strict(data) if strict else review_loose(data)
        if is_review:
            review.add(path)
            continue
        text = data.decode("utf-8")
        lines = text.split("\n")
        ctx = Ctx(path, lines)
        for n, line in enumerate(lines, 1):
            for labels in line_hits(line, ctx, branch, strict, terms):
                add(("content", path, n), labels)
        pctx = Ctx(None)
        # A hit in a path must hold inside one folder or file name to be
        # strict: a reading may scan the names one by one.
        for part in (path.split("/") if strict else [path]):
            for labels in line_hits(part, pctx, branch, strict, terms):
                add(("path", path, None), labels)
        if env_file_hit(path):
            add(("path", path, None), {"env_file"})

    ids = identities_of(case)

    def known(ident):
        return ids is not None and ident in ids

    msg = case["message"]
    if msg is not None:
        lines = msg.split("\n")
        last_blank = max([i for i, l in enumerate(lines) if not l.strip() and i < len(lines) - 1] or [-1])
        for n, line in enumerate(lines, 1):
            for labels in line_hits(line, Ctx(None), branch, strict, terms):
                add(("message", None, n), labels)
            m = (TRAILER if strict else TRAILER_LOOSE).match(line)
            if m and (not strict or n - 1 > last_blank):
                if not known(m.group(2)):
                    add(("trailer", None, n), {"identity"})
    for place in ("author", "committer"):
        ident = case[place]
        if ident is not None:
            if not known(ident):
                add((place, None, None), {"identity"})
            if not strict and line_hits(ident, Ctx(None), branch, False, terms):
                problems.append("a value in an identity")
    tag = case["tag"]
    if tag is not None:
        if not known(tag["tagger"]):
            add(("tagger", None, None), {"identity"})
        if not strict and line_hits(tag["tagger"], Ctx(None), branch, False, terms):
            problems.append("a value in an identity")
        for n, line in enumerate(tag["message"].split("\n"), 1):
            for labels in line_hits(line, Ctx(None), branch, strict, terms):
                add(("tag_message", None, n), labels)
            if TRAILER_LOOSE.match(line):
                problems.append("a trailer in a tag message")
        if not strict and line_hits(tag["name"], Ctx(None), branch, False, terms):
            problems.append("a value in a tag name")
    if ids is not None and not strict:
        for ident in ids:
            if line_hits(ident, Ctx(None), branch, False, terms):
                problems.append("a value in the identities list")
    return hits, review, problems


CLOSED = True
