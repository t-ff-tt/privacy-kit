"""The kit's rules (PLAN.md, 2.2, and its edges; decisions 10, 53 and 56): the secrets, from P4, and the personal data, from P5.

Each rule is called with a text, its place ("path" or "content") and the file's path, and returns its
hits; a hit's span is the secret's own characters, over which an exception's sha256 is taken (2.7).
Every pattern here is written without the strings it looks for, so that the kit's own files pass its
rules; each left edge keeps a search linear, a run of letters searched once, not once per letter.
"""
import bisect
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
DRAWN = re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9]{8})(?>[A-Z]?[a-z]+|[A-Z]+|[0-9]+){4}")  # 8 letters and digits or more, whose case or kind changes 3 times
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key",
        "secret_key")
SEPARATOR = "[-_.]?"  # between a compound key's words: `_`, `-`, `.` or nothing, once (decision 83)
KEY = "|".join(key.replace("_", SEPARATOR) for key in KEYS)
NAME = (r"(?<![\w.-])(?P<symbol>(?<=:))?(?P<kq>(?:\\{0,7}[\"'])?)(?P<name>[\w.-]*?(?i:" + KEY + r"))(?P=kq)(?P<quoted_key>(?<=[\"']))?"
        r"(?(quoted_key)\]?)")  # a key between quotes, then a ] right after it: an assignment by index (decision 64)
SIGN = r"[ \t]*(?::=|[:=](?![=>])|(?(quoted_key)=>|(?(symbol)=>|(?!))))"  # => only after a quoted key or a symbol (decision 60)
WITHIN = r"(?:\[(?:[^\[\]\n]|\[[^\[\]\n]*\])*\]|<(?:[^<>\n]|<[^<>\n]*>)*>)?"  # a type's own types, two levels down
ONE_TYPE = (r"(?:&(?:'\w+ +)?(?:mut +)?)?(?:\[\w+(?:; *\w+)?\]|(?:\w+(?:\.|::))*"  # Rust's & and its [u8; 32]; a type's module
            r"(?:(?:any|bytearray|bytes|c_char|char|nil|null|object|str|string|text|undefined|unknown)\b|[A-Z][^\Wa-z]*+[a-z]\w*+)" + WITHIN + ")[?!]?")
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
KEPT = (".npmrc", ".pypirc")  # where a tool keeps its own credential, in a configuration file's form
SHELL = (".sh", ".bash", ".zsh")
BACKTICKED = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".vue", ".svelte", ".go")  # where a backtick opens a text


def whole(opens, closes):
    """The expression of a bracket that closes on its line, the texts between quotes and the brackets inside it read whole, two levels down."""
    inside = rf"[^\n\"'{opens}{closes}]|\"(?:[^\"\\\n]|\\.)*+\"|'[^'\n]*+'"
    return rf"{opens}(?:{inside}|{opens}(?:{inside}|{opens}(?:{inside})*+{closes})*+{closes})*+{closes}"


READ = re.compile(rf"\$(?:{whole(r'\(', r'\)')}|{whole(r'\{', r'\}')})|(?=\{{\{{){whole(r'\{', r'\}')}")  # a command, a variable or a template, whole
SAYS = re.compile(r"\$\{[\w.]+:?\?(?:[^{}\n]|\{[^{}\n]*\})*+\}")  # a shell's variable with what it says when it has no value, where a quote may stand alone
VARIABLE, ITS_NAME = re.compile(r"\$[A-Za-z_]\w*"), re.compile(r"\$\{[\w.]*\Z")  # a shell's variable with no braces; and what stands before a key that is the end of one's name
AFTER_AT = re.compile(r"@[^\s\"'$]*")  # what a URL has after its user and its password, up to another variable
RUN = re.compile(r"`[a-z][\w./-]*(?:[ \t][^`\n]*)?`")  # in a shell script, a command between backticks: a program's name opens it
READ_ENDS, WORD_ENDS = re.compile(r"[}\],;&|)]*+(?:\s|$)"), re.compile(r"[;&|)]")  # what ends a value with no quotes: a blank, after a map's signs or none; in a shell script, its own signs too
DEFAULTS = r"(?!env:)[\w.]+(?>:[-=]?|[-=])(?!\?)"  # in a ${ }, a name and what opens its default: a shell's :- or =, or the colon alone of a properties file; ${env:X} reads a variable, and :? a message
OPTION, APART = r"(?<![\w-])", r"(?:[ \t=]|\\\n)"  # an option's left edge; and what parts it from what it is given, a bar at the line's end among it
SIGNED = (r"(?<![A-Za-z0-9!#%^*~+&])(?=[A-Za-z0-9!#%^*~+&]{8})[!#%^*~+&]*+(?>(?:[A-Z][!#%^*~+&]*+)?(?:[a-z][!#%^*~+&]*+)++"  # in what a command is given, DRAWN's changes
          r"|(?:[A-Z][!#%^*~+&]*+)++|(?:[0-9][!#%^*~+&]*+)++){4}")  # are counted over these signs too, as a password manager draws them; never in a URL, whose field may hold a !
QUOTED = (r"\"(?:[^\"\\\n]|\\.)*+\"|'[^'\n]*+'|\\{1,7}\"(?:[^\"\\\n]|\\[^\"\n])*+\\{1,7}\"|\\{1,7}'(?:[^'\\\n]|\\[^'\n])*+\\{1,7}'"  # a shell's text, its quotes escaped or not
          r"|\\[^\n]|\$\([^()\n]*+\)")  # an escaped character, or a command inside
TOLD = re.compile(rf"(?:\b(?:echo|printf)|passwd)\b((?:{QUOTED}|\\\n|[^|;&)\n\"'\\])*+)"  # what a command prints or hashes, all its arguments; what an option named as a key is
                  rf"|(?:{OPTION}--?[\w-]*?(?i:{KEY}){APART}++|<<<[ \t]*+)((?:{QUOTED}|[^\s|;&)\"'\\])++)")  # given; and what it reads on its input
UNWRITTEN = re.compile(r"\\(?P<kept>[^\w\s\"'])|[ \t]-\w+|\$(?:\w+|\{[^{}\n]*\}|\([ \t]*(?:echo|printf)\b|\([^()\n]*\))|%\w|\\\w|[\s\"'`\\]")  # of those, what no one wrote there: options, variables, commands
GIVES = re.compile(OPTION + r"(?:-[A-Za-z]{0,6}u|--?user)" + APART + r"*+\\{0,7}[\"']?[^\s\"':=/]{1,64}:(?!//)\\{0,7}[\"']?[^\s\"'$\\]|(?i:bearer) +[^\s\"'$<{`]|"  # a user's pair, a bearer's token,
                   + SIGNED + r"|\$\{" + DEFAULTS + r"(?!\$)[^}\n]{8,}")  # a drawn value, and a default
GIVEN = re.compile(r"(?i:" + KEY + r")(?:\\{0,7}[\"'])?\]?[ \t]*(?::=|=>|[:=>]|(?P<argument>,|(?<=[ \t])))(?P<gap>[ \t]*)"  # a key inside a read, its sign, a tag's end or none, and what comes next: a text,
                   r"(?=(?P<opens>(?P<bars>\\{1,7})?(?P<oq>[\"']))(?P<said>(?:(?!(?P=oq))[^\\\n]|(?(bars)\\[^\"'\n]|\\[^\n])){8,}+)|(?P<bare>[^\s\"'$`|;&)\\{}<>][^\"'\n]{0,64}))")  # or words
QUOTES, FILE = re.compile(r"\\{0,7}[\"']"), re.compile(r"/|\.\w{1,5}\Z")
APIECE = re.compile(r"(?:[^\s\"'`|;&)\\{}<>]|\\[^\n])+")  # one word of a command, a sign escaped in it
PIECES = re.compile(r"(?P<text>\"(?:[^\"\\\n]|\\.)*+\"|'[^'\n]*'|`[^`\n]*`)|(?P<word>[\w.$][\w.$-]*)|\|\||&&|[!=]=|\S")  # what a template is made of
ALTERNATIVES = frozenset(("||", "&&", "?", ":", "|", "else"))  # what a value of its own comes after
GIVEN_BACK = frozenset("or default d coalesce ternary b64enc quote squote print htpasswd bcrypt".split())  # a function whose text is the value itself
NAME_ASKED = frozenset(("{ lookup query include template tpl index get env expandenv file templatefile glob required fail eq ne haskey secret vault split splitlist "
                        "trimprefix trimsuffix trimleft trimright trimall hasprefix hassuffix contains date strftime").split())  # one that asks for a name, a path or a message; and a map's key
NOT_A_VALUE = re.compile(r"[ \t]*(?:[!=]=|[<>%]|\|[ \t]*format\b|(?:is[ \t]+)?(?:not[ \t]+)?in\b)")  # right after a text: what compares it, or fills its fields
AFTER_TEXT = re.compile(r"[ \t]+(?:(?:[+%.?:]|&&?|\|\|?|[!=]=|<<)[ \t]|[A-Za-z_$][\w.$]*[ \t]*[;,)])")  # code, right after the quote that ends a text
OPENS_OR_CLOSES = re.compile(r"\\[^\n]|(?<=[A-Za-z])'(?:s|t|re|ve|ll|d|m)\b|[\"']")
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
DEFAULT = re.compile(r"\$\{" + DEFAULTS + r"([^{}\n]*)\}")
DEFAULTED = re.compile(r"\$\{" + DEFAULTS + r"(?!\$)")
FIELD = re.compile(r"[Pp](?<![\w.-].)(?i:assword|asswd|wd)[ \t]*=[ \t]*(?P<field>[^\s;&\"'`<>\\]{8,}+)")  # a password in a connection string, with no quotes of its own
BESIDE = re.compile(r"(?i)(?<![\w.-])(?:server|data source|host(?:addr|name)?|addr(?:ess)?|user(?: ?(?:id|name))?|uid|dbname|database|initial catalog|port|endpoint)"
                    r"[ \t]*=[ \t]*[^\s;&]|jdbc:|://")  # what says that a text is one
ENDS = re.compile(r"[\"'`\n()]|,(?!\d)")  # what ends one: a quote, a line's end, a call's bracket or its comma, never a port's
UNNAMED = re.compile(r"\d|[^\w.,)-]")  # what a password holds, and no name, marker or word does: a digit, or a sign
CALLED = re.compile(r"[\w.]+\([^()]*\)?[,);]*\Z")  # a call, as SHA2(?,256)
OWN = ((re.compile(r"(?:Account|SharedAccess)Key=(?!Eby8vdM02xN|C2y6yDjf5/)(?P<field>[A-Za-z0-9+/]{43,88}={1,2})"), ""),  # Azure's keys, by their size and their end, but the two that Microsoft publishes for its emulators; and, in the file of a tool, by
       (re.compile(r"(?m)_auth[ \t]*=[ \t]*\"?(?P<field>[A-Za-z0-9+/]{8,}={0,2})\"?[ \t]*\r?$"), ".npmrc"),  # its name's end, what stands under its own key: npm's user and password,
       (re.compile(r"(?i)(?:^|\s)password\s+(?P<field>\S{8,})"), "netrc"))  # and .netrc's password, which has no sign
NAMED = re.compile(r"(?i:[\w.-]*(?:pass|" + KEY + "))")  # a key's name, where a value would stand
KEY_ALONE, PLACED = re.compile(r"(?i:pass|" + KEY + ")"), re.compile(r"(?i:change_me|pass|" + KEY + ")")  # a key's word; and what an example writes in a password's place besides
ENV_FILE = re.compile(r"(?i)\.env(?:\..+)?")
ENV_EXAMPLE = re.compile(r"(?i)\.env\.(?:example|sample|template)")
MINIMUM = 8  # a password's literal value, in characters


def literal(value):
    """A value that blocks: 8 characters or more, and not, as a whole, a read, a placeholder or a marker."""
    return len(value) >= MINIMUM and PASSES.fullmatch(value) is None


def unquoted_counts(place, path):
    """A content of a configuration file or a shell script, where an unquoted value is a literal (decision 53)."""
    name = path.rsplit("/", 1)[-1].lower()
    return place == "content" and (name.startswith(".env") or name.endswith(CONFIGURATION + SHELL + KEPT))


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
        return re.compile(rf"((?:(?!{quote}#)[^\n]){{0,256}}+){quote}#")  # bounded, since each one that nothing closes would read the line again
    if bars:  # a quote with fewer bars ends the text that holds this one, and one with more is the value's own
        return re.compile(rf"((?:[^{quote}\\\n]|\\++(?!{quote})|\\{{{bars + 1},}}+{quote})*+)\\{{{bars}}}{quote}")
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


def written(said):
    """Of what a command is given, the characters written there: no quote, option, variable nor other command; between single quotes, a $ is itself."""
    return UNWRITTEN.sub(lambda m: "_" if m["kept"] else "", re.sub(r"'[^'\n]*'", lambda m: m[0].replace("$", "_"), said))


def plain(m):
    """Whether what follows a key is what v1.0.0 read: its sign, then a quote, with nothing between them."""
    return m["opens"] in ('"', "'") and not (m["wrap"] or m["prefix"] or m["hash"] or m["typed"])


def holds_a_key(value):
    """Whether a text holds a key of its own with a literal, which v1.0.0 stopped by itself and goes on stopping, by the same excerpt."""
    return any(plain(m) and (said := PLAIN[m["opens"]].match(value, m.end())) and literal(said[0][:-1]) for m in CODED.finditer(value))


def holds_a_literal(text, start, end):
    """Whether a read holds a literal, which counts as a value does: in a command, what it prints, hashes, reads on its input or is given by a key's name; in
    a template, any text but a key's name or a path where one is asked for. In doubt, it does."""
    default = DEFAULTED.match(text, start, end)
    if default and end - 1 - default.end() >= MINIMUM:
        return True  # read whole, since it may have braces of its own
    if GIVES.search(text, start, end) or any(literal(written(m[1] or m[2] or "")) for m in TOLD.finditer(text, start, end)):
        return True
    seen, at = collections.Counter[str](), start  # the quotes before a place: an odd number of one kind leaves a text open
    for m in GIVEN.finditer(text, start, end):
        if (m["bare"] or "").startswith("?") and ITS_NAME.search(text, max(start, m.start() - 100), m.start()):
            continue  # what a shell's variable says when it has no value
        place = m.start("opens" if m["opens"] else "bare")
        seen.update(QUOTES.findall(text, at, place))
        at = place
        if m["opens"] and seen[m["opens"]] % 2 == 0 and literal(m["said"]) and (m["argument"] is None or not FILE.search(m["said"])):
            return True  # after a key, a quote that opens a text, never the one that closes grep's; and, where the key is an argument of its own, no file's name
        if m["argument"] is not None:
            continue
        if m["bare"] and any(n % 2 for n in seen.values()) and m["bare"][0].isalnum() and len(m["bare"].rstrip()) >= MINIMUM:
            return True  # words in the same text as their key, as in a header
        word = APIECE.match(m["bare"] or "")
        if word and literal(written(word[0])) and (not m["gap"] or word[0][0].isalnum() and not FILE.search(word[0])):
            return True  # or one word glued to its sign; or apart from it, when it is no file's name
    return text.startswith(("${", "{{"), start) and holds_a_text(text, start, end)


def gives(text, start, end):
    """Whether a shell's variable gives a literal when it has no value, from what follows its colon or its = to its brace: its default is one, or a read that holds one;
    and what it says, after a ?, when a key of its own there is given one."""
    says, at = text[start] == "?", start + (text[start] in "-+?")
    return not says and literal(text[at:end]) or (says or text[at] == "$") and holds_a_literal(text, at, end)


def texts(text, start, end, passed=False):
    """A template's texts, each with what it is given to: a function's name; nothing, where a value stands, as at the expression's start and in an alternative; `[`,
    an index; `{`, a map's key; or `==`, a comparison. And with the commas before it there, and whether an index is open around it. Where v1.0.0 stops
    the template, a call or a keyword of its own starts anew, whatever the function around it asks for. By one walk, a piece at a time."""
    given, base, commas, picks, name, end_before = "", "", 0, False, "", -1
    around: list[tuple[str, str, int, bool]] = []  # the same of each bracket still open
    for m in PIECES.finditer(text, start + 3 if text.startswith("${{", start) else start + 2, end):
        piece = m[0]
        if m["text"]:
            yield m, given, commas, picks
        elif piece in ("(", "[", "{"):
            around.append((given, base, commas, picks))
            if piece == "{" or name and end_before == m.start():  # a map; or a name, or what a call gave back, glued to it
                base = piece if piece != "(" else name
            else:
                base = given if passed and given not in GIVEN_BACK else ""
            given, commas, picks = base, 0, picks or base == "["
        elif piece in (")", "]", "}"):
            given, base, commas, picks = around.pop() if around else (given, base, commas, picks)
        elif piece == ",":
            given, commas = base, commas + 1
        elif piece.lower() in ALTERNATIVES or piece == "=" and (given == "{" or not passed):
            given = ""
        elif piece in ("==", "!="):
            given = "=="
        elif piece in ("or", "and"):
            given = "or"  # Go's own function, or Jinja's sign
        elif m["word"] and not given:
            given = piece.lower().rpartition(".files.")[2]  # Helm's .Files.Get, or a name with no function's place: a variable's
        name, end_before = piece.lower() if m["word"] or piece in (")", "]") else "", m.end()


def holds_a_text(text, start, end, passed=False):
    """Whether a template holds a text that counts as a value, its own variables apart. Where a name is asked for, a key's name and a path do not count; the third
    argument of Terraform's lookup is its default. Where v1.0.0 lets the template pass, a text counts in a value's place alone, and what an example writes there does not, nor what stands between backticks."""
    for m, given, commas, picks in texts(text, start, end, passed):
        said = m[0][1:-1]
        if given in ("[", "==") or passed and m[0][0] == "`" or not literal(re.sub(r"\$\{[^{}\n]*\}", "", said)):
            continue
        if passed:
            if (not given or given in GIVEN_BACK) and not picks and not NOT_A_VALUE.match(text, m.end()) and not PLACED.fullmatch(said):
                return True
        elif given not in NAME_ASKED or given == "lookup" and commas > 1 and text[start] == "$" or not (NAMED.fullmatch(said) or FILE.search(said)):
            return True
    return False


class Line:
    """The line where a key stands, kept from one key to the next, so that a line full of keys is walked once: where it starts and ends, whether a
    quote is open before a place in it, and whether a command that goes on in the next lines holds a literal, in it or in them."""

    def __init__(self, text):
        self.text, self.start, self.end, self.last, self.held = text, 0, -1, -1, None
        self.counted, self.open = 0, ""

    def move(self, at):
        if at > self.end:
            self.start, self.end = self.text.rfind("\n", 0, at) + 1, self.text.find("\n", at) % (len(self.text) + 1)
            self.counted, self.open = self.start, ""
        if at > self.last:
            self.last, self.held = self.end, None

    def opened(self, quote, at):
        """Whether a text between these quotes is open at a place: an escaped quote, an apostrophe and a quote inside a text of the other kind open and
        close none."""
        for m in OPENS_OR_CLOSES.finditer(self.text, self.counted, at):
            if len(m[0]) == 1:
                self.open = "" if self.open == m[0] else self.open or m[0]
        self.counted = at
        return self.open == quote

    def goes_on(self, at):
        """Whether the line ends in a bar, with no literal from the first command that this is asked of to the last line that it goes on to."""
        if self.held is None:
            bar = self.text[self.end - 1:self.end] == "\\"
            while self.last < len(self.text) and self.text[self.last - 1:self.last] == "\\":
                self.last = self.text.find("\n", self.last + 1) % (len(self.text) + 1)
            self.held = not bar or holds_a_literal(self.text, at, self.last)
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
            if plain(m):
                span, at = self.between_quotes(m, line, shell)
            elif m["opens"]:
                span = self.opened(m, name.endswith(BACKTICKED))
                at = span[1] if span else m.end()
            else:
                span, at = self.unquoted(m, line, shell)
            if not span and text.startswith(("{{", "${{"), m.end()) and (read := READ.match(text, m.end())) and holds_a_text(text, m.end(), read.end(), passed=True):
                span, at = read.span(), read.end()  # a template that v1.0.0 lets pass, whole
            if span:
                hits.append(Hit(span[0], span[1], self.type))
        if place == "path":
            return hits
        starts = [hit.start for hit in hits]
        return hits + [Hit(start, end, self.type) for start, end in (*self.own(text, name), *self.connected(text))
                       if (n := bisect.bisect_right(starts, start)) == 0 or hits[n - 1].end <= start]

    def own(self, text, name):
        """What stands under a key that no name of the rule's takes: Azure's two, in any file, and those of a tool's own file (decision 183)."""
        return [m.span("field") for rule, ending in OWN if name.endswith(ending) for m in rule.finditer(text)
                if literal(m["field"]) and not NAMED.fullmatch(m["field"])]

    def connected(self, text):
        """A password inside a connection string that a text holds, which another field beside it says that it is (decision 183). It counts when it is no field, no
        path, as a shell's PWD, no parameter, as SQL's :name, @name and ?, no call and no name."""
        end, beside = -1, False
        for m in FIELD.finditer(text):
            field, at = m["field"], m.start("field")
            if not literal(field) or field[0] in "$%*#{[/~:@?(" or not UNNAMED.search(field) or CALLED.match(field) or NAMED.fullmatch(field.strip("_")):
                continue
            if at >= end:  # one look for each string, however many fields it has
                start = max(0, at - 500)
                start = max((cut.end() for cut in ENDS.finditer(text, start, m.start())), default=start)
                cut = ENDS.search(text, at)
                end = cut.start() if cut else len(text)
                beside = BESIDE.search(text, start, end) is not None
            if beside:
                yield m.span("field")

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
        longer = closing(quote, "").match(text, start) if text[end - 1:end] == "\\" and (quote == '"' and end - start < MINIMUM or text[end + 1:end + 2] not in ("", *" \t\n,;)]}")) else None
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
        filled = "f" in prefix or "$" in prefix and m["vq"] != "'"  # a text whose fields a program fills
        if m["opens"][0] == "\\" and FIELDS.fullmatch(value) and not DRAWN.search(value):
            return None  # a field alone, in a text that holds JSON
        if not literal(value) or AFTER_TEXT.match(text, start) or value.startswith(("$(", "${", "{{")) or filled and re.search(r"\{[^{}\n]*\}", value) or m["vq"] == "`" and "${" in value:
            return None  # the end of a text, a read, whole or cut at a quote inside it, or a text with a field
        if holds_a_key(value) or "r" in prefix and PATTERN.search(value) or m["typed"] and its_own_name(m["name"], value, re.search(r"\bFinal\b", m["typed"])):
            return None
        return start, start + len(value)

    def ends(self, text, at, line, key, shell):
        """Whether a value with no quotes ends at a place: what is glued there, a text between quotes too, is still the value; but for the quote that closes
        a text opened before the key, or a break written in one."""
        return READ_ENDS.match(text, at) or shell and WORD_ENDS.match(text, at) or (
            line.opened(text[at], key) if text[at] in "\"'" else re.compile(r"\\[nrt]").match(text, at) and line.opened('"', key))

    def unquoted(self, m, line, shell):
        """A value with no quotes, in a configuration file or a shell script: v1.0.0's, up to the first space or quote."""
        text, start = m.string, m.end()
        own = (READ.match(text, m.start() - 2) or SAYS.match(text, m.start() - 2)) if text.startswith("${", max(0, m.start() - 2)) else None  # the key is a variable's own name: its default counts alone, up to its brace
        if own and not gives(text, start, own.end() - 1) and (self.ends(text, own.end(), line, m.start(), shell) or (host := AFTER_AT.match(text, own.end())) and not DRAWN.search(host[0])):
            return None, own.end()
        read = READ.match(text, start) or shell and ASSIGNS.fullmatch(text, line.start, m.start()) and RUN.match(text, start)
        read = read or SAYS.match(text, start)
        if read and self.ends(text, read.end(), line, m.start(), shell) and not holds_a_literal(text, start, read.end()):
            return None, read.end()
        if text.endswith(("://", "://$"), 0, m.start()):  # a URL whose user is named as a key: when its password is a variable, whole, the URL's own rule reads the two
            given = VARIABLE.match(text, start) or read and not holds_a_literal(text, start, read.end()) and read
            if given and text.startswith("@", given.end()):
                return None, given.end()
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
        whose user has a default too, when it is a literal that is neither a key's word alone nor written twice there, since v1.0.0 stops it there."""
        user, loose = m["user"], m["open"] is not None
        password = m["open"] if loose else m["password"]  # None in a URL with a user alone
        defaults, others = (collections.Counter(DEFAULT.findall(part or "")) for part in (password, user))  # each one judged once, however often it stands there
        times = defaults + others + collections.Counter([user])

        def counts(value, least=1):
            return DRAWN.search(value) or not loose and ":" in user and len(value) >= least and not PASSES.fullmatch(value) and not KEY_ALONE.fullmatch(value) and times[value] == 1
        if password is not None:
            fields = FIELDS.fullmatch(password) or loose and re.search(r"\w", CLOSED.sub("", password)) is None
            passes = PASSES.fullmatch(password) or fields and not DRAWN.search(password) or loose and NAMED.fullmatch(password)
            if not passes or any(counts(value, MINIMUM) for value in defaults):
                return m.end() - 1 - len(password)
        if ":" in user and any(counts(value, MINIMUM) for value in others):
            return m.start("user") + user.index(":") + 1
        return m.end() - 1 - len(password) if password and any(map(counts, defaults)) else None  # a default under 8 characters is a password too, as one written whole is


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
