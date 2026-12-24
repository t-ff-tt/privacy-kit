"""The kit's rules (PLAN.md, 2.2, and its edges; decisions 10, 53 and 56): the secrets, from P4, and the personal data, from P5.

Each rule is called with a text, its place ("path" or "content") and the file's path, and returns its
hits; a hit's span is the secret's own characters, over which an exception's sha256 is taken (2.7).
Every pattern here is written without the strings it looks for, so that the kit's own files pass its
rules; each left edge keeps a search linear, a run of letters searched once, not once per letter.
"""
import re

from privacy_kit import personal
from privacy_kit.findings import Hit

DASHES = "-{5}"
PRIVATE_KEY = re.compile(DASHES + r"BEGIN (?P<words>(?:RSA |DSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY|PGP PRIVATE KEY BLOCK)" + DASHES)
DASHES_TEXT = "-" * 5
BODY = re.compile(r"(?:[A-Za-z0-9+/=\s]|\\[nr])*")  # a key's body: base64, line breaks, and \n or \r escapes
EDGE = r"(?<![A-Za-z0-9_-])"  # no letter, digit, _ or - right before a token's prefix
TOKENS = tuple(re.compile(EDGE + pattern) for pattern in (  # each vendor's prefix, in its case, and the body's rule
    r"(gh[pousr]_)([A-Za-z0-9]{20,})",  # GitHub
    r"(ghs_)([A-Za-z0-9]+_eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)",  # GitHub's stateless: the app's id and a JWT, to its signature
    r"(github_pat_)([A-Za-z0-9_]{20,})",  # GitHub, fine-grained
    r"(sk-)([A-Za-z0-9_-]{20,})",  # Anthropic's sk-ant-, OpenAI's sk-proj- and the plain sk-
    r"(AKIA|ASIA)([A-Z0-9]{16})(?![A-Za-z0-9])",  # AWS
    r"(xox[bp]-)([A-Za-z0-9-]{10,})",  # Slack, bot and user
    r"(xapp-)([A-Za-z0-9-]{10,})",  # Slack, app-level
    r"(pat-[a-z]{2}[0-9]-)([0-9a-f-]{30,})",  # HubSpot
))
TOKEN_MARKER = re.compile(r"(?i:example)|(.)\1{7}")  # a documentation marker, anywhere in the body
WORD = re.compile(r"(?:[A-Z]?[a-z]+|[A-Z]+)?[0-9]{0,4}")  # between the - and the _ of a name that starts with sk-: letters in one case and a short number
DRAWN = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9]{8})(?>[A-Z]*[a-z]+|[A-Z]+|[0-9]+){4}")  # 8 letters and digits or more, whose case or kind changes 3 times
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key",
        "secret_key")
SEPARATOR = "[-_.]?"  # between a compound key's words: `_`, `-`, `.` or nothing, once (decision 83)
KEY = "|".join(key.replace("_", SEPARATOR) for key in KEYS)
ASSIGNMENT = re.compile(r"(?<![\w.-])(?P<symbol>(?<=:))?(?P<kq>[\"']?)[\w.-]*?(?i:" + KEY + r")(?P=kq)(?P<quoted_key>(?<=[\"']))?"
                        r"(?(quoted_key)\]?)"  # a key between quotes, then a ] right after it: an assignment by index (decision 64)
                        r"[ \t]*(?::=|[:=](?![=>])|(?(quoted_key)=>|(?(symbol)=>|(?!))))[ \t]*"  # => only after a quoted key or a symbol (decision 60)
                        r"(?:(?P<vq>[\"'])(?P<quoted>(?:(?!(?P=vq))[^\n])*)(?P=vq)|(?P<bare>[^\s\"']+))")
PASSES = re.compile(r"\$(?:[A-Za-z_]\w*|\{[^}\n]*\}|\{\{[^}\n]*\}\})|\$\([^)\n]*\)|\{\{[^}\n]*\}\}|<[^<>\n]*>|(.)\1*|(?i:x+)"  # {{ }}: a template's (decision 58)
                    r"|(?i:changeme|change-me)"
                    r"|(?i:your[-_. ](?:[A-Za-z0-9]+[-_. ])*?(?:password|token|key|secret)(?:[-_. ]here)?)")  # words with no separator in them: one split
CONFIGURATION = (".ini", ".yaml", ".yml", ".toml", ".properties", ".conf")
SHELL = (".sh", ".bash", ".zsh")
BRACED = r"\$\{[^\s{}/?#@\"'`]*\}"  # in a URL's user, a ${ } is read whole: the : of a default inside it opens no password
VALUE = r"[^\s/?#\"'`]+"  # P8: a password goes to its authority's last @ (P5's R-06)
HOST = r"[A-Za-z0-9\[]"  # a host that is written
OPEN = (r"[_{<]|[$%][\w({]|#\{|\\\(|[/:?]"  # one that is not: a field, a variable, a command or a placeholder; or none, as a socket's
        r"|[\"'`][ \t]*(?:\+|\.(?=[\s$\w(]|$)|\$[\w({])")  # or a text joined after the URL's own
URL = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://(?P<user>(?:" + BRACED + r"|[^\s:/?#@\"'`])*+)"
                 r"(?::(?P<password>" + VALUE + r")@(?!sha(?:256|512):[0-9a-f]{32})(?=" + HOST + ")"  # an image's digest is no host
                 "|:(?P<open>" + VALUE + ")@(?=" + OPEN + ")|@(?=" + HOST + "))")
FIELDS = re.compile(r"(?:[#%]?\{\$?[\w.]*(?:->\w+|\([^()\n]*\)|\[[^\[\]\n]*\])*\}|%(?:\(\w+\)|[0-9]+\$)?[a-z]|\\\([\w.]+\)|\$\w+(?:->\w+)+)+")  # but PASSES's own
CLOSED = re.compile(r"\{[^{}\n]*\}|\([^()\n]*\)|\[[^\[\]\n]*\]|\$\w+|%(?:[0-9]+\$)?[a-z]")
DEFAULT = re.compile(r"\$\{\w+:?[-=]([^{}\n]*)\}")
NAMED = re.compile(r"(?i:[\w.-]*(?:pass|" + KEY + "))")  # a key's name, where a value would stand
ENV_FILE = re.compile(r"(?i)\.env(?:\..+)?")
ENV_EXAMPLE = re.compile(r"(?i)\.env\.(?:example|sample|template)")
MINIMUM = 8  # a password's literal value, in characters


def literal(value):
    """A value that blocks: 8 characters or more, and not, as a whole, a read, a placeholder or a marker."""
    return len(value) >= MINIMUM and PASSES.fullmatch(value) is None


def unquoted_counts(place, path):
    """A content of a configuration file or a shell script, where an unquoted value is a literal (decision 53)."""
    name = path.rsplit("/", 1)[-1].lower()
    return place == "content" and (name.startswith(".env") or name.endswith(CONFIGURATION + SHELL))


def trimmed(body):
    """The length of a key's body without its trailing breaks and escapes, by one walk back, in linear time."""
    end = len(body)
    while True:
        while end and body[end - 1].isspace():
            end -= 1
        if end >= 2 and body[end - 2] == "\\" and body[end - 1] in "nr":
            end -= 2
        else:
            return end


class PrivateKey:
    """A key's span is its block (the expectation of P5, its note of 16:18), so that an exception names one key, never
    every key with the same header (PLAN.md, 2.7): from its header to the footer of its words, if one comes before the
    next header, or else to the end of its body; its finding stays on its header's line."""
    type = "private_key"

    def __call__(self, text, place, path):
        headers, hits = list(PRIVATE_KEY.finditer(text)), []
        for n, m in enumerate(headers):
            limit = headers[n + 1].start() if n + 1 < len(headers) else len(text)
            footer = DASHES_TEXT + "END " + m.group("words") + DASHES_TEXT
            at = text.find(footer, m.end(), limit)
            end = at + len(footer) if at >= 0 else m.end() + trimmed(next(BODY.finditer(text, m.end(), limit)).group())  # it always matches, an empty body too
            hits.append(Hit(m.start(), end, self.type))
        return hits


class Token:
    type = "token"

    def __call__(self, text, place, path):
        return [Hit(m.start(), m.end(), self.type) for pattern in TOKENS for m in pattern.finditer(text)
                if TOKEN_MARKER.search(m.group(2)) is None
                and not (m.group(1) == "sk-" and all(map(WORD.fullmatch, re.split("[-_]+", m.group(2)))))]  # words alone are a name's, never a key's


class PasswordAssignment:
    type = "password_assignment"

    def __call__(self, text, place, path):
        bare = unquoted_counts(place, path)
        hits = []
        for m in ASSIGNMENT.finditer(text):
            group = "quoted" if m.group("quoted") is not None else "bare" if bare else None
            if group and literal(m.group(group)):
                hits.append(Hit(m.start(group), m.end(group), self.type))
        return hits


class UrlCredentials:
    type = "url_credentials"

    def __call__(self, text, place, path):
        return [Hit(at, m.end() - 1, self.type) for m in URL.finditer(text) if (at := self.begins(m)) is not None]

    def begins(self, m):
        """Where a URL's secret begins, or None. Its password's, unless the whole of it is a read, a marker or fields alone, or, with no host written
        after it, a key's name or nothing outside its braces. A default inside a ${ } counts when it is drawn; and, before a written host and in a URL
        whose user has a default too, when it is a literal that is neither a key's name nor written twice there, since v1.0.0 stops it there."""
        user, loose = m["user"], m["open"] is not None
        password = m["open"] if loose else m["password"]  # None in a URL with a user alone
        defaults, others = DEFAULT.findall(password or ""), DEFAULT.findall(user)

        def counts(value):
            return DRAWN.search(value) or not loose and ":" in user and literal(value) and not NAMED.fullmatch(value) and [user, *defaults, *others].count(value) == 1
        if password is not None:
            fields = FIELDS.fullmatch(password) or loose and re.search(r"\w", CLOSED.sub("", password)) is None
            passes = PASSES.fullmatch(password) or fields and not DRAWN.search(password) or loose and NAMED.fullmatch(password)
            if not passes or any(map(counts, defaults)):
                return m.end() - 1 - len(password)
        return m.start("user") + user.index(":") + 1 if ":" in user and any(map(counts, others)) else None


class EnvFile:
    type = "env_file"

    def __call__(self, text, place, path):
        if place != "path":
            return []
        name = text.rsplit("/", 1)[-1]
        if ENV_FILE.fullmatch(name) and not ENV_EXAMPLE.fullmatch(name):
            return [Hit(len(text) - len(name), len(text), self.type)]
        return []


SECRETS = (PrivateKey(), Token(), PasswordAssignment(), UrlCredentials(), EnvFile())


def build(word_required=personal.WORD_REQUIRED):
    """The kit's rules in one branch of the context word: the secrets, then the personal data (decision 56)."""
    return SECRETS + personal.rules(word_required)


RULES = build()
