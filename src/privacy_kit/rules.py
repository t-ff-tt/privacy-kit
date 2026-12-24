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
    r"(github_pat_)([A-Za-z0-9_]{20,})",  # GitHub, fine-grained
    r"(sk-)([A-Za-z0-9_-]{20,})",  # Anthropic's sk-ant-, OpenAI's sk-proj- and the plain sk-
    r"(AKIA|ASIA)([A-Z0-9]{16})(?![A-Za-z0-9])",  # AWS
    r"(xox[bp]-)([A-Za-z0-9-]{10,})",  # Slack, bot and user
    r"(xapp-)([A-Za-z0-9-]{10,})",  # Slack, app-level
    r"(pat-[a-z]{2}[0-9]-)([0-9a-f-]{30,})",  # HubSpot
))
TOKEN_MARKER = re.compile(r"(?i:example)|(.)\1{7}")  # a documentation marker, anywhere in the body
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key",
        "secret_key")
SEPARATOR = "[-_.]?"  # between a compound key's words: `_`, `-`, `.` or nothing, once (decision 83)
ASSIGNMENT = re.compile(r"(?<![\w.-])(?P<symbol>(?<=:))?(?P<kq>[\"']?)[\w.-]*?(?i:" + "|".join(key.replace("_", SEPARATOR) for key in KEYS) + r")(?P=kq)(?P<quoted_key>(?<=[\"']))?"
                        r"(?(quoted_key)\]?)"  # a key between quotes, then a ] right after it: an assignment by index (decision 64)
                        r"[ \t]*(?::=|[:=](?![=>])|(?(quoted_key)=>|(?(symbol)=>|(?!))))[ \t]*"  # => only after a quoted key or a symbol (decision 60)
                        r"(?:(?P<vq>[\"'])(?P<quoted>(?:(?!(?P=vq))[^\n])*)(?P=vq)|(?P<bare>[^\s\"']+))")
PASSES = re.compile(r"\$(?:[A-Za-z_]\w*|\{[^}\n]*\}|\{\{[^}\n]*\}\})|\$\([^)\n]*\)|\{\{[^}\n]*\}\}|<[^<>\n]*>|(.)\1*|(?i:x+)"  # {{ }}: a template's (decision 58)
                    r"|(?i:changeme|change-me)"
                    r"|(?i:your[-_. ](?:[A-Za-z0-9]+[-_. ])*?(?:password|token|key|secret)(?:[-_. ]here)?)")  # words with no separator in them: one split
CONFIGURATION = (".ini", ".yaml", ".yml", ".toml", ".properties", ".conf")
SHELL = (".sh", ".bash", ".zsh")
URL = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://[^\s:/?#@\"'`]*:(?P<password>[^\s/?#\"'`]+)@(?=[A-Za-z0-9\[])")  # P8: the password to its authority's last @ (P5's R-06)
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
                if TOKEN_MARKER.search(m.group(2)) is None]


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
        return [Hit(m.start("password"), m.end("password"), self.type) for m in URL.finditer(text)
                if PASSES.fullmatch(m.group("password")) is None]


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
