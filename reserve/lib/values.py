"""The values of 2.2, built at run time from the case's random source."""

from . import digits as D
from . import text as T

DIG = "0123456789"
UP = "".join(chr(c) for c in range(65, 91))
LOW = UP.lower()
HEX = DIG + "abcdef"
B64 = UP + LOW + DIG + "+/"

# Inner strings no random body may hold: other prefixes, context words,
# password keys, and the letters of an environment read.
INNER = (
    "gh" + "p_", "gh" + "o_", "gh" + "u_", "gh" + "s_", "gh" + "r_",
    "git" + "hub", "s" + "k-", "s" + "k_", "ak" + "ia", "as" + "ia",
    "xo" + "x", "xa" + "pp", "pa" + "t-", "pa" + "t_",
    "cp" + "f", "cn" + "pj", "te" + "l", "fo" + "ne", "ce" + "l",
    "za" + "p", "wh" + "ats", "ph" + "one", "mo" + "bile",
    "sen" + "ha", "pas" + "s", "pw" + "d", "to" + "ken", "sec" + "ret",
    "api" + "key", "api" + "_key", "env", "users", "home",
)


def rand(rng, alphabet, n):
    return "".join(rng.choice(alphabet) for _ in range(n))


def _upper_run(s):
    best = run = 0
    for c in s:
        if c.isdigit() or "A" <= c <= "Z":
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def body(rng, alphabet, n, upper_ok=False):
    """A random body with no digit run over 4, no run of 14 capitals and
    digits (unless asked), and none of the inner strings."""
    while True:
        b = rand(rng, alphabet, n)
        if D.max_digit_run(b) > 4:
            continue
        if not upper_ok and _upper_run(b) >= 14:
            continue
        low = b.lower()
        if any(x in low for x in INNER):
            continue
        return b


def no_cnpj_window(s):
    """True when no 14-character window of s is a valid CNPJ."""
    for i in range(len(s) - 13):
        w = s[i:i + 14]
        if D.cnpj_valid(w):
            return False
    return True


# ---- CPF ----

def cpf(rng, valid=True):
    while True:
        base = rand(rng, DIG, 9)
        if D.all_equal(base):
            continue
        s = base + D.cpf_check(base)
        if not valid:
            s = s[:10] + str((int(s[10]) + rng.randint(1, 9)) % 10)
        if D.all_equal(s):
            continue
        return s


def fmt_cpf(s):
    return "%s.%s.%s-%s" % (s[:3], s[3:6], s[6:9], s[9:])


def bare11(rng, labels):
    """11 digits whose labels are exactly the given set."""
    want = set(labels)
    while True:
        if "phone" in want:
            base = "%02d" % rng.choice(sorted(D.DDDS)) + "9" + rand(rng, DIG, 6)
        else:
            base = rand(rng, DIG, 9)
        if "cpf" in want:
            s = base + D.cpf_check(base)
        else:
            s = base + rand(rng, DIG, 2)
        if D.bare11_labels(s) == want and not D.all_equal(s):
            return s


# ---- CNPJ ----

def cnpj_num(rng, valid=True):
    while True:
        base = rand(rng, DIG, 12)
        s = base + D.cnpj_check(base)
        if not valid:
            s = s[:13] + str((int(s[13]) + rng.randint(1, 9)) % 10)
        if D.all_equal(s) or D.is_datetime14(s, 60):
            continue
        return s


def fmt_cnpj(s):
    return "%s.%s.%s/%s-%s" % (s[:2], s[2:5], s[5:8], s[8:12], s[12:])


def cnpj_datetime(rng, year=None, month=None, hour=None):
    """14 digits shaped like YYYYMMDDhhmmss whose last two digits are the
    CNPJ's check digits; the year, month or hour may be forced out of range."""
    while True:
        y = year if year is not None else rng.randint(1971, 2098)
        mo = month if month is not None else rng.randint(1, 12)
        d = rng.randint(1, 28)
        h = hour if hour is not None else rng.randint(0, 23)
        mi = rng.randint(0, 59)
        base = "%04d%02d%02d%02d%02d" % (y, mo, d, h, mi)
        s = base + D.cnpj_check(base)
        if int(s[12:]) > 59 or D.all_equal(s):
            continue
        return s


def cnpj_alnum(rng, valid=True):
    alphabet = UP + DIG
    while True:
        base = rand(rng, alphabet, 12)
        if sum(c.isalpha() for c in base) < 3:
            continue
        s = base + D.cnpj_check(base)
        if not valid:
            s = s[:13] + str((int(s[13]) + rng.randint(1, 9)) % 10)
        if D.max_digit_run(s) > 4:
            continue
        low = s.lower()
        if any(x in low for x in INNER):
            continue
        return s


def lower_one(rng, s):
    idx = [i for i, c in enumerate(s[:12]) if c.isalpha()]
    i = rng.choice(idx)
    return s[:i] + s[i].lower() + s[i + 1:]


# ---- phone ----

FORMS = ("paren", "plus", "plusparen", "space")


def fmt_phone(form, ddd, num):
    a, b = num[:-4], num[-4:]
    if form == "paren":
        return "(%s) %s-%s" % (ddd, a, b)
    if form == "plus":
        return "+55 %s %s-%s" % (ddd, a, b)
    if form == "plusparen":
        return "+55 (%s) %s-%s" % (ddd, a, b)
    return "%s %s-%s" % (ddd, a, b)


def phone_parts(rng, ddd_ok=True, first_ok=True, nine=None):
    if nine is None:
        nine = rng.randint(0, 1) == 1
    while True:
        ddd = "%02d" % (rng.choice(sorted(D.DDDS)) if ddd_ok else rng.choice(D.NOT_DDDS))
        if nine:
            first = rng.choice("6789" if first_ok else "012345")
            num = first + rand(rng, DIG, 8)
        else:
            first = rng.choice("23456" if first_ok else "01789")
            num = first + rand(rng, DIG, 7)
        if D.all_equal(num) or D.all_equal(ddd + num):
            continue
        return ddd, num


def phone(rng, form=None, ddd_ok=True, first_ok=True, nine=None):
    form = form or rng.choice(FORMS)
    ddd, num = phone_parts(rng, ddd_ok, first_ok, nine)
    return fmt_phone(form, ddd, num)


def landline10(rng):
    while True:
        ddd = "%02d" % rng.choice(sorted(D.DDDS))
        s = ddd + rng.choice("2345") + rand(rng, DIG, 7)
        if not D.all_equal(s):
            return s


# ---- e-mail ----

def email(rng):
    return T.address(rng, T.domain(rng))


def email_reserved(rng):
    return T.address(rng, T.reserved_domain(rng))


# ---- tokens ----

LETDIG = UP + LOW + DIG
WORDCH = LETDIG + "_-"


def _aws(rng, prefix):
    while True:
        s = prefix + body(rng, UP + DIG, 16, upper_ok=True)
        if no_cnpj_window(s):
            return s


def _uuid(rng):
    return "-".join(body(rng, HEX, n) for n in (8, 4, 4, 4, 12))


def token(rng, kind):
    """A token as long as its vendor issues it."""
    if kind in ("gh" + "p_", "gh" + "o_", "gh" + "u_", "gh" + "s_", "gh" + "r_"):
        return kind + body(rng, LETDIG, 36)
    if kind == "github_pat":
        return "git" + "hub_pat_" + body(rng, LETDIG, 22) + "_" + body(rng, LETDIG, 59)
    if kind == "ant":
        return "s" + "k-ant-api03-" + body(rng, WORDCH, 93) + "AA"
    if kind == "proj":
        return "s" + "k-proj-" + body(rng, WORDCH, 124)
    if kind in ("AK" + "IA", "AS" + "IA"):
        return _aws(rng, kind)
    if kind in ("xo" + "xb-", "xo" + "xp-"):
        return kind + _digits(rng, 12) + "-" + _digits(rng, 13) + "-" + body(rng, LETDIG, 24)
    if kind == "xa" + "pp-":
        return kind + "1-A" + body(rng, UP + DIG, 10) + "-" + _digits(rng, 13) + "-" + body(rng, HEX, 64)
    if kind == "hub":
        return "pa" + "t-na1-" + _uuid(rng)
    raise ValueError(kind)


def _digits(rng, n):
    while True:
        s = rand(rng, DIG, n)
        if s[0] != "0" and not D.all_equal(s):
            return s


TOKEN_KINDS = ("gh" + "p_", "gh" + "o_", "gh" + "u_", "gh" + "s_", "gh" + "r_",
               "github_pat", "ant", "proj", "AK" + "IA", "AS" + "IA",
               "xo" + "xb-", "xo" + "xp-", "xa" + "pp-", "hub")


def token_near(rng, kind):
    """One detail off the prefix, with the vendor's form of body."""
    if kind == "gh":
        return "gh" + "q_" + body(rng, LETDIG, 36)
    if kind == "gh_dash":
        return "gh" + "p-" + body(rng, LETDIG, 36)
    if kind == "github_pa":
        return "git" + "hub_pa_" + body(rng, LETDIG, 22) + "_" + body(rng, LETDIG, 59)
    if kind == "ant":
        return "a" + "k-ant-api03-" + body(rng, WORDCH, 93) + "AA"
    if kind == "proj":
        return "s" + "k_proj_" + body(rng, LETDIG + "_", 124)
    if kind == "aws_lower":
        while True:
            b = body(rng, UP + DIG, 16, upper_ok=True)
            i = rng.randint(4, 11)
            s = "AK" + "IA" + b[:i] + rng.choice(LOW.replace("x", "")) + b[i + 1:]
            if no_cnpj_window(s):
                return s
    if kind == "aws_prefix":
        return _aws(rng, "AK" + "IB")
    if kind == "slack":
        return "xo" + "xq-" + _digits(rng, 12) + "-" + _digits(rng, 13) + "-" + body(rng, LETDIG, 24)
    if kind == "slack_us":
        return "xo" + "xb_" + _digits(rng, 12) + "_" + _digits(rng, 13) + "_" + body(rng, LETDIG, 24)
    if kind == "hub":
        return "pa" + "k-na1-" + _uuid(rng)
    if kind == "hub_us":
        return "pa" + "t_na1_" + _uuid(rng)
    raise ValueError(kind)


def hexdigest(rng, n):
    return body(rng, HEX, n)


def base64_blob(rng, n=44):
    return body(rng, B64.replace("/", ""), n)


# ---- private keys ----

DASH = "-" * 5
PK = "PRIV" + "ATE"


def key_header(kind):
    if kind == "PGP":
        return "%sBEGIN PGP %s KEY BLOCK%s" % (DASH, PK, DASH)
    lead = (kind + " ") if kind else ""
    return "%sBEGIN %s%s KEY%s" % (DASH, lead, PK, DASH)


def key_footer(kind):
    if kind == "PGP":
        return "%sEND PGP %s KEY BLOCK%s" % (DASH, PK, DASH)
    lead = (kind + " ") if kind else ""
    return "%sEND %s%s KEY%s" % (DASH, lead, PK, DASH)


def pub_header(kind):
    if kind == "PGP":
        return "%sBEGIN PGP PUBLIC KEY BLOCK%s" % (DASH, DASH)
    if kind == "CERT":
        return "%sBEGIN CERTIFICATE%s" % (DASH, DASH)
    lead = (kind + " ") if kind else ""
    return "%sBEGIN %sPUBLIC KEY%s" % (DASH, lead, DASH)


def pub_footer(kind):
    return pub_header(kind).replace("BEGIN", "END")


def b64_lines(rng, n):
    return [body(rng, B64, 64) for _ in range(n)]


def key_one_line(rng, kind):
    """A private-key block on one line, its line breaks escaped as in JSON."""
    nl = "\\" + "n"
    parts = [key_header(kind)] + b64_lines(rng, rng.randint(2, 4)) + [key_footer(kind)]
    return nl.join(parts) + nl


def pub_one_line(rng, kind):
    nl = "\\" + "n"
    parts = [pub_header(kind)] + b64_lines(rng, rng.randint(2, 4)) + [pub_footer(kind)]
    return nl.join(parts) + nl


# ---- password assignment and URL ----

def secret_value(rng):
    """A literal of 10 or more characters: syllables, two digits and a mark."""
    while True:
        v = T.word(rng, 3, 4) + rand(rng, DIG, 2) + "!"
        if len(v) >= 10:
            return v


def markers():
    return ("change" + "me", "change" + "-me", "your-" + "pass" + "word-here",
            "your-" + "to" + "ken-here", "x" * 10, "*" * 10)


SCHEMES = ("postgres", "mysql", "redis", "https", "amqp", "mongodb")


def url_with(rng, user, pw):
    host = rng.choice(["db.", "cache.", "api.", ""]) + T.reserved_domain(rng)
    return "%s://%s:%s%s%s/%s" % (rng.choice(SCHEMES), user, pw, T.AT, host, T.word(rng))


def url_user_only(rng, user):
    host = rng.choice(["db.", "api."]) + T.reserved_domain(rng)
    return "%s://%s%s%s/%s" % (rng.choice(SCHEMES), user, T.AT, host, T.word(rng))


# ---- home paths ----

MAC = "/" + "Us" + "ers" + "/"
LINUX = "/" + "ho" + "me" + "/"
WIN = "C:" + "\\" + "Us" + "ers" + "\\"
SHARED = "Sha" + "red"
CONTAINER = ("ubu" + "ntu", "no" + "de", "vs" + "code", "run" + "ner")


def home_user(rng):
    while True:
        u = T.word(rng) if rng.randint(0, 1) else T.word(rng) + "." + T.word(rng)
        if u not in CONTAINER:
            return u


def home_path(rng, style, user=None):
    user = user or home_user(rng)
    if style == "mac":
        return MAC + user + "/" + T.word(rng) + "/" + T.word(rng)
    if style == "linux":
        return LINUX + user + "/" + T.word(rng)
    return WIN + user + "\\" + T.word(rng)


CLOSED = True
