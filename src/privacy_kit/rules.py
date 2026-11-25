"""The kit's rules (PLAN.md, 2.2, and its secrets' edges; decisions 10 and 53): the secrets, from P4.

Each rule is called with a text, its place ("path" or "content") and the file's path, and returns its
hits; a hit's span is the secret's own characters, over which an exception's sha256 is taken (2.7).
Every pattern here is written without the strings it looks for, so that the kit's own files pass its
rules; each left edge keeps a search linear, a run of letters searched once, not once per letter.
"""
import re

from privacy_kit.findings import Hit

DASHES = "-{5}"
PRIVATE_KEY = re.compile(DASHES + r"BEGIN (?:(?:RSA |DSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY|PGP PRIVATE KEY BLOCK)" + DASHES)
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
ASSIGNMENT = re.compile(r"(?<![\w.-])([\"']?)[\w.-]*?(?i:" + "|".join(KEYS) + r")\1[ \t]*[:=](?!=)[ \t]*"
                        r"(?:([\"'])(?P<quoted>(?:(?!\2)[^\n])*)\2|(?P<bare>[^\s\"']+))")
PASSES = re.compile(r"\$(?:[A-Za-z_]\w*|\{[^}\n]*\})|\$\([^)\n]*\)|<[^<>\n]*>|(.)\1*|(?i:x+)|(?i:changeme|change-me)"
                    r"|(?i:your[-_. ](?:[A-Za-z0-9]+[-_. ])*?(?:password|token|key|secret)(?:[-_. ]here)?)")  # words with no separator in them: one split
CONFIGURATION = (".ini", ".yaml", ".yml", ".toml", ".properties", ".conf")
SHELL = (".sh", ".bash", ".zsh")
URL = re.compile(r"(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://[^\s:/@\"'`]*:(?P<password>[^\s/@\"'`]+)@(?=[A-Za-z0-9\[])")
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


class PrivateKey:
    type = "private_key"

    def __call__(self, text, place, path):
        return [Hit(m.start(), m.end(), self.type) for m in PRIVATE_KEY.finditer(text)]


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


RULES = (PrivateKey(), Token(), PasswordAssignment(), UrlCredentials(), EnvFile())
