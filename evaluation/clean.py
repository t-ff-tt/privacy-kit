"""The clean generator (P1; PLAN.md, 2.12; the expectation of P1).

From a seed, the files that must not alarm, P1's 26 with their 288 traps and, after them,
P12's (FORMS), a trap a form that its rules must let pass, each trap with its place,
its line and its value, masked. Every trap passes by a line of PLAN.md, 2.2, so a hit on one
is a defect, not a rate. The ids get a wrong check digit by construction, and the ids of 11
digits never a valid DDD followed by 9; the noise is drawn until filler.quiet holds; no
context word is written, so every trap passes in both branches.
"""
import base64
import datetime
import random
import re
import string
import uuid

from evaluation import digits, filler
from evaluation.masked import MaskedValue
from evaluation.planted import draw, number

SEED = 2026
NOT_DDDS = tuple(f"{n}" for n in range(10, 100) if f"{n}" not in digits.DDDS)
CONTAINERS = ("/home/" + "ubuntu", "/home/" + "node", "/home/" + "vscode", "/home/" + "runner", "/Users/" + "Shared")
PLACEHOLDERS = ("/Users/" + "<user>", "/home/" + "$USER", "/home/" + "<user>", "/Users/" + "$USER")
T, DB = "`", "postgres:" + "//"
FORMS = (  # P12's re-freeze: a file's name, and its lines, each with its trap; <K> a password's key, <W> a word, <V> two words, the trap's value where it stands
    ("<W>.py", (("typed_default", 'def <W>(<K>: str, <W>: str = "<V>"):'), ("one_line_if", 'if <K>: <W> = "<V>"'), ("text_with_field", '<K> = f"<V>{<W>}"'), ("text_s_end", 'print("<K>: " + <W> + " <V>")'),
                ("own_name", 'ACCESS_TOKEN: Final = "access_token"'), ("own_name", 'CONF_REFRESH_TOKEN: Final = "refresh_token"'))),
    ("<W>.ts", (("destructured", 'const { <K>: <W> = "<V>" } = <W>;'), ("typed_default", 'function <W>(<K>: string, <W> = "<V>") {'), ("url_fields", "`" + DB + "%s:%s@localhost/<V>`"))),
    ("<W>.sql", (("filter", "SELECT <W> FROM <W> WHERE <K> = <W> AND <W> = '<V>';"),)), ("<W>.md", (("prose", "Use " + T + "<K>=" + T + " before " + T + "<V>" + T + "."),)),
    ("<W>.sh", (("command", "<K>=$(openssl rand -hex 32)  # <V>"), ("command", '<K>="$(vault read -field=<W> "<V>")"'), ("message", "<K>=${<W>:?<V>}"), ("command", "<K>=" + T + "kubectl get cm <V>" + T),
                ("text_s_end", 'read -rsp "<K>: " PW; echo "<V>"'))),
    ("<W>.tf", (("interpolation", '<K> = "${lookup(var.<W>, "<W>")}"  # <V>'),)), ("<W>.yaml", (("template", "<K>: {{<W> | default(omit) }}  # <V>"), ("url_fields", "<W>: " + DB + "${U:-<W>}:${P:-password}@db:5432/<V>"),
                                                                                                 ("digest", "image: docker:" + "//<W>:3.19@sha256:" + "0a" * 32 + "  # <V>"))),
    ("<W>.css", (("retina", ".<W> { background: url(<W>@2x.png) }  /* <V> */"), ("sk_name", ".sk-<W>-<W>-<W>-<W> { content: '<V>' }"))), (".gitignore", (("env_name", ".env"), ("env_name", ".env.local"))),
    ("<W>.asc", (("public_key", "-" * 5 + "BEGIN PGP PUBLIC KEY BLOCK" + "-" * 5),)), ("<W>.patch", (("decorator", "+@<W>.<W>"), ("decorator", "-@<W>.<W>"))),
    ("<W>.txt", (("like_meta", "BR.2026.12 <V>"), ("like_meta", "US.0378331005 <V>"), ("like_meta", "PT.500100144 <V>"), ("glued_55", "551 <V>"))),
    ("<W>.py", (("url_fields", '<W> = f"' + DB + '{user}:{password}@localhost/<V>"'),)),
)


def wrong(rng, right):
    return f"{(int(right) + rng.randint(1, 99)) % 100:02d}"


def noise(rng, kind):
    """A hash, a Git commit id, a UUID or base64, drawn until it keeps away from every rule."""
    make = {"hash": lambda: f"{rng.getrandbits(256):064x}", "git_sha": lambda: f"{rng.getrandbits(160):040x}",
            "uuid": lambda: str(uuid.UUID(int=rng.getrandbits(128), version=4)),
            "base64": lambda: base64.b64encode(rng.randbytes(64)).decode()}[kind]
    return MaskedValue(kind, draw(rng, make, filler.quiet))


def id11(rng):
    head = number(rng, 2)
    base = head + rng.choice("012345678" if head in digits.DDDS else string.digits) + number(rng, 6)
    return base + wrong(rng, digits.cpf_digits(base))


def id14(rng):
    def make():
        base = number(rng, 12)
        return base + wrong(rng, digits.cnpj_digits(base))
    return draw(rng, make, lambda found: not digits.is_datetime(found))


def timestamp(rng, valid):
    """14 digits of a date and time from 1970 to 2099, with a valid CNPJ check digit or a wrong one."""
    start, span = datetime.datetime(1970, 1, 1), (datetime.datetime(2099, 12, 31, 23, 59, 59) - datetime.datetime(1970, 1, 1))
    make = lambda: (start + datetime.timedelta(seconds=rng.randrange(int(span.total_seconds())))).strftime("%Y%m%d%H%M%S")
    return draw(rng, make, lambda found: digits.is_cnpj(found) is valid)


def alnum_base(rng):
    return draw(rng, lambda: "".join(rng.choice(string.ascii_uppercase + string.digits) for _ in range(12)),
                lambda found: any(char.isalpha() for char in found) and not any(found[at:at + 10].isdigit() for at in range(3)))


def alnum14(rng, n):
    """14 capitals and digits: a wrong check digit, two letters at the end, or a lowercase letter;
    never a run of 10 digits, which a letter would touch (doubt 3)."""
    def make():
        base = alnum_base(rng)
        if n % 3 == 0:
            return base + wrong(rng, digits.cnpj_digits(base))
        if n % 3 == 1:
            return base + rng.choice(string.ascii_uppercase) + rng.choice(string.ascii_uppercase)
        at = rng.choice([at for at, char in enumerate(base) if char.isalpha()])
        return base[:at] + base[at].lower() + base[at + 1:] + digits.cnpj_digits(base)
    return draw(rng, make, lambda found: not any(found[at:at + 10].isdigit() for at in range(5)))


def date(rng):
    return (datetime.date(1990, 1, 1) + datetime.timedelta(days=rng.randrange(15000))).isoformat()


def py_marker(rng, n):
    name = filler.word(rng).upper()
    return ("changeme", "change-me", "x" * 8, "*" * 8, "your-password-here", "a" * 8, f'os.environ["{name}"]',
            f'os.getenv("{name}")', f"{filler.word(rng)}_{filler.word(rng)}", filler.word(rng, (3, 3)))[n % 10]


def yaml_marker(rng, n):
    name = filler.word(rng).upper()
    return ("changeme", "change-me", "${" + name + "}", "$" + name, "<password>", "*" * 8)[n % 6]


def reserved_email(rng, n):
    domain = ("example.com", "example.net", "example.org", f"{filler.word(rng)}.example.com", f"{filler.word(rng)}.test",
              f"{filler.word(rng)}.example", f"{filler.word(rng)}.invalid", f"{filler.word(rng)}.localhost")[n % 8]
    return f"{filler.word(rng)}.{filler.word(rng)}@{domain}"


def equal_digits(rng, n):
    d = rng.choice(string.digits)
    return (f"{d * 3}.{d * 3}.{d * 3}-{d * 2}", d * 11, f"{d * 2}.{d * 3}.{d * 3}/{d * 4}-{d * 2}", d * 14,
            "(" + "9" * 2 + ") " + "9" * 5 + "-" + "9" * 4, "(" + "2" * 2 + ") " + "2" * 4 + "-" + "2" * 4)[n % 6]


def wrong_check_digit(rng, n):
    if n % 3 == 0:
        base = draw(rng, lambda: number(rng, 9), lambda found: not digits.equal(found))
        found = base + wrong(rng, digits.cpf_digits(base))
        return f"{found[:3]}.{found[3:6]}.{found[6:9]}-{found[9:]}"
    base = number(rng, 12) if n % 3 == 1 else alnum_base(rng)
    found = base + wrong(rng, digits.cnpj_digits(base))
    return f"{found[:2]}.{found[2:5]}.{found[5:8]}/{found[8:12]}-{found[12:]}"


def invalid_phone(rng, n):
    """A formatted phone that fails: a DDD outside the 67, or a first digit outside the rule."""
    ddd = rng.choice(NOT_DDDS) if n % 3 == 0 else rng.choice(digits.DDDS)
    line = number(rng, 9, digits.FIRST_OF_NINE) if n % 3 == 0 else number(rng, 8, "01789") if n % 3 == 1 else number(rng, 9, "012345")
    return f"({ddd}) {line[:-4]}-{line[-4:]}"


def landline(rng):
    return rng.choice(digits.DDDS) + number(rng, 8, "2345")


class File:
    """A clean file as it is written: its lines, and each trap's line and value."""

    def __init__(self, path, path_trap=None):
        self.path, self.lines, self.traps = path, [], []
        if path_trap:
            self.traps.append({"trap": path_trap[0], "place": "path", "line": None, "value": MaskedValue(path_trap[0], path_trap[1])})

    def add(self, text, *traps):
        self.lines.append(text)
        for trap, value in traps:
            self.traps.append({"trap": trap, "place": "content", "line": len(self.lines), "value": MaskedValue(trap, value)})

    def done(self):
        data = ("\n".join(self.lines) + "\n").encode()
        return {"path": MaskedValue("path", self.path), "data": MaskedValue("data", data), "traps": self.traps}


def files(seed=SEED):
    rng, built, w = random.Random(f"{seed}:clean"), [], filler.word
    for n in range(6):
        f = File(f"{w(rng)}/{w(rng)}.py")
        f.add(f"# {filler.sentence(rng)}")
        for trap, make in (("id11", id11), ("uuid", None), ("id14", id14), ("date", date), ("uuid", None), ("id11", id11)):
            value = noise(rng, "uuid").reveal() if make is None else make(rng)
            f.add(f'{w(rng)} = "{value}"', (trap, value))
            f.add(f'{w(rng)} = "{w(rng)}"')
        for k in (2 * n, 2 * n + 1):
            marker, key = py_marker(rng, k), digits.KEYS[k % 10]
            f.add(f"{key} = {marker}" if k % 10 in (6, 7, 8) else f'{key} = "{marker}"', ("marker", marker))
        built.append(f.done())
    for n in range(4):
        f = File(f"{w(rng)}/{w(rng)}.yaml")
        for k in (2 * n, 2 * n + 1):
            f.add(f"{w(rng)}: {CONTAINERS[k % 5]}/{w(rng)}", ("container_home", CONTAINERS[k % 5]))
        f.add(f"{w(rng)}: {PLACEHOLDERS[n % 4]}/{w(rng)}", ("home_placeholder", PLACEHOLDERS[n % 4]))
        address = reserved_email(rng, n)
        f.add(f"{w(rng)}: {address}", ("reserved_email", address))
        for k in (2 * n, 2 * n + 1):
            marker = yaml_marker(rng, k)
            f.add(f"{digits.KEYS[(k + 3) % 10]}: {marker}", ("marker", marker))
        built.append(f.done())
    for _ in range(2):
        f = File(f"{w(rng)}.lock")
        for _ in range(25):
            digest = noise(rng, "hash").reveal()
            for text in ("[[package]]", f'name = "{w(rng)}"', f'version = "{rng.randint(0, 9)}.{rng.randint(0, 20)}.{rng.randint(0, 9)}"'):
                f.add(text)
            f.add(f'hash = "sha256:{digest}"', ("hash", digest))
            f.add("")
        built.append(f.done())
    for _ in range(2):
        f = File(f"{w(rng)}-lock.json")
        f.add("{")
        f.add('  "packages": {')
        for k in range(8):
            name, version, blob = w(rng), f"{rng.randint(0, 9)}.{rng.randint(0, 20)}.{rng.randint(0, 9)}", noise(rng, "base64").reveal()
            f.add(f'    "{name}": {{"version": "{version}", "resolved": "https://registry.example.org/{name}/-/{name}-{version}.tgz", '
                  f'"integrity": "sha512-{blob}"}}' + ("," if k < 7 else ""), ("base64", blob))
        f.add("  }")
        f.add("}")
        built.append(f.done())
    for n in range(3):
        f = File(f"{w(rng)}/{w(rng)}.csv")
        f.add(",".join(w(rng) for _ in range(10)))
        for row in range(6):
            cells = (id11(rng), id14(rng), timestamp(rng, row % 3 == 0), alnum14(rng, 6 * n + row), noise(rng, "uuid").reveal())
            names = ("id11", "id14", "timestamp14_valid" if row % 3 == 0 else "timestamp14", "alnum14", "uuid")
            f.add(",".join(part for cell in cells for part in (w(rng), cell)), *zip(names, cells))
        built.append(f.done())
    for n in range(3):
        f = File(f"{w(rng)}/CHANGELOG.md")
        f.add(f"# {filler.sentence(rng, (2, 3)).capitalize()}")
        for _ in range(2):
            day = date(rng)
            f.add(f"## {day}", ("date", day))
            for _ in range(2):
                sha = noise(rng, "git_sha").reveal()
                f.add(f"- {filler.sentence(rng)} {sha}", ("git_sha", sha))
        for trap, make in (("equal_digits", equal_digits), ("wrong_check_digit", wrong_check_digit), ("invalid_phone", invalid_phone)):
            for k in (2 * n, 2 * n + 1):
                value = make(rng, k)
                f.add(f"- {filler.sentence(rng)} {value}", (trap, value))
        for trap, value in (("bare10", landline(rng)), ("reserved_email", reserved_email(rng, 4 + n)),
                            ("home_placeholder", PLACEHOLDERS[(4 + n) % 4])):
            f.add(f"- {filler.sentence(rng)} {value}" + (f"/{w(rng)}" if trap == "home_placeholder" else ""), (trap, value))
        built.append(f.done())
    for name in (".env.example", ".env.sample", ".env.template"):
        f = File(name, ("env_example", name))
        for _ in range(3):
            f.add(f"{w(rng).upper()}={w(rng)}")
        built.append(f.done())
    for valid in (True, False):
        stamp = timestamp(rng, valid)
        f = File(f"migrations/{stamp}.sql", ("timestamp14_valid" if valid else "timestamp14", stamp))
        f.add(f"-- {filler.sentence(rng)}")
        built.append(f.done())
    f = File(f"{w(rng)}.log")
    for k in range(10):
        stamp = timestamp(rng, k % 2 == 0)
        f.add(f"{stamp} {filler.sentence(rng)}", ("timestamp14_valid" if k % 2 == 0 else "timestamp14", stamp))
    built.append(f.done())
    for name, lines in FORMS:
        f = File(re.sub("<W>", lambda _: w(rng), name))
        for trap, text in lines:
            value = f"{w(rng, (3, 3))} {w(rng, (3, 3))}"
            marks = {"K": lambda: rng.choice(digits.KEYS[:8]), "W": lambda: w(rng), "V": lambda value=value: value}
            line = re.sub("<([KWV])>", lambda m, marks=marks: marks[m.group(1)](), text)
            f.add(line, (trap, value if "<V>" in text else line))
        built.append(f.done())
    retina = f"{w(rng)}@" + "2x.png"  # and one in a file's name
    f = File(f"{w(rng)}/{retina}", ("retina", retina))
    f.add(filler.sentence(rng))
    return [*built, f.done()]
