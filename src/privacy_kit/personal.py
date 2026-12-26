"""The kit's rules of personal data (PLAN.md, 2.2, and its personal data's edges; decisions 10, 14 and 56): from P5.

Each rule is called with a text, its place ("path" or "content") and the file's path, as the secrets' rules are, and
returns its hits; a hit's span is the datum's own characters. The check digits are the kit's own, written apart from
the generators' (decision 14). The three rules with a bare form take the context word's branch: WORD_REQUIRED is the
one the kit ships, picked by P5's corpus measure and frozen before P9. Every pattern is written without a value it
looks for, and each left edge keeps a search linear.
"""
import bisect
import datetime
import re
import unicodedata

from privacy_kit.findings import Hit, Lines

WORD_REQUIRED = False  # the branch the corpus measure picked (docs/method/P5/corpus-measure.txt; decision 56)
DDDS = frozenset(str(n) for n in (*range(11, 20), 21, 22, 24, 27, 28, *range(31, 36), 37, 38, *range(41, 50), 51,
                                  *range(53, 56), *range(61, 70), 71, *range(73, 76), 77, 79, *range(81, 90), *range(91, 100)))
WEIGHTS = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)  # the CNPJ's second digit's; its first takes the last twelve
LEFT, RIGHT = r"(?<!\w)(?<!\d\.)", r"(?!\w)(?!\.\d)"  # no letter, digit or _ beside it, nor a decimal point with a digit beyond
ALONE = r"(?!\d)(?!\.\d)"  # after a CPF or a CNPJ with its punctuation: a letter or a _ beside it, as in a file's name, hides none, since its check digits are right
FORMATTED_CPF = re.compile(r"\d(?<!\d.)(?<!\d\..)\d\d\.\d{3}\.\d{3}-\d{2}" + ALONE)  # from its first character, and not from its edge, which every place would ask for
BARE_11 = re.compile(LEFT + r"\d{11}" + RIGHT)
FORMATTED_CNPJ = re.compile(r"[0-9A-Z](?<![0-9A-Z].)(?<!\d\..)[0-9A-Z]\.[0-9A-Z]{3}\.[0-9A-Z]{3}/[0-9A-Z]{4}-\d{2}" + ALONE)  # a capital before it may be the number's own
BARE_14 = re.compile(LEFT + r"[0-9A-Z]{12}\d{2}" + RIGHT)
PHONE = re.compile(LEFT + r"(?:\+55[ -]?(?:\((?P<a>\d\d)\) ?|(?P<b>\d\d)[ -]?)|\((?P<c>\d\d)\) ?|(?P<d>\d\d)[ -])"
                   r"(?P<number>(?:[6-9] ?\d{4}|[2-6]\d{3})[ -]?\d{4})" + RIGHT)
GLUED = re.compile(LEFT + r"(?<!\+)55(?P<ddd>\d\d)(?P<number>9\d{8}|[2-6]\d{7})" + RIGHT)
DOMAIN = r"(?P<domain>(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,})(?![\w-])"
EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@" + DOMAIN)
SIGN = r"(?:%40|\\{1,2}u0040|&#64;)"  # an at sign written with an escape: a link's, JSON's, once or twice, or HTML's (decision 166)
ESCAPED = re.compile(r"(?:(?<=\\)(?:[abfnrtv]|x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4})|(?<=%)(?!2[Bb])[0-9A-Fa-f]{2}|(?<![A-Za-z0-9._%+\\-]))"  # it starts where an escape ends
                     r"(?P<user>(?:[A-Za-z0-9._+-]|%2[Bb])+)" + SIGN + DOMAIN)
URL_USER = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://(?:(?:[\w.%+$~!*\x01-]|\\{1,2}u0040)*|[^\s/?#@\"'`<>:]*:[^\s/?#@\"'`<>]*)@")  # the @ of a user, one name with
#   no password, its own sign written as JSON writes it or not, before the authority ends: a site, then a comma, is no user; \x01 is a link's escape in
#   the engine's second reading
RETINA = re.compile(r"(?i)[0-9]+(?:\.[0-9]+)?x(?:\.(?:android|ios|macos|native|web|windows))?\.(?:avif|bmp|gif|ico|jpe?g|png|svg|webp)")  # an image's density
RESERVED_NAMES, RESERVED_TOPS = ("example.com", "example.net", "example.org"), ("test", "example", "invalid", "localhost")
SSH_PATH, SSH_LINK = re.compile(r":\S"), re.compile(r"(?::|%3[Aa])\S")  # the second, after an escaped sign
NAME = r"\w[\w.@+-]*"  # a placeholder (<, $, %, {) is no name
SEP = r"(?:\\\\|\\|/)"
HOME = re.compile(r"(?:(?<=(?i:file)://)|(?<=(?i:file):///)|(?<![\w.~/-]))(?:"  # where an absolute path starts, or a file URL's
                  r"/Users/(?!(?:Shared|runner)(?![\w.@+-]))" + NAME + r"|/home/(?!(?:ubuntu|node|vscode|runner)(?![\w.@+-]))" + NAME
                  + r"|(?:[A-Za-z]:" + SEP + r"|/(?:mnt/|cygdrive/)?[A-Za-z]/)(?i:users)" + SEP
                  + r"(?!(?i:public|default|all users|runneradmin)(?![\w.@+-]))" + NAME + ")")
META_ID = re.compile(LEFT + r"(?P<country>[A-Z]{2})\.(?:ENT\.)?[0-9]{15,128}" + RIGHT)  # 15 is this kit's floor, 128 Meta's ceiling (decision 164)
COUNTRIES = frozenset(word[0] + second for word in (  # ISO 3166's two letters, 249, by their first one
    "ADEFGILMOQRSTUWXZ BABDEFGHIJLMNOQRSTVWYZ CACDFGHIKLMNORUVWXYZ DEJKMOZ ECEGHRST FIJKMOR GABDEFGHILMNPQRSTUWY HKMNRTU IDELMNOQRST JEMOP "
    "KEGHIMNPRWYZ LABCIKRSTUVY MACDEFGHKLMNOPQRSTUVWXYZ NACEFGILOPRUZ OM PAEFGHKLMNRSTWY QA REOSUW SABCDEGHIJKLMNORSTVXYZ TCDFGHJKLMNORTVWZ "
    "UAGMSYZ VACEGINU WFS YET ZAMW").split() for second in word[1:])
WORDS = {"cpf": "cpf", "cnpj": "cnpj", **dict.fromkeys(("tel", "telefone", "fone", "celular", "cel", "whatsapp", "whats", "zap",
                                                        "phone", "mobile", "cell"), "phone")}
STARTS = re.compile("(?i)(?=" + "|".join(WORDS) + ")")
GAP, LONGEST = 40, max(map(len, WORDS))
RUNS = re.compile("[\x00-\x7f]+|[^\x00-\x7f]+")


def equal(text):
    return len(set(text)) == 1


def cpf_valid(text):
    """11 digits: each check digit is the remainder by 11, a remainder of 10 counted as 0, of the digits before it
    weighted 9, 8, 7 and on from the units digit (PLAN.md, 2.2); one repeated digit is no CPF."""
    numbers = [int(char) for char in text]
    for size in (9, 10):
        if sum(n * w for n, w in zip(reversed(numbers[:size]), range(9, -1, -1))) % 11 % 10 != numbers[size]:
            return False
    return not equal(text)


def cnpj_valid(text):
    """Twelve capitals or digits and two digits: each character worth its ASCII code minus 48, the weights of 2.2, a
    remainder of 0 or 1 giving 0; one repeated character is no CNPJ, and a letter among the last two never matches."""
    values = [ord(char) - 48 for char in text]
    for size in (12, 13):
        remainder = sum(v * w for v, w in zip(values[:size], WEIGHTS[13 - size:])) % 11
        if (0 if remainder < 2 else 11 - remainder) != values[size]:
            return False
    return not equal(text)


def is_datetime(text):
    """14 digits that are a real date and time, YYYYMMDDhhmmss, from 1970 to 2099; a second of 60 is none (doubt 4)."""
    if len(text) != 14 or not text.isdigit():
        return False
    try:
        return 1970 <= datetime.datetime.strptime(text, "%Y%m%d%H%M%S").year <= 2099
    except ValueError:
        return False


def fold(line):
    """The line with each character's accents dropped and its case kept, and where each folded character came from."""
    if line.isascii():
        return line, None
    chars: list[str] = []
    origin: list[int] = []
    for m in RUNS.finditer(line):
        if m[0].isascii():  # it stays as it is, copied whole
            chars.append(m[0])
            origin += range(m.start(), m.end())
            continue
        for at, char in enumerate(m[0], m.start()):
            for part in unicodedata.normalize("NFD", char):
                if not unicodedata.combining(part):
                    chars.append(part)
                    origin.append(at)
    return "".join(chars), origin


def edge(text, at):
    """Whether a word may begin or end at `at`: no letter on one side; a lowercase letter then a capital; or two
    capitals, the second followed by a lowercase letter (doubt 1, with the owner's precisions)."""
    if at == 0 or at == len(text) or not text[at - 1].isalpha() or not text[at].isalpha():
        return True
    before, after = text[at - 1], text[at]
    return before.islower() and after.isupper() or before.isupper() and after.isupper() and at + 1 < len(text) and text[at + 1].islower()


def words(line):
    """The listed words of a line, whole, ignoring case and accents, as (start, end, word) in the line's own
    characters; the edge is checked only at a word's two ends, never inside it."""
    text, origin = fold(line)
    found = []
    for m in STARTS.finditer(text):
        at = m.start()
        for word in WORDS:
            end = at + len(word)
            if text[at:end].lower() == word and edge(text, at) and edge(text, end):
                found.append((at, end, word) if origin is None else (origin[at], origin[end - 1] + 1, word))
    return sorted(found)


def separators(line, separator):
    """Where a line's separators stand outside quotes, a `"` toggling them (doubt 2)."""
    found, quoted = [], False
    for m in re.finditer('"|' + re.escape(separator), line):
        if m.group() == '"':
            quoted = not quoted
        elif not quoted:
            found.append(m.start())
    return found


class Context:
    """The labels near a value: by the words of its line, found once per line, and, in a CSV or a TSV, by its
    column's header, the file's first line (doubts 1 and 2)."""

    def __init__(self, text, place, path):
        self.text, self.lines, self.header, self.positions = text, {}, None, Lines(text)
        name = path.rsplit("/", 1)[-1].lower()
        if place == "content" and name.endswith((".csv", ".tsv")):
            first = text.split("\n", 1)[0]
            self.separator = "\t" if name.endswith(".tsv") else ";" if first.count(";") > first.count(",") else ","
            cuts = [-1, *separators(first, self.separator), len(first)]
            self.header = [first[cuts[n] + 1:cuts[n + 1]] for n in range(len(cuts) - 1)]
            self.header_labels = [{WORDS[word] for _, _, word in words(cell)} for cell in self.header]  # each cell's, once (R-02)

    def line(self, at):
        start, end = self.positions.span(at)  # by the one place that finds a line (R-01), never a scan back per value
        if start not in self.lines:
            line = self.text[start:end]
            found = words(line)
            self.lines[start] = ([s for s, _, _ in found], found, separators(line, self.separator) if self.header else [])
        return start, self.lines[start]

    def labels(self, begin, end):
        start, (starts, found, cuts) = self.line(begin)
        begin, end = begin - start, end - start
        near = {WORDS[word] for s, e, word in found[bisect.bisect_left(starts, begin - GAP - LONGEST):bisect.bisect_right(starts, end + GAP)]
                if begin - GAP <= e <= begin or end <= s <= end + GAP}
        if self.header is not None and start > 0:
            column = bisect.bisect_left(cuts, begin)
            if column < len(self.header):
                near |= self.header_labels[column]
        return near


class Cpf:
    type = "cpf"

    def __call__(self, text, place, path):
        return [Hit(m.start(), m.end(), self.type) for m in FORMATTED_CPF.finditer(text)
                if cpf_valid(m.group().replace(".", "").replace("-", ""))]


class Bare:
    """A rule with a bare form, in one branch of the context word."""

    def __init__(self, word_required=WORD_REQUIRED):
        self.word_required = word_required


class BareEleven(Bare):
    type = "bare_11_digits"

    def __call__(self, text, place, path):
        hits, context = [], None
        for m in BARE_11.finditer(text):
            run = m.group()
            labels = ["cpf"] * cpf_valid(run) + ["phone"] * (run[:2] in DDDS and run[2] == "9" and not equal(run[2:]))
            if self.word_required and labels:
                context = context or Context(text, place, path)
                near = context.labels(m.start(), m.end())
                labels = [label for label in labels if label in near]
            hits += [Hit(m.start(), m.end(), label) for label in labels]
        return hits


class Cnpj(Bare):
    """The numeric CNPJ, or with letters: formatted, or 14 bare digits or characters."""
    type: str  # each one's own, below
    numeric = True

    def __call__(self, text, place, path):
        hits, context = [], None
        for m in FORMATTED_CNPJ.finditer(text):
            value = m.group().replace(".", "").replace("/", "").replace("-", "")
            if value.isdigit() == self.numeric and cnpj_valid(value):
                hits.append(Hit(m.start(), m.end(), self.type))
        for m in BARE_14.finditer(text):
            value = m.group()
            if value.isdigit() != self.numeric or not cnpj_valid(value):
                continue
            if self.word_required or self.numeric and is_datetime(value):  # the word near lifts the date's exception (doubt 4)
                context = context or Context(text, place, path)
                if "cnpj" not in context.labels(m.start(), m.end()):
                    continue
            hits.append(Hit(m.start(), m.end(), self.type))
        return hits


class CnpjNumeric(Cnpj):
    type = "cnpj_numeric"


class CnpjAlphanumeric(Cnpj):
    type, numeric = "cnpj_alphanumeric", False


class Phone:
    type = "phone"

    def __call__(self, text, place, path):
        hits = [Hit(m.start(), m.end(), self.type) for m in PHONE.finditer(text)
                if (m.group("a") or m.group("b") or m.group("c") or m.group("d")) in DDDS
                and not equal(m.group("number").replace(" ", "").replace("-", ""))]
        return hits + [Hit(m.start(), m.end(), self.type) for m in GLUED.finditer(text)
                       if m.group("ddd") in DDDS and not equal(m.group("number"))]


def reserved(domain):
    """A domain of RFC 2606 and RFC 6761, ignoring case, at a label's edge."""
    domain = domain.lower()
    return domain.rsplit(".", 1)[-1] in RESERVED_TOPS or any(domain == name or domain.endswith("." + name) for name in RESERVED_NAMES)


class Email:
    type = "email"

    def __call__(self, text, place, path):
        users = {m.end() - 1 for m in URL_USER.finditer(text)}
        plain = {at: m for m in EMAIL.finditer(text) if (at := m.start("domain") - 1) not in users and self.address(text[m.start():at], m, SSH_PATH)}
        hits = [Hit(m.start(), m.end(), self.type) for m in plain.values()]  # a URL's user is judged by the URL's rule
        if re.search(SIGN, text):
            hits += [Hit(m.start("user"), m.end(), self.type) for m in ESCAPED.finditer(text)
                     if m.end() not in plain and self.address(m["user"], m, SSH_LINK)]  # an address with both signs is one finding, the plain one's
        return hits

    def address(self, user, m, remote):
        """Whether what has the shape is an address: no reserved domain, no image's density, more than a diff's mark before a decorator, and not
        Git's SSH remote."""
        return not (reserved(m["domain"]) or RETINA.fullmatch(m["domain"]) or not user.strip("+-") or user == "git" and remote.match(m.string, m.end()))


class HomePath:
    type = "home_path"

    def __call__(self, text, place, path):
        return [Hit(m.start(), m.end(), self.type) for m in HOME.finditer(text)]


class MetaUserId:
    """The id that Meta gives a WhatsApp user of a business, beside the phone number or in its place, and its parent's, with `ENT.`."""
    type = "meta_user_id"

    def __call__(self, text, place, path):
        return [Hit(m.start(), m.end(), self.type) for m in META_ID.finditer(text) if m["country"] in COUNTRIES]


def rules(word_required=WORD_REQUIRED):
    """The personal data's rules, in one branch of the context word."""
    return (Cpf(), BareEleven(word_required), CnpjNumeric(word_required), CnpjAlphanumeric(word_required), Phone(), Email(), HomePath(),
            MetaUserId())
