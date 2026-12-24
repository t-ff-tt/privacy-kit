"""The planted generator (P1; PLAN.md, 2.12 and 4.1; the expectation of P1).

Its cases, P1's and P4's 191 and, after them, P12's, one a form that its rules gain (SHAPES), are in the blind reserve's interface, so that one runner serves both sets: cases()
gives the ids, build(id, seed) the case, with the reserve's keys and one more, "values",
the planted values. Every field that can hold a value is a masked value, and the expected
result names a file by its index, so it holds none. Each case draws from its own generator,
seeded by the seed and its id. The check digits are digits.py's, never the kit's, and every
value keeps away from the edges that the doubts of PLAN.md, 4.4 leave open.
"""
import base64
import random
import re
import string
from collections import Counter
from dataclasses import dataclass

from evaluation import digits, filler
from evaluation.masked import MaskedValue

SEED = 2026
DASHES = "-" * 5
HEADERS = ("RSA PRIVATE KEY", "PRIVATE KEY", "EC PRIVATE KEY", "OPENSSH PRIVATE KEY", "PGP PRIVATE KEY BLOCK")
LETTERS_AND_DIGITS, CAPITALS_AND_DIGITS = string.ascii_letters + string.digits, string.ascii_uppercase + string.digits
KEYS = digits.KEYS
C, P, M, T, N = "content", "path", "message", "tag_message", (None,)
TABLE = (  # rule, place, kind, and one variant per case
    ("private_key", C, "json", HEADERS), ("private_key", C, "yaml", HEADERS),
    ("private_key", C, "pem", tuple(("lines", header) for header in HEADERS)),  # P4's re-freeze, by doubt 9 (decision 53)
    ("private_key", C, "json", (("service_account", "PRIVATE KEY"),)),
    ("token", C, "py", ("ghp_", "github_pat_", "sk-proj-", "ASIA", "pat-na1-")), ("token", C, "yaml", ("gho_", "sk-ant-", "AKIA")),
    ("token", C, "md", ("ghu_", "sk-", "xoxp-")), ("token", C, "json", ("ghs_", "xoxb-")), ("token", C, "min.js", ("ghr_",)),
    ("token", M, "-", ("xapp-", "pat-eu1-")),
    ("password_assignment", C, "py", KEYS[0:3]), ("password_assignment", C, "yaml", KEYS[3:5]),
    ("password_assignment", C, "yml", KEYS[5:6]), ("password_assignment", C, "toml", KEYS[6:8]),
    ("password_assignment", C, "ini", KEYS[8:10]), ("password_assignment", C, "properties", KEYS[0:1]),
    ("password_assignment", C, "conf", KEYS[1:2]),
    ("url_credentials", C, "py", N * 3), ("url_credentials", C, "yaml", N * 3), ("url_credentials", C, "md", N * 2),
    ("url_credentials", C, "json", N * 2), ("url_credentials", M, "-", N * 2),
    ("env_file", P, "-", tuple((name, folder) for name in (".env", ".env.local", ".env.production", ".env.development",
                                                            ".env.staging") for folder in (False, True))),
    ("cpf", C, "py", N * 2), ("cpf", C, "yaml", N), ("cpf", C, "md", (None, None, "near")), ("cpf", C, "csv", N * 2),
    ("cpf", C, "json", N * 2), ("cpf", C, "min.js", N), ("cpf", M, "-", N), ("cpf", T, "-", N),
    ("bare_11_digits", C, "md", (("cpf", "cpf"), ("cpf", "cpf"), ("cpf", None), ("phone", "tel"), ("phone", "celular"),
                                 ("phone", None), ("both", "cpf"), ("both", "whatsapp"), ("both", None))),
    ("bare_11_digits", C, "csv", (("cpf", "cpf"), ("phone", "fone"))), ("bare_11_digits", C, "py", (("cpf", None),)),
    ("bare_11_digits", C, "json", (("both", None),)), ("bare_11_digits", P, "-", (("cpf", None),)),
    ("bare_11_digits", M, "-", (("phone", None),)),
    ("cnpj_numeric", C, "py", (("formatted", None),) * 2 + (("bare", None),)),
    ("cnpj_numeric", C, "md", (("formatted", None),) * 2 + (("bare", "cnpj"),) * 2 + (("bare", None),) * 2),
    ("cnpj_numeric", C, "csv", (("formatted", None), ("bare", "cnpj"))), ("cnpj_numeric", C, "json", (("formatted", None),)),
    ("cnpj_numeric", M, "-", (("formatted", None),)), ("cnpj_numeric", T, "-", (("formatted", None),)),
    ("cnpj_alphanumeric", C, "py", (("formatted", None),) * 2),
    ("cnpj_alphanumeric", C, "md", (("formatted", None),) * 2 + (("bare", "cnpj"),) * 2 + (("bare", None),) * 2),
    ("cnpj_alphanumeric", C, "json", (("formatted", None),)), ("cnpj_alphanumeric", C, "csv", (("bare", "cnpj"),)),
    ("cnpj_alphanumeric", C, "yaml", (("bare", None),)), ("cnpj_alphanumeric", M, "-", (("formatted", None),)),
    ("phone", C, "md", (0, 1, 2, 3, ("ddd", "19"), ("ddd", "21"), ("first", "6"))), ("phone", C, "py", (0, 2)),
    ("phone", C, "csv", (1, 3)), ("phone", C, "json", (0, 1)), ("phone", M, "-", (2, 3)),
    ("email", C, "py", (None, None, None, "test.br")), ("email", C, "md", (None, None, None, "example.com.br")),
    ("email", C, "csv", N * 2), ("email", C, "json", N * 2), ("email", M, "-", N * 2), ("email", P, "-", N),
    ("home_path", C, "py", ("/Users", "/Users", "/home")), ("home_path", C, "md", ("/Users", "/home", "windows", "windows")),
    ("home_path", C, "yaml", ("/home", "/home", "node", "windows", "windows")), ("home_path", M, "-", ("/Users",)),
    ("identity", "author", "-", N * 3), ("identity", "committer", "-", N * 3), ("identity", "tagger", "-", N * 2),
    ("identity", "trailer", "-", ("Signed-off-by", "Signed-off-by", "Co-authored-by", "Co-authored-by")),
    ("private_term", C, "md", N * 2), ("private_term", C, "py", N * 2), ("private_term", C, "yaml", N),
    ("private_term", M, "-", N * 3), ("private_term", P, "-", N * 3),
    ("review", C, "bin", ("binary",) * 3), ("review", C, "txt", ("big",) * 2),
)


@dataclass(frozen=True)
class Shape:
    """A line as it is written, for a form that the table's own kinds do not write (P12's re-freeze): each mark in it is drawn, <K> a password's key, <S> a
    URL's scheme, <W> a word, <V> the value, of its rule's kind; never a tuple, which a phone's near miss is."""
    line: str
    kind: object = None


SIGNS = {"link": "%" + "40", "json": "\\u" + "0040"}  # an address's sign written with an escape (decision 166)
ESCAPES = ("\\n", "\\t", "\\r", "\\r\\n", "%20")
AFTER = tuple('{"<W>": "<W>' + escape + '<V>"}' for escape in ESCAPES)
WIDE = {"digits": "{a}{n}@{b}.com.br", "capitals": "{A}.{b}@{c}.com", "plus": "{a}+{b}@{c}.com", "hyphen": "{a}-{b}@{c}.org", "underscore": "{a}_{b}@{c}.com",  # a class of character each
        "percent": "{a}%{b}@{c}.net.br", "domain's hyphen": "{a}@{b}-{c}.com.br", "domain's digits": "{a}@{b}{n}.com"}
U = "<S>://<W>:<V>@"


def drawn(*lines):
    return tuple(Shape(text, "drawn") for text in lines)


SHAPES = (
    ("password_assignment", C, "py", drawn('<K>: str = "<V>"', '<K>: Optional[Union[str, bytes]] = "<V>"', '<K> = b"<V>"', '<K> = ("<V>")', '<K> = """<V>"""', '<K> = "ab\\"<V>"',
                                           '<W>(<K>=<W>,<K>="<V>")', 'if not <K>: <K> = "<V>"')),
    ("password_assignment", C, "ts", drawn('const <K>: string = "<V>";', "  <K>?: string | null = '<V>';", "const <K> = `<V>`;", 'if (!<W>) { const <K>: string = "<V>"; }')),
    ("password_assignment", C, "rs", drawn("let <K>: &'static str = \"<V>\";", 'let <K> = r#"<V>"#;', 'let <K> = String::from("<V>");')),
    ("password_assignment", C, "go", drawn('\t<K>       string = "<V>"', '\t<K> := []byte("<V>")')), ("password_assignment", C, "kt", drawn('val <K> : String = "<V>"')),
    ("password_assignment", C, "sql", drawn("  <K> VARCHAR2(30) := '<V>';", "SET @<K> = N'<V>';")), ("password_assignment", C, "cs", drawn('public string <K> { get; set; } = "<V>";', '<K> = @"<V>";')),
    ("password_assignment", C, "c", drawn('char <K>[32] = "<V>";')), ("password_assignment", C, "sh", drawn("<K>=$'<V>'")),
    ("password_assignment", C, "ipynb", drawn('  "<K> = \\"<V>\\"\\n",')), ("password_assignment", C, "json", drawn('{"<W>": "{\\"<K>\\": \\"<V>\\"}"}')),
    ("url_credentials", C, "py", drawn(U + "{host}/<W>", U + "/<W>?host=/<W>", U + '" + <W>')), ("url_credentials", C, "yaml", drawn("<W>: " + U + "${DB_HOST}:5432/<W>")),
    ("url_credentials", C, "sh", drawn("<W> " + U + "$(hostname)/<W>")), ("url_credentials", C, "go", drawn(U + "%s:%d/<W>")),
    ("email", C, "csv", (Shape("<W>,https://<W>.com.br,<V>"), Shape("<W>;https://<W>.com.br;<V>"), Shape("<W>|https://<W>.com.br|<V>"))),
    ("email", C, "md", (Shape("<W> https://<W>.com.br/?email=<V>&<W>=1", "link"),)), ("email", C, "json", (Shape('  "<W>": "<V>",', "json"),)),
    ("email", C, "txt", tuple(Shape("<W> <V> <W>", kind) for kind in WIDE)),
    ("token", C, "py", (Shape('<W> = "<V>"', "app"),)), ("token", C, "json", tuple(Shape(text, "ghp_") for text in AFTER)),
    ("home_path", C, "json", tuple(Shape(text, "/Users") for text in AFTER)), ("home_path", C, "md", (Shape("<W> <V>", "windows n"),)),
    ("cpf", C, "json", (Shape(AFTER[0]),)), ("bare_11_digits", C, "json", (Shape(AFTER[1], ("cpf", None)),)), ("phone", C, "json", (Shape(AFTER[2], 0),)),
    ("cnpj_numeric", C, "json", (Shape(AFTER[3], ("formatted", None)),)), ("cnpj_alphanumeric", C, "json", (Shape(AFTER[4], ("formatted", None)),)),
    ("meta_user_id", C, "json", (Shape('  "user_id": "<V>",'), Shape('  "parent_user_id": "<V>",', "parent"))), ("meta_user_id", C, "csv", (Shape("<W>,<V>,<W>"),)),
    ("meta_user_id", P, "-", (Shape("<W>/<V>.txt"),)),
)
TABLE += SHAPES
NEAR = ("near", "test.br", "example.com.br", "node")


def index():
    """Each case's id, with its rule, place, kind and variant, in the table's order."""
    found, count = {}, Counter()
    for rule, place, kind, variants in TABLE:
        for variant in variants:
            count[rule] += 1
            found[f"{rule}-{count[rule]:02d}"] = (rule, place, kind, variant)
    return found


INDEX = index()


def cases():
    return list(INDEX)


def number(rng, size, first="0123456789"):
    return rng.choice(first) + "".join(rng.choice(string.digits) for _ in range(size - 1))


def draw(rng, make, keeps):
    while not keeps(value := make()):
        pass
    return value


def token(rng, prefix):
    """A token as its vendor issues it, after its prefix, drawn until it keeps away (doubts 3 and 7)."""
    body = lambda alphabet, size: "".join(rng.choice(alphabet) for _ in range(size))
    shapes = {"github_pat_": lambda: body(LETTERS_AND_DIGITS, 22) + "_" + body(LETTERS_AND_DIGITS, 59),
              "sk-ant-": lambda: "api03-" + body(LETTERS_AND_DIGITS + "-_", 93) + "AA",
              "sk-proj-": lambda: body(LETTERS_AND_DIGITS + "-_", 156), "sk-": lambda: body(LETTERS_AND_DIGITS, 48),
              "AKIA": lambda: body(CAPITALS_AND_DIGITS, 16), "ASIA": lambda: body(CAPITALS_AND_DIGITS, 16),
              "xoxb-": lambda: f"{number(rng, 12)}-{number(rng, 13)}-{body(LETTERS_AND_DIGITS, 24)}",
              "xoxp-": lambda: f"{number(rng, 12)}-{number(rng, 12)}-{number(rng, 13)}-{body('0123456789abcdef', 32)}",
              "xapp-": lambda: f"1-{body(string.ascii_uppercase, 11)}-{number(rng, 13)}-{body('0123456789abcdef', 64)}",
              "pat-na1-": lambda: "-".join(body("0123456789abcdef", size) for size in (8, 4, 4, 4, 12))}
    shapes["pat-eu1-"] = shapes["pat-na1-"]
    make = shapes.get(prefix, lambda: body(LETTERS_AND_DIGITS, 36))
    return MaskedValue("token", prefix + draw(rng, make, lambda found: filler.quiet(found) and digits.edge_free(prefix + found)))


def secret(rng):
    """A password as a generator draws it: 20 letters and digits, a small letter, a capital and a digit in its first eight."""
    kinds = (string.ascii_lowercase, string.ascii_uppercase, string.digits)
    return draw(rng, lambda: "".join(rng.choice(LETTERS_AND_DIGITS) for _ in range(20)),
                lambda found: filler.quiet(found) and all(any(char in kind for char in found[:8]) for kind in kinds))


def app_token(rng):
    """GitHub's stateless token (decision 155): `ghs_`, the app's id, `_` and a JWT, its header a real one, its claims and its signature drawn."""
    part = lambda data: base64.urlsafe_b64encode(data).decode().rstrip("=")
    return draw(rng, lambda: "ghs_" + number(rng, 7, "123456789") + "_" + ".".join((part(b'{"alg":"RS256","typ":"JWT"}'), part(b'{"iss":"' + number(rng, 7).encode() + b'"}'), part(rng.randbytes(256)))),
                lambda found: filler.quiet(found[4:]))


def meta_id(rng, parent):
    """Meta's id of a WhatsApp user, as its page's examples write it: a country, a period, `ENT.` for a parent's, and 20 digits (decision 164)."""
    return rng.choice(("BR", "US", "PT", "MX")) + (".ENT." if parent else ".") + number(rng, 20, "123456789")


def filled(shape, rng, value):
    """A shape's line with each of its marks drawn, and the value where it is marked."""
    drawn_ = {"K": lambda: rng.choice(KEYS[:8]), "S": lambda: rng.choice(("postgres", "mysql", "redis", "amqp")), "W": lambda: filler.word(rng), "V": lambda: value}
    return re.sub(r"<([KSWV])>", lambda mark: drawn_[mark.group(1)](), shape.line)


def cpf(rng, near=False):
    def make():
        if near:
            base = [rng.choice(string.digits)] * 8
            base.insert(rng.randrange(9), rng.choice(string.digits.replace(base[0], "")))
            return "".join(base)
        return number(rng, 9)
    base = draw(rng, make, lambda found: not digits.equal(found))
    return base + digits.cpf_digits(base)


def bare_11(rng, label):
    """11 bare digits whose labels are exactly the ones asked: cpf, phone or both."""
    def make():
        head = rng.choice(digits.DDDS) + "9" if label != "cpf" else number(rng, 2)
        third = "" if label != "cpf" else rng.choice("012345678" if head in digits.DDDS else string.digits)
        base = head + third + number(rng, 9 - len(head + third))
        right = digits.cpf_digits(base)
        return base + (right if label != "phone" else f"{(int(right) + rng.randint(1, 99)) % 100:02d}")
    return draw(rng, make, lambda found: not digits.equal(found))


def cnpj(rng, alphanumeric):
    """A CNPJ, numeric or with letters, never of equal digits nor with the date-and-time shape (doubt 4)."""
    def make():
        base = "".join(rng.choice(CAPITALS_AND_DIGITS if alphanumeric else string.digits) for _ in range(12))
        return base + digits.cnpj_digits(base)

    def keeps(found):
        if alphanumeric:
            return any(char.isalpha() for char in found) and re.search(r"[0-9]{10}", found) is None
        return not digits.equal(found) and not digits.is_datetime(found)
    return draw(rng, make, keeps)


def formatted_cnpj(value):
    return f"{value[:2]}.{value[2:5]}.{value[5:8]}/{value[8:12]}-{value[12:]}"


def phone(rng, form):
    ddd, first = (form[1], None) if isinstance(form, tuple) and form[0] == "ddd" else (None, None)
    first = form[1] if isinstance(form, tuple) and form[0] == "first" else first
    shape = 0 if isinstance(form, tuple) and form[0] == "ddd" else 1 if isinstance(form, tuple) else form
    size = 8 if shape == 1 else 9

    def make():
        return ddd or rng.choice(digits.DDDS), number(rng, size, first or (digits.FIRST_OF_EIGHT if size == 8 else digits.FIRST_OF_NINE))
    area, line = draw(rng, make, lambda found: digits.phone_valid(*found))
    head, tail = line[:-4], line[-4:]
    return (f"({area}) {head}-{tail}", f"({area}) {head}-{tail}", f"+55 {area} {head}-{tail}", f"{area} {head}-{tail}")[shape]


def email(rng, near=None):
    if near in WIDE:
        a, b, c = (filler.word(rng) for _ in range(3))
        return WIDE[near].format(a=a, b=b, c=c, A=a.capitalize(), n=rng.randint(10, 99))
    if near in SIGNS:
        return email(rng).replace("@", SIGNS[near])
    domain = {"test.br": f"{filler.word(rng)}.test.br", "example.com.br": "example.com.br"}.get(
        near, f"{filler.word(rng)}.{rng.choice(('com.br', 'com', 'org', 'net.br'))}")
    return f"{filler.word(rng)}.{filler.word(rng)}@{domain}"


def home_path(rng, style):
    user = "node" + filler.word(rng, (1, 1)) if style == "node" else filler.word(rng, (3, 3))
    if style == "windows n":  # a folder whose name starts as an escape does
        return "C:" + "\\" + "Users" + "\\" + "n" + user
    if style == "windows":
        return "C:" + "\\" + "Users" + "\\" + user.capitalize() + "\\" + filler.word(rng)
    return {"/Users": "/Users/", "/home": "/home/", "node": "/home/"}[style] + user + "/" + filler.word(rng)


def url(rng):
    scheme, port = rng.choice((("postgres", 5432), ("mysql", 3306), ("redis", 6379), ("amqp", 5672), ("https", 8443)))
    host = rng.choice((f"{filler.word(rng)}.example.com", f"{filler.word(rng)}.internal.test"))
    return f"{scheme}://{filler.word(rng)}:{filler.word(rng, (4, 5))}@{host}:{port}/{filler.word(rng)}"


def private_key(rng, header):
    """A private key as one line, its header, body and footer joined by \\n escapes (doubt 9)."""
    lines = draw(rng, lambda: base64.b64encode(rng.randbytes(rng.randint(150, 240))).decode(), filler.quiet)
    body = "\\n".join(lines[at:at + 64] for at in range(0, len(lines), 64))
    return f"{DASHES}BEGIN {header}{DASHES}\\n{body}\\n{DASHES}END {header}{DASHES}"


def key_lines(rng, header):
    """A private key over several lines, as a key file holds it; PGP's with its armor's blank line and checksum (P4)."""
    lines = draw(rng, lambda: base64.b64encode(rng.randbytes(rng.randint(150, 240))).decode(), filler.quiet)
    body = [lines[at:at + 64] for at in range(0, len(lines), 64)]
    if header.startswith("PGP"):
        body = [""] + body + ["=" + draw(rng, lambda: base64.b64encode(rng.randbytes(3)).decode(), filler.quiet)]
    return "\n".join([f"{DASHES}BEGIN {header}{DASHES}", *body, f"{DASHES}END {header}{DASHES}"])


def service_account(rng, key):
    """A Google service account's key file: the key on its fifth line, with \\n escapes, its header mid-line (P4)."""
    fields = (("type", "service_account"), ("project_id", f"{filler.word(rng)}-{filler.word(rng)}"),
              ("private_key_id", draw(rng, lambda: f"{rng.getrandbits(160):040x}", filler.quiet)), ("private_key", key))
    return "{\n" + ",\n".join(f'  "{name}": "{value}"' for name, value in fields) + "\n}\n", 5


def identity(rng):
    domain = rng.choice((f"{filler.word(rng)}.example.com", "example.org", f"{filler.word(rng)}.test", f"{filler.word(rng)}.example"))
    return f"{filler.name(rng)} <{filler.word(rng)}.{filler.word(rng)}@{domain}>"


def line(rng, kind, value, word=None, key=None):
    """The line of a file of this kind, or of a message, that holds the value, with the context word right before it;
    key, the password key, in place of a filler word."""
    key, lead = key or filler.word(rng), f"{word} " if word else ""
    return {"py": f'{key} = "{value}"', "yaml": f"{key}: {value}", "yml": f"{key}: {value}", "toml": f'{key} = "{value}"',
            "ini": f"{key} = {value}", "conf": f"{key} = {value}", "properties": f"{key}={value}",
            "json": f'  "{key}": "{value}",', "min.js": f'{key}="{value}"', "pem": value}.get(
        kind, f"{filler.sentence(rng)} {lead}{value} {filler.sentence(rng)}")


def text(rng, kind, planted):
    """A file's text of this kind, with the planted line among filler lines, and that line's number."""
    if kind == "min.js":
        parts = [f'{filler.word(rng)}="{filler.word(rng)}"' for _ in range(120)]
        parts.insert(rng.randrange(len(parts)), planted)
        return "var " + ",".join(parts) + ";\n", 1
    lines = [line(rng, kind, filler.word(rng)) if kind not in ("md", "txt", "pem") else filler.sentence(rng) for _ in range(rng.randint(3, 7))]
    head = {"md": [f"# {filler.sentence(rng, (2, 3)).capitalize()}"], "ini": [f"[{filler.word(rng)}]"], "json": ["{"]}.get(kind, [])
    at = rng.randint(0, len(lines))
    lines.insert(at, planted)
    if kind == "json":
        lines[-1] = lines[-1].removesuffix(",")
    return "\n".join(head + lines + (["}"] if kind == "json" else [])) + "\n", len(head) + at + 1


def csv(rng, value, header=None):
    columns, rows = rng.randint(3, 5), rng.randint(3, 6)
    at, row = rng.randrange(columns), rng.randrange(rows)
    table = [[filler.word(rng) for _ in range(columns)] for _ in range(rows + 1)]
    table[0][at] = header or table[0][at]
    table[row + 1][at] = value
    return "\n".join(",".join(cells) for cells in table) + "\n", row + 2


def message(rng, planted):
    body = [filler.sentence(rng) for _ in range(rng.randint(1, 3))]
    at = rng.randint(0, len(body))
    body.insert(at, planted)
    return f"{filler.sentence(rng, (2, 4)).capitalize()}\n\n" + "\n".join(body) + "\n", 3 + at


def value_of(rng, rule, variant):
    """The planted value, the types of its finding without the word, and the context word."""
    if rule == "bare_11_digits":
        label, word = variant
        return bare_11(rng, label), ["cpf", "phone"] if label == "both" else [label], word
    if rule in ("cnpj_numeric", "cnpj_alphanumeric"):
        found = cnpj(rng, rule == "cnpj_alphanumeric")
        return (formatted_cnpj(found) if variant[0] == "formatted" else found), [rule], variant[1]
    keyed = {"lines": lambda: key_lines(rng, variant[1]), "service_account": lambda: private_key(rng, variant[1]) + "\\n"}
    made = {"private_key": lambda: private_key(rng, variant) if isinstance(variant, str) else keyed[variant[0]](),
            "token": lambda: app_token(rng) if variant == "app" else token(rng, variant).reveal(), "meta_user_id": lambda: meta_id(rng, variant == "parent"),
            "password_assignment": lambda: secret(rng) if variant == "drawn" else filler.word(rng, (5, 6)), "url_credentials": lambda: secret(rng) if variant == "drawn" else url(rng),
            "env_file": lambda: variant[0], "cpf": lambda: (lambda v: f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}")(cpf(rng, variant == "near")),
            "phone": lambda: phone(rng, variant), "email": lambda: email(rng, variant), "home_path": lambda: home_path(rng, variant),
            "identity": lambda: identity(rng), "private_term": lambda: filler.term(rng)}
    return (made[rule](), [rule], None) if rule in made else (None, [], None)


def build(case_id, seed=SEED):
    """One case of the table, from its own generator; an unknown id raises KeyError."""
    rule, place, kind, variant = INDEX[case_id]
    shape, variant = (variant, variant.kind) if isinstance(variant, Shape) else (None, variant)
    rng = random.Random(f"{seed}:{case_id}")
    value, types, word = value_of(rng, rule, variant)
    case = {"message": None, "author": None, "committer": None, "tag": None, "terms": None}
    finding = {"types": types, "place": place, "file": None, "line": None}
    named = f"{filler.word(rng)}/{filler.word(rng)}"
    files = [(f"{named}.md", text(rng, "md", filler.sentence(rng))[0])]
    if rule == "review":
        block = ("\n".join(filler.sentence(rng) for _ in range(80)) + "\n").encode()
        at = rng.randrange(len(block))
        data = block[:at] + b"\0" + block[at:] if variant == "binary" else block * (16 * 1024 * 1024 // len(block) + 2)
        files = [(f"{named}.{kind}", data)]
    elif place == C and variant == ("service_account", "PRIVATE KEY"):
        data, at = service_account(rng, value)
        files = [(f"{named}.{kind}", data)]
        finding.update(file=0, line=at)
    elif place == C:
        planted = filled(shape, rng, value) if shape else line(rng, kind, value, word, key=variant if rule == "password_assignment" else None)
        data, at = csv(rng, value, word) if kind == "csv" and not shape else text(rng, kind, planted)
        files = [(f"{named}.{kind}", data)]
        finding.update(file=0, line=at)
    elif place == P:
        if rule == "env_file":
            path = (f"{filler.word(rng)}/" if variant[1] else "") + value
            content = "\n".join(f"{filler.word(rng).upper()}={filler.word(rng)}" for _ in range(3)) + "\n"
        else:
            path, content = f"{named}/{value}.{'md' if rule == 'private_term' else 'txt'}", text(rng, "md", filler.sentence(rng))[0]
            path = filled(shape, rng, value) if shape else path
        files = [(path, content)]
        finding.update(file=0)
    elif place == M:
        case["message"], at = message(rng, line(rng, "message", value, word))
        finding.update(line=at)
    allowed = draw(rng, lambda: [identity(rng), identity(rng)], lambda pair: value not in pair)
    if place == T or rule in ("identity", "private_term"):
        case.update(author=allowed[0], committer=allowed[1])
        if place == T:
            case["tag"] = {"name": f"v1.0.{rng.randint(1, 99)}", "tagger": allowed[0],
                           "message": f"{filler.sentence(rng)}\n{line(rng, 'message', value)}\n"}
            finding.update(line=2)
        if rule == "identity":
            listed = {"author": [allowed[1]], "committer": [allowed[0]], "tagger": allowed, "trailer": allowed}[place]
            case.update({"author": value} if place == "author" else {"committer": value} if place == "committer" else {})
            if place == "tagger":
                case["tag"] = {"name": f"v1.0.{rng.randint(1, 99)}", "tagger": value, "message": filler.sentence(rng) + "\n"}
            if place == "trailer":
                case["message"] = f"{filler.sentence(rng, (2, 4)).capitalize()}\n\n{filler.sentence(rng)}\n\n{variant}: {value}\n"
                finding.update(line=5)
        else:
            listed = allowed
        if rule == "private_term":
            terms = draw(rng, lambda: [value, filler.term(rng), filler.term(rng)], lambda found: len(set(found)) == 3)
            case["terms"] = "\n".join(terms) + "\n"
            case["message"] = case["message"] or f"{filler.sentence(rng, (2, 4)).capitalize()}\n\n{filler.sentence(rng)}\n"
        files.append((".privacy-kit/identities", "\n".join(dict.fromkeys(listed)) + "\n"))
    return masked(case_id, rule, variant, files, case, finding, word, value)


def masked(case_id, rule, variant, files, case, finding, word, value):
    """The case with every field that can hold a value in a masked value, and its expected result."""
    blocks = {"outcome": "block", "findings": [finding]}
    if rule == "review":
        without = with_word = {"outcome": "review", "files": [0]}
    elif rule in ("bare_11_digits", "cnpj_numeric", "cnpj_alphanumeric") and finding["types"] and (
            rule == "bare_11_digits" or variant[0] == "bare"):
        labels = [] if word is None else ["cpf"] if word == "cpf" else [rule] if word == "cnpj" else ["phone"]
        without = blocks
        with_word = {"outcome": "block", "findings": [dict(finding, types=labels)]} if labels else {"outcome": "pass"}
    else:
        without = with_word = blocks
    tag = case["tag"]
    return {"id": case_id, "rule": rule, "near_miss": variant in NEAR or isinstance(variant, tuple) and rule == "phone",
            "files": [{"path": MaskedValue("path", path), "data": MaskedValue("data", data if isinstance(data, bytes) else data.encode())}
                      for path, data in files],
            **{key: None if case[key] is None else MaskedValue(key, case[key]) for key in ("message", "author", "committer", "terms")},
            "tag": None if tag is None else {key: MaskedValue(f"tag_{key}", tag[key]) for key in ("name", "tagger", "message")},
            "expected": {"without_word": without, "with_word": with_word},
            "values": [] if value is None else [MaskedValue(rule, value)]}
