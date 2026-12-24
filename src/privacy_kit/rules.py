"""The kit's rules (PLAN.md, 2.2, and its edges; decisions 10, 53 and 56): the secrets, from P4, and the personal data, from P5.

Each rule is called with a text, its place ("path" or "content") and the file's path, and returns its
hits; a hit's span is the secret's own characters, over which an exception's sha256 is taken (2.7).
Every pattern here is written without the strings it looks for, so that the kit's own files pass its
rules; each left edge keeps a search linear, a run of letters searched once, not once per letter.
"""
import collections
import functools
import re

from privacy_kit import personal
from privacy_kit.findings import Hit

DASHES = "-{5}"
PRIVATE_KEY = re.compile(DASHES + r"BEGIN (?P<words>(?:RSA |DSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY|PGP PRIVATE KEY BLOCK)" + DASHES)
DASHES_TEXT = "-" * 5
BODY = re.compile(r"(?:[A-Za-z0-9+/=\s]|\\[nr])*")  # a key's body: base64, line breaks, and \n or \r escapes
EDGE = r"(?<![A-Za-z0-9_-])"  # no letter, digit, _ or - right before a token's prefix
TOKENS = tuple((prefixes, re.compile(EDGE + pattern)) for prefixes, pattern in (  # each vendor's prefixes, in their case, which a plain search asks for first; and the body's rule
    (("ghp_", "gho_", "ghu_", "ghs_", "ghr_"), r"(gh[pousr]_)([A-Za-z0-9]{20,})"),  # GitHub
    (("ghs_",), r"(ghs_)([A-Za-z0-9]+_eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)"),  # GitHub's stateless: the app's id and a JWT, to its signature
    (("github_pat_",), r"(github_pat_)([A-Za-z0-9_]{20,})"),  # GitHub, fine-grained
    (("sk-",), r"(sk-)([A-Za-z0-9_-]{20,})"),  # Anthropic's sk-ant-, OpenAI's sk-proj- and the plain sk-
    (("AKIA", "ASIA"), r"(AKIA|ASIA)([A-Z0-9]{16})(?![A-Za-z0-9])"),  # AWS
    (("xoxb-", "xoxp-"), r"(xox[bp]-)([A-Za-z0-9-]{10,})"),  # Slack, bot and user
    (("xapp-",), r"(xapp-)([A-Za-z0-9-]{10,})"),  # Slack, app-level
    (("pat-",), r"(pat-[a-z]{2}[0-9]-)([0-9a-f-]{30,})"),  # HubSpot
))
TOKEN_MARKER = re.compile(r"(?i:example)|(.)\1{7}")  # a documentation marker, anywhere in the body
WORD = re.compile(r"(?:[A-Z]?[a-z]+|[A-Z]+)?[0-9]{0,4}")  # between the - and the _ of a name that starts with sk-: letters in one case and a short number
DRAWN = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9]{8})(?>[A-Z]*[a-z]+|[A-Z]+|[0-9]+){4}")  # 8 letters and digits or more, whose case or kind changes 3 times
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key",
        "secret_key")
SEPARATOR = "[-_.]?"  # between a compound key's words: `_`, `-`, `.` or nothing, once (decision 83)
KEY = "|".join(key.replace("_", SEPARATOR) for key in KEYS)
NAME = (r"(?<![\w.-])(?P<symbol>(?<=:))?(?P<kq>(?:\\{0,7}[\"'])?)(?P<name>[\w.-]*?(?i:" + KEY + r"))(?P=kq)(?P<quoted_key>(?<=[\"']))?"
        r"(?(quoted_key)\]?)")  # a key between quotes, then a ] right after it: an assignment by index (decision 64)
SIGN = r"[ \t]*(?::=|[:=](?![=>])|(?(quoted_key)=>|(?(symbol)=>|(?!))))"  # => only after a quoted key or a symbol (decision 60)
WITHIN = r"(?:\[(?:[^\[\]\n]|\[[^\[\]\n]*\])*\]|<(?:[^<>\n]|<[^<>\n]*>)*>)?"  # a type's own types, two levels down
ONE_TYPE = (r"(?:&(?:'\w+ +)?(?:mut +)?)?(?:\[\w+(?:; *\w+)?\]|(?:\w+(?:\.|::))*"  # Rust's & and its [u8; 32]; a type's module
            r"(?:(?:any|bytearray|bytes|c_char|char|nil|null|object|str|string|text|undefined|unknown)\b|[A-Z]\w*[a-z]\w*)" + WITHIN + ")[?!]?")
TYPES = (r"[?!]?[ \t]*(?P<colon>:)[ \t]*" + ONE_TYPE + r"(?:[ \t]*[|&][ \t]*" + ONE_TYPE + ")*",  # after a colon: a name that types have, never any other
         r"[ \t]+(?:string|\[\]byte)",  # Go's
         r"[ \t]+(?i:(?:constant +)?n?(?:varchar2?|char|clob|text)(?: ?\([\w ]+\))?|as +string)",  # SQL's, and Visual Basic's
         r"[ \t]*\{[ \t]*(?:\w+ +)?get;[^{}\n]*\}",  # C#'s property
         r"(?P<array>\[\d*\])")  # C's array of char
OPENS = (r"[ \t]*(?P<prefix>(?i:rb|br|rf|fr|u8|[bfru])|[LN]|\$@|@\$|[$@])?(?P<hash>#?)"  # what a language writes before the quotes
         r"(?P<opens>\\{0,7}(?P<vq>\"{3}|'{3}|[\"'%s]))")  # JSON inside JSON, thrice, writes 7 bars before a quote
CODED = re.compile(NAME + "(?:(?P<typed>(?:" + "|".join(TYPES) + r")[ \t]*:?=(?![=>~]))|" + SIGN + r")[ \t]*+(?P<wrap>\(|\[\]byte\(|String::from\()?" + OPENS % "`")
CONFIGURED = re.compile(NAME + "(?P<typed>(?!))?(?P<array>(?!))?" + SIGN + r"[ \t]*+(?P<wrap>(?!))?(?:" + OPENS % "" + r"|(?=[^\s\"']))")
STATEMENT = re.compile(r"(?m)(?:^|[:;{}])[^\w\n:;{}]*+(?:async[ \t]+)?(?:if|elif|while|for|with|except|class|[Cc]ase)\b"  # a one-line statement, up to the key that ends
                       r"(?P<asked>(?:[^()\[\]{}:;\n]|[(\[](?:[^()\[\]\n]|[(\[][^()\[\]\n]*+[)\]])*+[)\]])*+)\Z")  # what it asks, whose brackets are read whole
ASKS = re.compile(r"(?:^|[^\w)\]]|\b(?:not|and|or|in|is|as|of))\Z")  # right before that key: the statement's word, a sign or an operator, never a declaration's word
PASSES = re.compile(r"\$(?:[A-Za-z_]\w*|\{[^}\n]*\}|\{\{[^}\n]*\}\})|\$\([^)\n]*\)|\{\{[^}\n]*\}\}|<[^<>\n]*>|(.)\1*|(?i:x+)"  # {{ }}: a template's (decision 58)
                    r"|(?i:changeme|change-me)"
                    r"|(?i:your[-_. ](?:[A-Za-z0-9]+[-_. ])*?(?:password|token|key|secret)(?:[-_. ]here)?)")  # words with no separator in them: one split
CONFIGURATION = (".ini", ".yaml", ".yml", ".toml", ".properties", ".conf")
SHELL = (".sh", ".bash", ".zsh")
BACKTICKED = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".vue", ".svelte", ".go")  # where a backtick opens a text


def whole(opens, closes):
    """The expression of a bracket that closes on its line, the texts between quotes and the brackets inside it read whole, two levels down."""
    inside = rf"[^\n\"'{opens}{closes}]|\"(?:[^\"\\\n]|\\.)*+\"|'[^'\n]*+'"
    return rf"{opens}(?:{inside}|{opens}(?:{inside}|{opens}(?:{inside})*+{closes})*+{closes})*+{closes}"


READ = re.compile(rf"\$(?:{whole(r'\(', r'\)')}|{whole(r'\{', r'\}')})|(?=\{{\{{){whole(r'\{', r'\}')}")  # a command, a variable or a template, whole
RUN = re.compile(r"`[a-z][\w./-]*(?:[ \t][^`\n]*)?`")  # in a shell script, a command between backticks: a program's name opens it
READ_ENDS = re.compile(r"[\s;&|)\]},\"']|\\[nrt]|$")  # what may follow a read that no quote closes
WORDS = r"(?:\"[^\"$`\n]{8,}\"|'[^'\n]{8,}'|[^\s\"'$`|;&)]{8,})"
PRINTS = re.compile(r"(?:\b(?:echo|printf)|passwd)\b([^|;&)\n]*+)")  # what prints or hashes its arguments: and, of those, what is no literal
NO_WORDS = re.compile(r"[ \t]-\w+|\$(?:\w+|\{[^}\n]*\})|%\w|\\\w|[\s\"'`]")
GIVES = re.compile(r"(?:-u|--user)[ =][\"']?[^\s\"'$:]+:[^\s\"'$]|(?i:bearer) +[^\s\"'$<{`]|" + DRAWN.pattern +  # a user's pair, a bearer's token, a drawn value,
                   r"|(?<![\w-])--[\w-]*?(?i:" + KEY + ")[ =]+" + WORDS +  # what an option named as a key is given,
                   r"|\$\{\w+:?[-=](?!\$)[^}\n]{8,}")  # and a shell's default
GIVEN = re.compile(r"(?i:" + KEY + r")(?:\\{0,7}[\"'])?\]?[ \t]*(?::=|=>|[:=>]|(?P<argument>,|(?<=[ \t])))(?P<gap>[ \t]*)"  # a key inside a read, its sign, a tag's end or none, and what comes next: a text,
                   r"(?:(?P<opens>\\{0,7}[\"'])(?P<said>[^\"'\\\n]{8,})|(?=(?P<bare>[^\s\"'$`|;&)\\{}<>][^\"'\n]{0,64})))")  # or words
QUOTES, FILE = re.compile(r"\\{0,7}[\"']"), re.compile(r"/|\.\w{1,5}\Z")
TEXTS, ELSE, LOOKUP = re.compile(r"\"[^\"\n]*\"|'[^'\n]*'"), re.compile(r"\bdefault\b|\|\||\?|\b(?:coalesce|try)\("), re.compile(r"\blookup\(")
AFTER_TEXT = re.compile(r"[ \t]+(?:(?:[+%.?:]|&&?|\|\|?|[!=]=|<<)[ \t]|[A-Za-z_$][\w.$]*[ \t]*[;,)])")  # code, right after the quote that ends a text
BARE, PLAIN = re.compile(r"[^\s\"']+"), {quote: re.compile(rf"[^{quote}\n]*+{quote}") for quote in "\"'"}
ASSIGNS = re.compile(r"[ \t]*(?:(?:export|local|readonly|declare|typeset)(?: +-\w+)*[ \t]+)?")  # what may stand before a shell script's own assignment
PATTERN = re.compile(r"\\[bdswBDSW.]|\(\?|\[\^|\w-\w[^\]]*\]|[\])][+*?{]")  # an expression, which a raw text often is
CHARS = re.compile(r"(?:char|CHAR|byte|BYTE|uint8_t)[ \t*]+$")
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
        asked = [pattern for prefixes, pattern in TOKENS if any(prefix in text for prefix in prefixes)]  # eight expressions over a text with no token cost more than any other rule
        return [Hit(m.start(), m.end(), self.type) for pattern in asked for m in pattern.finditer(text)
                if TOKEN_MARKER.search(m.group(2)) is None
                and not (m.group(1) == "sk-" and all(map(WORD.fullmatch, re.split("[-_]+", m.group(2)))))]  # words alone are a name's, never a key's


@functools.lru_cache(maxsize=None)
def closing(opens, hashed):
    """The expression of a text up to what closes it on its line: the quotes that opened it, with as many bars before them, or Rust's quote and #. An
    escaped quote inside does not close it."""
    bars = len(opens) - len(opens.lstrip("\\"))
    quote = opens[bars:]
    if hashed:
        return re.compile(rf"([^{quote[0]}\n]*+){quote}#")
    if bars:
        return re.compile(rf"((?:(?!(?<!\\)\\{{{bars}}}{quote})[^\n])*+)\\{{{bars}}}{quote}")
    return re.compile(rf"((?:(?!{quote})[^\n])*+){quote}" if len(quote) == 3 else rf"((?:[^{quote}\\\n]|\\.)*+){quote}")


def opens_a_body(text, at):
    """Whether the colon after the key that starts at a place opens a one-line statement's body, and is no type's (PA13). In doubt, as with a
    statement that starts more than 200 characters before the key, it is a type's."""
    m = STATEMENT.search(text, max(0, at - 200), at)
    return m is not None and ASKS.search(m["asked"].rstrip()) is not None


def its_own_name(name, value, final):
    """Whether a typed key's value only says the key's name again; or, for a constant whose type is Final, the end of it, word by word."""
    words, said = (re.split("[-_. ]+", part.lower()) for part in (name.rsplit(".", 1)[-1], value))
    return "".join(words) == "".join(said) or final and words[-len(said):] == said


def holds_a_literal(text, start, end):
    """Whether a read holds a literal, which counts as a value does: what a command prints, hashes or is given, or a default. In doubt, it does."""
    if GIVES.search(text, start, end) or any(len(NO_WORDS.sub("", m[1])) >= MINIMUM for m in PRINTS.finditer(text, start, end)):
        return True
    seen, at = collections.Counter[str](), start  # the quotes before a place: an odd number of one kind leaves a text open
    for m in GIVEN.finditer(text, start, end):
        place = m.start("opens" if m["opens"] else "bare")
        seen.update(QUOTES.findall(text, at, place))
        at = place
        if m["opens"] and seen[m["opens"]] % 2 == 0 and literal(m["said"]) and (m["argument"] is None or not FILE.search(m["said"])):
            return True  # after a key, a quote that opens a text, never the one that closes grep's; and, where the key is an argument of its own, no file's name
        if m["argument"] is not None:
            continue
        if m["bare"] and (seen['"'] % 2 or seen["'"] % 2) and m["bare"][0].isalnum() and len(m["bare"].rstrip()) >= MINIMUM:
            return True  # words in the same text as their key, as in a header
        if m["bare"] and not m["gap"] and re.match(r"[^\s$`|;&)\\{}<>]{8}", m["bare"]):
            return True  # or glued to its sign
    said = [m.start() for m in TEXTS.finditer(text, start, end) if literal(m[0][1:-1]) and "$" not in m[0]]
    mark, lookup = ELSE.search(text, start, end), LOOKUP.search(text, start, end)
    return bool(said) and (mark is not None and said[-1] > mark.start() or lookup is not None and text.count(",", lookup.end(), said[-1]) > 1)


class Line:
    """The line where a key stands, kept from one key to the next, so that a line full of keys is walked once: where it starts and ends, whether a
    quote is open before a place in it, and whether a command that goes on in the next line holds a literal in this one."""

    def __init__(self, text):
        self.text, self.start, self.end, self.held = text, 0, -1, None
        self.counted, self.quotes = 0, {'"': 0, "'": 0}

    def move(self, at):
        if at > self.end:
            self.start, self.end, self.held = self.text.rfind("\n", 0, at) + 1, self.text.find("\n", at) % (len(self.text) + 1), None
            self.counted, self.quotes = self.start, {'"': 0, "'": 0}

    def opened(self, quote, at):
        for one in self.quotes:
            self.quotes[one] += self.text.count(one, self.counted, at)
        self.counted = at
        return self.quotes[quote] % 2 == 1

    def goes_on(self, at):
        """Whether the line ends in a bar, with no literal after the first command that this is asked of."""
        if self.held is None:
            self.held = self.text[self.end - 1:self.end] != "\\" or holds_a_literal(self.text, at, self.end)
        return not self.held


class PasswordAssignment:
    """Two parts (decision 165): an expression finds a key, its type and its sign, and what opens its value; the value is read apart. What v1.0.0
    stops stays stopped, with its excerpt, but for what is recognised whole: a read that holds no literal, and the end of a text that says the key."""
    type = "password_assignment"

    def __call__(self, text, place, path):
        name, line, hits, at = path.rsplit("/", 1)[-1].lower(), Line(text), [], 0
        bare, shell = unquoted_counts(place, path), place == "content" and name.endswith(SHELL)
        while m := (CONFIGURED if bare else CODED).search(text, at):
            if m["typed"] and m["colon"] and opens_a_body(text, m.start()):
                at = m.end("colon")  # the body may hold a key of its own
                continue
            line.move(m.start())
            if m["opens"] in ('"', "'") and not (m["wrap"] or m["prefix"] or m["hash"] or m["typed"]):
                span, at = self.between_quotes(m, line, shell)
            elif m["opens"]:
                span = self.opened(m, name.endswith(BACKTICKED))
                at = span[1] if span else m.end()
            else:
                span, at = self.unquoted(m, line, shell)
            if span:
                hits.append(Hit(span[0], span[1], self.type))
        return hits

    def between_quotes(self, m, line, shell):
        """A value right after its key's sign, between two quotes: v1.0.0's, up to the first quote like the one that opens it."""
        text, start, quote = m.string, m.end(), m["opens"]
        read = READ.match(text, start) or shell and quote == '"' and ASSIGNS.fullmatch(text, line.start, m.start()) and RUN.match(text, start)
        if read and text.startswith(quote, read.end()) and not holds_a_literal(text, start, read.end()):
            return None, read.end() + 1
        first = PLAIN[quote].match(text, start)
        if first is None:
            return None, start
        end = first.end() - 1
        longer = closing(quote, "").match(text, start) if text[end - 1:end] == "\\" and text[end + 1:end + 2] not in ("", *" \t\n,;)]}") else None
        if longer:  # an escaped quote closes nothing
            end = longer.end() - 1
        if not literal(text[start:end]) and not literal(first.group()[:-1]):
            return None, start if end - start < MINIMUM else end + 1  # a short one may hide another key, as when a text ends in one
        if not m["kq"] and AFTER_TEXT.match(text, start) and line.opened(quote, m.start()):
            return None, start  # the quote closes the text that says the key
        return (start, end), end + 1

    def opened(self, m, backticks):
        """A value that v1.0.0 did not see, behind a type, a prefix, a parenthesis, or quotes of another kind: it counts when it closes on its line,
        and is a literal that is no text with a field, no read and not its own key's name."""
        text, start = m.string, m.end()
        if m["vq"] == "`" and not backticks or m["array"] is not None and not CHARS.search(text, max(0, m.start() - 12), m.start()):
            return None
        body = closing(m["opens"], m["hash"]).match(text, start)
        if body is None:
            return None
        value, prefix = body[1], (m["prefix"] or "").lower()
        filled = "f" in prefix or "$" in prefix and m["vq"] != "'" or m["vq"] == "`"  # a text whose fields a program fills
        if not literal(value) or value.startswith((" ", "\t", "$(", "${", "{{")) or filled and re.search(r"\{[^{}\n]*\}", value):
            return None  # the end of a text, a read, whole or cut at a quote inside it, or a text with a field
        if "r" in prefix and PATTERN.search(value) or m["typed"] and its_own_name(m["name"], value, "Final" in m["typed"]):
            return None
        return start, start + len(value)

    def unquoted(self, m, line, shell):
        """A value with no quotes, in a configuration file or a shell script: v1.0.0's, up to the first space or quote."""
        text, start = m.string, m.end()
        read = READ.match(text, start) or shell and ASSIGNS.fullmatch(text, line.start, m.start()) and RUN.match(text, start)
        if read and READ_ENDS.match(text, read.end()) and not holds_a_literal(text, start, read.end()):
            return None, read.end()
        first = next(BARE.finditer(text, start))  # there is one, since the expression asks for it
        if not literal(first.group()):
            return None, start if len(first.group()) < MINIMUM else first.end()  # a short one may hide another key; a long read would be read again at each
        if first.group().startswith("$(") and line.goes_on(start):
            return None, line.end
        return first.span(), first.end()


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
