"""The forms that v1.1's rules gain, and the ones that stop alarming (the expectation of P12; decisions 163 to 168): a row a form, searched by every
rule through the engine, as the kit searches it. In a form, a mark between < and > stands for a value that the case draws when it runs, or for the signs
that would make the line itself one that the rules look for: <at> an at sign, <u> what follows a URL's scheme, <sk> a token's prefix. A row that blocks
names its excerpt too, over which an exception's sha256 is taken (PLAN.md, 2.7), and nothing else may be found; a failure shows no value.
"""
import ast
import hashlib
import json
import random
import re
import string
import subprocess
import time
import uuid
from collections import Counter
from pathlib import Path

import pytest

from evaluation import digits, filler, planted
from privacy_kit import cli, engine, rules, terms
from privacy_kit.engine import Engine
from privacy_kit.findings import Hit
from repos import ENVIRONMENT, git, made
from venvs import make_venv

SRC = Path(__file__).resolve().parent.parent / "src" / "privacy_kit"
HEX, BAR = "0123456789abcdef", "\\"  # a case's name holds no bar, which pytest would double in its id


def of(alphabet, size):
    return lambda g: "".join(g.choice(alphabet) for _ in range(size))


MARKS = {
    "K": lambda g: "pass" + "word", "T": lambda g: "tok" + "en", "S": lambda g: "sec" + "ret", "W": lambda g: "pw" + "d", "A": lambda g: "api" + "_key",  # the keys, one letter each
    "at": lambda g: "@", "u": lambda g: "://", "minus": lambda g: "-", "sk": lambda g: "sk-", "ghs": lambda g: "ghs_", "xoxb": lambda g: "xoxb-",
    "v": planted.secret, "Word": lambda g: filler.word(g, (5, 6)).title() + filler.word(g, (5, 6)).title(), "b64": lambda g: "c2" + planted.secret(g)[:13] + "=", "words": lambda g: "-".join(filler.word(g) for _ in range(3)), "under": lambda g: "_".join(filler.word(g) for _ in range(2)),
    "jwt": lambda g: planted.app_token(g).split("_", 2)[2], "a24": lambda g: "x" + of(string.ascii_letters + string.digits, 23)(g), "a48": of(string.ascii_letters + string.digits, 48), "s22": of(string.ascii_letters + string.digits + "-_", 22),
    "h32": of(HEX, 32), "h64": of(HEX, 64), "d8": lambda g: planted.number(g, 8, "123456789"), "uuid": lambda g: str(uuid.UUID(int=g.getrandbits(128))),
    "mail": planted.email, "link": lambda g: planted.email(g).replace("@", "%40"), "json": lambda g: planted.email(g).replace("@", "\\u0040"),
    "twice": lambda g: planted.email(g).replace("@", "\\\\u0040"), "html": lambda g: planted.email(g).replace("@", "&#64;"), "w": filler.word,
    "plus": lambda g: planted.email(g).replace("@", "%2B" + filler.word(g) + "%40"), "dense": lambda g: filler.word(g) + "@" + "2x.com.br",
    "id": lambda g: planted.meta_id(g, False), "parent": lambda g: planted.meta_id(g, True), "phone": lambda g: "55119" + of("2345678", 8)(g),
    **{f"n{size}": lambda g, size=size: planted.number(g, size, "123456789") for size in (10, 14, 15, 20, 44, 128, 129)},
    "cpf": lambda g: "{}{}{}.{}{}{}.{}{}{}-{}{}".format(*planted.cpf(g)), "cnpj": lambda g: planted.formatted_cnpj(planted.cnpj(g, False)), "tel": lambda g: planted.phone(g, 0), "home": lambda g: planted.home_path(g, "/home").rsplit("/", 1)[0],
    "cpf11": lambda g: planted.bare_11(g, "cpf"), "tel11": lambda g: planted.bare_11(g, "phone"), "cnpj14": lambda g: planted.cnpj(g, False), "short": lambda g: "a" + "@" + "b.co",
    **{f"{folder}{bars}": lambda g, folder=folder, bars=bars: ("C:", "Users", folder)[0] + "".join("\\" * bars + part for part in ("Users", folder))
       for folder in ("nina", "tiago", "rita", "fabio", "vera") for bars in (1, 2)}, "small": lambda g: "c:" + "\\" + "users" + "\\" + "nina",  # folders whose names start as an escape does
    "ghp": lambda g: planted.token(g, "ghs_").reveal(), "aws": lambda g: "AKIA" + of(string.ascii_uppercase + "234567", 16)(g),
}


def filled(case, form):
    """The form with each of its marks in its value, drawn by the case and the mark, so that a form and its excerpt hold the same one; a digit after a
    mark's name draws another. What is no mark stays, as a placeholder does."""
    def one(found):
        mark = found[1] if found[1] in MARKS else found[1].removesuffix("2")
        return MARKS[mark](random.Random(f"P12:{case}:{found[1]}")) if mark in MARKS else found[0]
    return re.sub(r"<(\w+)>", one, form)


@pytest.fixture(scope="module")
def searched():
    """What every rule finds in a form, as {(a type, whether its excerpt is the row's)}; or why the search did not end."""
    with Engine(list(cli.RULES)) as searcher:
        def search(case, file, form, excerpt="", place="content"):
            text = filled(case, form)
            hits, why = searcher.search(text, place, filled(case, file))
            return why or {(hit.type, text[hit.start:hit.end] == filled(case, excerpt)) for hit in hits}
        yield search


KINDS = {kind.split("_")[0]: kind for kind in ("url_credentials", "token", "email", "meta_user_id", "password_assignment", "cpf", "cnpj_numeric", "phone", "home_path")}  # a case's name starts with its rule's
ESCAPES = {"a break": "\\n", "a tab": "\\t", "a return": "\\r", "a return and a break": "\\r\\n", "a vertical tab": "\\v", "a form feed": "\\f", "a character in two digits": "\\x0a",
           "one in four": "\\u00a0", "a link's space": "%20", "a break in JSON inside JSON": "\\\\n"}
DECORATORS = {"Python": "<at>pytest.fixture", "a route": '<at>app.route("/x")', "TypeScript": "<at>core.Component({", "Java": "<at>Builder.Default", "Razor": "<at>Model.Title"}
TYPED = {  # PA1 and PA2: a type between the key and its sign
    "a type": ("a.py", '<K>: str = "<v>"'), "a union": ("a.ts", "let <T>?: string | null = '<v>'"), "a type in brackets": ("a.py", '<A>: Optional[Union[str, bytes]] = "<v>"'),
    "an array's type": ("a.rs", 'const <S>: &[u8; 32] = b"<v>";'), "a reference": ("a.rs", "static <T>: &'static str = \"<v>\";"), "a space before the colon": ("a.kt", 'val <K> : String = "<v>"'),
    "a class's parameter": ("a.kt", 'class Login(val <K>: String = "<v>")'), "a second parameter": ("a.py", 'def f(<T>: str, <K>: str = "<v>"):'),
    "after a one-line if": ("a.py", 'if debug: <K>: str = "<v>"'), "Go's": ("a.go", '\t<K>       string = "<v>"'), "SQL's": ("a.sql", "  v_<K> VARCHAR2(30) := '<v>';"),
    "Visual Basic's": ("a.vb", 'Dim <K> As String = "<v>"'), "C#'s property": ("a.cs", 'public string <K> { get; set; } = "<v>";'), "C's array": ("a.c", 'static char <K>[32] = "<v>";'),
}
BODIES = {  # PA13: a one-line statement up to its colon, which is no type's; a row a word that opens one
    "if": "if <T>", "elif": "elif <K>", "while": "while not <T>", "for": "for one in <T>", "with": "with lock as <T>", "async for": "async for one in <T>", "except": "except Invalid<T>", "class": "class <T>",
    "case": "case <K>", "case, quoted": 'case "<K>"', "Visual Basic's case": "Case <T>", "Pascal's case": "case x of <T>", "if with brackets": "if ready(f(x)) and y[1:2] and <S>", "if after an else": "else: if <T>",
}
OPENED = {  # PA3 to PA5: what opens the value is no plain quote
    "bytes": ("a.py", '<S> = b"<v>"'), "raw": ("a.py", "<S> = r'<v>'"), "a text with no field": ("a.py", '<K> = f"<v>"'), "SQL Server's N": ("a.sql", "CREATE LOGIN app WITH <K> = N'<v>';"),
    "C++'s L": ("a.cpp", 'auto <K> = L"<v>";'), "C#'s @": ("a.cs", 'var <K> = @"<v>";'), "bash's $": ("a.sh", "<K>=$'<v>'"), "Rust's raw text": ("a.rs", 'let <S> = r#"<v>"#;'),
    "a parenthesis": ("a.py", '<K> = ("<v>")'), "Go's bytes from a text": ("a.go", 'var jwt_<S> = []byte("<v>")'), "Rust's string from a text": ("a.rs", 'let <K> = String::from("<v>");'),
    "three quotes": ("a.py", '<K> = """<v>"""'), "three quotes in TOML": ("a.toml", '<K> = """<v>"""'), "a backtick in JavaScript": ("a.js", "const <S> = `<v>`;"),
    "a backtick in Go": ("a.go", "var <S> = `<v>`"), "a notebook": ("a.ipynb", '"<A> = \\"<v>\\"\\n",'), "JSON inside JSON": ("a.json", '"body": "{\\"<K>\\": \\"<v>\\"}"'),
    "JSON inside JSON, twice": ("a.json", '"log": "{\\\\\\"<K>\\\\\\": \\\\\\"<v>\\\\\\"}"'),
}
SECOND = {  # PA6 and PA7: a key that another one hid
    "a second key with no space": ("a.js", 'f(<K>:n,<T>:"<v>")'), "the same in an object": ("a.min.js", 'x={<K>:a,<T>:"<v>"}'), "the same in a configuration file": ("a.ini", '<W>=1,<W>="<v>"'), "a block after an if": ("a.ts", 'if (!cfg) { const <K>: string = "<v>"; }'),
    "a block after a for": ("a.swift", 'for _ in 0..<1 { let <T>: String = "<v>" }'), "a class's block": ("a.kt", 'class Conf { val <K>: String = "<v>" }'),
    "a key after a text that ends in one": ("a.json", '{"msg": "set the <K>: ", "<K>": "<v>"}'),
    "the same key on both sides": ("a.py", 'if not <K>: <K> = "<v>"'), "another key in an elif": ("a.py", '    elif not <T>: self.<K> = "<v>"'),
    "the same key in a notebook": ("a.ipynb", '    "if not <T>: <T> = \\"<v>\\"\\n",'), "a key that reads as a type, in an if's body": ("a.py", 'if not <K>: Db<K> = "<K>"', "<K>"),
    # near a word that opens a statement, and still a type's colon
    "a property after a bracket": ("a.ts", 'if (x) <K>: string = "<v>"'), "a class's property": ("a.ts", 'class Conf { <K>: string = "<v>" }'), "a case class's parameter": ("a.scala", 'case class Login(<K>: String = "<v>")'), "a declaration after an if": ("a.scala", 'if x then val <K>: String = "<v>"'),
    "a statement past 200 characters": ("a.py", "if " + 40 * "ready " + 'and <T>: Label = "<v>"'), "a var after an if": ("a.ts", 'if (x) var <K>: string = "<v>";'), "prose, then a typed key": ("a.md", 'for the <K>: str = "<v>"'),
}
BLOCKS = {
    **{f"password, {name}": (file, form, *(excerpt or ["<v>"])) for name, (file, form, *excerpt) in {**TYPED, **OPENED, **SECOND}.items()},
    "password, a common word under a type": ("a.py", 'db_<K>: str = "<K>"', "<K>"),
    "password, a constant whose value is not its name": ("a.py", 'CONF_REFRESH_<T>: Final = "<words>"', "<words>"),
    "password, a constant whose name ends inside the value's word": ("a.py", 'CONF_REFRESH_<T>: Final = "fresh_<T>"', "fresh_<T>"),
    "password, its own name with no type": ("a.py", '<K> = b"<K>"', "<K>"),
    "password, braces in a text with no fields": ("a.py", '<K>: str = "a{b}<v>"', "a{b}<v>"),
    "password, an escaped quote in a notebook's": ("a.ipynb", '"<A> = \\"<v>\\\\\\"<v2>\\"\\n",', '<v>\\\\\\"<v2>'),
    "password, an escaped quote early": ("a.py", '<K> = "a\\"<v>"', 'a\\"<v>'),
    **{f"password, as before: {name}": row for name, row in {  # PA8: what a reader could take for a read, or for a text's end, with v1.0.0's excerpt
        "a space first": ("a.py", '<K> = " <v>"', " <v>"), "a space first, after another text": ("a.json", '{"user": "ana", "<K>": " <v>"}', " <v>"),
        "an open command": ("a.py", '<K> = "$(<v>"', "$(<v>"), "an open command in words": ("a.py", '<K> = "$(<words>"', "$(<words>"), "an open template": ("a.yaml", '<K>: "{{<v>"', "{{<v>"),
        "an open variable": ("a.ini", "<K>=${<v>", "${<v>"), "backticks in an example's env file": (".env.example", "DB_<K>=`<v>`", "`<v>`"),
        "words between them": (".env.example", "DB_<K>=`<words>`", "`<words>`"), "backticks in a configuration": ("a.yaml", "<K>: `<v>`", "`<v>`"),
        "backticks in a shell script": ("a.sh", "<K>=`<Word>`", "`<Word>`"), "backticks inside quotes": ("a.py", '<K> = "`<v>`"', "`<v>`"),
        "a space first, after an odd quote": ("a.md", 'it said "wrong; <K> = " <v>"', " <v>"), "the same in words": ("a.md", 'it said "wrong; <K> = " <words>"', " <words>"),
        "a space and a sign first": ("a.py", '<K> = " + <words>"', " + <words>"), "a read and a literal": ("a.sh", '<K>="$(cat f)<words>"', "$(cat f)<words>"),
        "a read and a literal with no quotes": ("a.sh", "<K>=$(kubectl get x)<words>", "$(kubectl"),
        # PA9: a literal inside a command, with v1.0.0's excerpt, cut where it cut it
        "a literal that a command prints": ("a.sh", '<S>="$(echo -n "<words>" | base64)"', "$(echo -n "), "one that it hashes": ("a.sh", "<K>=$(openssl passwd -6 <words>)", "$(openssl"),
        "a user's pair": ("a.sh", '<T>="$(curl -s -u "app:<words>" x)"', "$(curl -s -u "), "a bearer's": ("a.sh", '<T>="$(curl -H "Authorization: Bearer <words>" x)"', "$(curl -H "),
        "a drawn one": ("a.sh", "<K>=$(openssl enc -k <v> x)", "$(openssl"), "one after an option named as a key": ("a.sh", '<T>="$(mycli login --<K> "<words>")"', "$(mycli login --<K> "),
        "the same with no quotes": ("a.sh", "<T>=$(mycli --db-<K>=<words> show)", "<words>"), "the command's own variable": ("a.sh", '<T>="$(PG<K>="<words>" psql -h db)"', "$(PG<K>="),
        # PA9 again: a key of its own inside the read, its literal right after it, which class 13 leaves out
        "JSON in a command": ("a.sh", """<T>="$(curl -d '{"<K>": "<words>"}' https<u>h.test/x)\"""", "$(curl -d '{"), "an object in Terraform": ("a.tf", '<S> = "${jsonencode({<K> = "<words>"})}"', "${jsonencode({<K> = "),
        "an object in a template": ("a.yaml", """<T>: "{{ fetch({'<K>': '<words>'}) }}\"""", "{{ fetch({'<K>': '<words>'}) }}"), "a bare word after an option": ("a.sh", '<T>="$(longcommand --<K> <words> "x")"', "$(longcommand --<K> <words> "),
        "words in a header": ("a.sh", '<T>="$(curl -H "X-Auth-<T>: <w> <w2>" https<u>h.test/x)"', "$(curl -H "), "words in a form's body": ("a.sh", '<T>="$(curl -d "<K>=<w> <w2>&u=x" https<u>h.test/x)"', "$(curl -d "),
        "a word glued to its colon": ("a.tf", '<T> = "${functions("x", <K>:<words>)}"', "${functions("), "a key as an argument": ("a.sh", '<T>="$(longcommand set "<K>" "<words>")"', "$(longcommand set "),
        "a key as an argument, then a comma": ("a.tf", '<T> = "${functions("<K>", "<words>")}"', "${functions("), "a tag in a command": ("a.sh", '<T>="$(curl -d "<<K>><words></<K>>" https<u>h.test/x)"', "$(curl -d "),
        # PA9 a third time, after the step's reviews: whatever else a command is told by a key's name and a sign, prints or reads, in the signs that a shell reads too
        "a key as an argument, then a comma, in a command": ("a.sh", '<T>="$(longcommand "<K>","<words>")"', "$(longcommand "), "words on a command's input": ("a.sh", '<K>="$(longcommand <<< "<words>")"', "$(longcommand <<< "), "a bare word there": ("a.sh", "<K>=$(longcommand <<< <words>)", "$(longcommand"),
        "a pair whose password is between quotes": ("a.sh", '<T>="$(longcommand <minus>u app:"<words>" x)"', "$(longcommand <minus>u app:"), "a pair after joined options": ("a.sh", '<T>="$(longcommand <minus>su "app:<words>" x)"', "$(longcommand <minus>su "),
        "a pair glued to its option": ("a.sh", '<T>="$(longcommand <minus>uapp:<words> "x")"', "$(longcommand <minus>uapp:<words> "), "an option of one bar": ("a.sh", '<T>="$(longcommand -<K> <words> "x")"', "$(longcommand -<K> <words> "),
        "a word apart from its colon": ("a.sh", "<K>=$(cmd <T>: <words>)", "<words>)"), "a word apart from its =": ("a.sh", "<K>=$(cmd x <T> = <words>)", "<words>)"), "a sign escaped in a word": ("a.sh", "<K>=$(cmd <T>=pa\\$\\$<words>)", "pa\\$\\$<words>)"),
        "an option in the next line": ("a.sh", '<K>=$(kubectl \\\n  --<T> "<words>")', "$(kubectl"), "two lines on": ("a.sh", "<K>=$(kubectl \\\n  -x \\\n  --<T> <words>)", "$(kubectl"), "an option's value in the next line": ("a.sh", "<K>=$(kubectl --<T> \\\n  <words>)", "$(kubectl"),
        "printed in the next line": ("a.sh", '<K>=$(longcommand; echo \\\n  "<words>")', "$(longcommand;"),
        "a shell's own signs, printed": ("a.sh", '<K>="$(echo -n "p;a|s&<words>" | base64)"', "$(echo -n "), "a $ between single quotes": ("a.sh", "<K>=$(/bin/echo 'pa$$<Word>')", "$(/bin/echo"), "an escaped $": ("a.sh", '<K>="$(echo -n "pa\\$\\$<Word>")"', "$(echo -n "),
        "an apostrophe in a text": ("a.sh", '<T>="$(longcommand --<K> "it\'s-<words>")"', "$(longcommand --<K> "), "an escaped quote in a text": ("a.sh", '<T>="$(longcommand --<K> "p\\"s-<words>")"', "$(longcommand --<K> "),
        "an escaped quote in a key's text": ("a.sh", '<T>="$(longcommand <K>="p\\"s-<words>")"', "$(longcommand <K>="), "escaped quotes around a header": ("a.sh", '<T>=`longcommand -H \\"X-<T>: <w> <w2>\\"`', "`longcommand"),
        "a sign that counts as one": ("a.sh", "<K>=$(/bin/echo pa\\$\\$w0rd1)", "$(/bin/echo"), "an apostrophe in the command's own variable": ("a.sh", '<T>="$(PG<K>="it\'s-<words>" psql -h db)"', "$(PG<K>="),
        "a key inside a text that reads as a file": ("a.sh", '<K>=$(cmd "<T>" "x <S>=<words> y.yaml")', "<words>"), "a second command, after one that holds none": ("a.sh", "<T>=$(kubectl \\\n  x)\n<K>=$(kubectl \\\n  --<T> <words>)", "$(kubectl"),
        "a password drawn with signs": ("a.sh", '<K>="$(longcommand -p "aB3!xY7&k" x)"', "$(longcommand -p "), "a printed command that prints": ("a.sh", '<K>="$(echo -n "$(echo <words>)")"', "$(echo -n "), "a function given a literal": ("a.tf", '<K> = "${base64encode("<words>")}"', "${base64encode("), "a template's or": ("a.yaml", '<K>: {{settings.x or "<words>"}}', "{{settings.x"),
        "a list in a template": ("a.yaml", "<K>: {{settings.of(['<words>'])}}", "{{settings.of(["), "a text of a template beside a key's name": ("a.tf", '<K> = "${lookup(local.x, "<K>", "<words>")}"', "${lookup(local.x, "),
        # PA10
        "a Kubernetes Secret's": ("a.yaml", "  <K>: <b64>", "<b64>"), "a last backslash where none escapes": ("a.sql", "SET <K> = '<v>\\';", "<v>\\"),
        "the same, then another text": ("a.sql", "SET <K> = '<v>\\', name = 'b';", "<v>\\"), "a plain quote": ("a.py", '<K> = "<v>"', "<v>"),
        "a JSON key": ("a.json", '{"<K>": "<v>"}', "<v>"), "an example's env file": (".env.example", "DB_<K>=<v>", "<v>"), "a password in words": ("a.py", '<K> = "<words>"', "<words>"),
        # PA18: a default inside a read, and backticks that no shell runs
        "a shell's default with a space, in YAML": ("a.yaml", "<K>: ${DB_PW:-correct horse}", "${DB_PW:-correct"), "the same in an env file": (".env.example", "<K>=${DB_PW:-correct horse}", "${DB_PW:-correct"),
        "the same in a script": ("a.sh", "<K>=${DB_PW:-correct horse}", "${DB_PW:-correct"), "a Helm template's default": ("a.yaml", '<K>: {{.Values.pw|default "<words>"}}', "{{.Values.pw|default"),
        "a template's default, a call": ("a.yaml", "<K>: {{pw|default('<words>')}}", "{{pw|default("), "Terraform's lookup": ("a.tf", '<K> = "${lookup(var.db, "pw", "<words>")}"', "${lookup(var.db, "),
        "Terraform's coalesce": ("a.tf", '<K> = "${coalesce(var.pw, "<words>")}"', "${coalesce(var.pw, "), "Terraform's try": ("a.tf", '<K> = "${try(var.db["pw"], "<words>")}"', "${try(var.db["),
        "Terraform's condition": ("a.tf", '<K> = "${var.pw != "" ? var.pw : "<words>"}"', "${var.pw != "), "a workflow's ||": ("a.yml", "<K>: ${{secrets.PW||'<words>'}}", "${{secrets.PW||"),
        "backticks in a script's comment": ("a.sh", "# <K>: `<words>`", "`<words>`"), "backticks in single quotes": ("a.sh", "<K>='`<words>`'", "`<words>`")}.items()},
    "password, a typed name": ("a.py", '<T>: Final[str] = "access_<T>"', "access_<T>"),  # PA14: a known false alarm
    **{f"url, {name}": ("a.txt", "u db<u>app:<v><at>" + host, "<v>") for name, host in {  # UR1: the password is written, the host is not
        "f-string": "{host}/x", "format": "{}:{}/x", "jinja": "{{ host }}/x", "braced": "${DB_HOST}:5432/x", "default": "${DB_HOST:-db}/x", "shell": "$DB_HOST/x",
        "command": "$(hostname)/x", "actions": "${{ secrets.HOST }}/x", "printf": "%s:%d/x", "named printf": "%(host)s/x", "ruby": "#{host}/x", "swift": "\\(host)/x",
        "placeholder": "<host>/x", "sed": "__HOST__/x", "socket": "/x?host=/cloudsql/y", "port alone": ":5432/x", "query alone": "?host=/tmp",
        "joined by +": '" + host', "joined by .": "' . $host", "joined in a shell": '"$DB_HOST/x'}.items()},
    "url, a user's default": ("a.yml", "u db<u>${U:-app}:<v><at>db.internal/x", "<v>"),  # UR2, and three rows more: what v1.0.0 stops
    "url, a drawn value in a field's braces": ("a.txt", "u db<u>app:{<v>}<at>db.internal/x", "{<v>}"),
    "url, a drawn default": ("a.yml", "u db<u>${U:-app}:${P:-<v>}<at>db:5432/x", "${P:-<v>}"),
    "url, a default in words": ("a.yml", "u db<u>${U:-app}:${P:-<words>}<at>db:5432/x", "${P:-<words>}"),
    "url, a field and words": ("a.txt", "u db<u>app:{x}<words><at>db.internal/x", "{x}<words>"),
    "url, a key's name before a host": ("a.md", "https<u>oauth2:TOKEN<at>git.internal/x", "TOKEN"),
    "url, a password with a comma": ("a.txt", "u db<u>app:<v>,<v2><at>db.empresa.com.br/x", "<v>,<v2>"),
    "url, a token as the user's default": ("a.sh", "git clone https<u>${GIT_USER:-<v>}<at>git.internal/x", "-<v>}"),
    "url, a token as a named user's default": ("a.sh", "git clone https<u>${GIT_USER:-<v>}:${P:-app}<at>git.internal/x", "-<v>}:${P:-app}"),
    "url, an at in the password": ("a.py", "u db<u>app:<v><at><v2><at>{host}/x", "<v>"),
    "url, in prose": ("a.md", "Use `https<u>oauth2:<v><at>`. Then clone.", "<v>"),  # UR3
    "url, a drawn default after a written user": ("a.yml", "u db<u>app:${P:-<v>}<at>db:5432/x", "${P:-<v>}"),
    "url, words joined by hyphens in the braces": ("a.txt", "postgres<u>admin:{<words>}<at>db", "{<words>}"),  # PA19
    "url, a name joined by a hyphen": ("a.txt", "postgres<u>admin:{db-password}<at>db", "{db-password}"),
    "token, the app's id in digits": ("a.log", "t <ghs>1234567_<jwt>", "<ghs>1234567_<jwt>"),  # TN1
    "token, letters in the app's id": ("a.log", "t <ghs>Iv23li_<jwt>", "<ghs>Iv23li_<jwt>"),
    "token, the app's in JSON": ("a.json", '{"t": "<ghs>1234567_<jwt>"}', "<ghs>1234567_<jwt>"),
    **{f"token, {name}": ("a.txt", f"t {form} x", form) for name, form in {  # TN4
        "48 drawn": "<sk><a48>", "a word, then 64 hexadecimals": "<sk>or-v1-<h64>", "22 of a URL's": "<sk><s22>", "long numbers": "<sk>lf-<d8>-<d82>", "a UUID": "<sk><uuid>",
        "32 hexadecimals": "<sk><h32>", "GitHub's of before": "<ghp>", "AWS's in base32": "<aws>"}.items()},
    "token, words after another prefix": ("a.txt", "t <xoxb>loading-indicator-wrapper x", "<xoxb>loading-indicator-wrapper"),
    **{f"email, after a site and {name}": ("a.csv", f"loja,https<u>loja.com.br{gap}<mail>", "<mail>") for name, gap in {  # ML1: the site is no user
        "a comma": ",", "a semicolon": ";", "a bar": "|", "a query": "&email=", "a column": ",Loja,"}.items()},
    "email, after a site and a written break": ("a.txt", "see https<u>loja.com.br\\n<mail>", "n<mail>"),  # ES9: as v1.0.0 cut it with no site before
    "email, at a domain that starts with 2x": ("a.txt", "by <dense> here", "<dense>"),  # ML3
    "email, an image's name": ("a.txt", "by <mail>.png here", "<mail>.png"),
    **{f"email, escaped: {name}": (file, form, f"<{mark}>") for name, (file, mark, form) in {  # EA1: whatever writes the sign, the excerpt is the address alone
        "a link": ("a.md", "link", "https<u>x.test/?email=<link>&x=1"), "mailto": ("a.html", "link", '<a href="mailto:<link>?subject=x">'),
        "a link inside a link": ("a.txt", "link", "u=https%3A%2F%2Fx.test%2F%3Fe%3D<link>"), "a link's < and >": ("a.txt", "link", "to=%3C<link>%3E"),
        "Git's remote": ("a.sh", "link", "git clone https<u><link><at>git.x.com.br/r.git"), "Git's remote in JSON": ("a.json", "json", '{"url": "https<u><json><at>git.x.com.br/r"}'),
        "a base's user": ("a.yml", "link", "url: postgres<u><link>:${PASS}<at>db.x.com.br/x"), "after a site": ("a.csv", "link", "https<u>loja.com.br,<link>"),
        "a link's +": ("a.md", "plus", "https<u>x.test/?email=<plus>"), "JSON": ("a.json", "json", '{"email": "<json>"}'),
        "JSON's < and >": ("a.json", "json", '{"from": "\\u003c<json>\\u003e"}'), "after a line break": ("a.json", "json", '{"text": "to:\\n<json>"}'),
        "JSON inside JSON": ("a.json", "twice", '{"b": "\\"<twice>\\""}'), "HTML": ("a.html", "html", "<p><html></p>")}.items()},
    "email, escaped in a file's name": ("cv/%3C<link>%3E", "cv/%3C<link>%3E", "<link>", "path"),  # EA5
    "email, after a diff's +": ("a.patch", "+<mail>", "+<mail>"),  # DD2: with v1.0.0's excerpt
    "email, after a diff's -": ("a.patch", "-<mail>", "-<mail>"),
    "email, in a diff's context": ("a.patch", " <mail>", "<mail>"),
    "email, after a diff's + in a message": ("", "A subject\n\n+<mail>\n", "+<mail>", "message"),
    **{f"meta, {name}": (file, form, "<id>", *place) for name, (file, form, *place) in {  # MI1: what stands around it
        "JSON": ("a.json", '{"user_id": "<id>"}'), "JSON in a log": ("a.log", 'p={\\"user_id\\":\\"<id>\\"}'), "a CSV's column": ("a.csv", "Ana,<id>"),
        "a link": ("a.md", "https<u>graph.test/contact_book?bsuid=<id>&x=1"), "a link's folder": ("a.md", "https<u>graph.test/v24.0/<id>/messages"),
        "code": ("a.py", 'send(to="<id>")'), "a template": ("a.html", "{{ who | default('<id>') }}"), "no field beside it": ("a.log", "INFO webhook of <id> sent"),
        "a sentence's end": ("a.md", "The contact is <id>."), "a channel before it": ("a.json", '{"to": "whatsapp:<id>"}'), "a message": ("", "Fix the webhook of <id>\n", "message"),
        "a file's name": ("hooks/<id>.json", "hooks/<id>.json", "path")}.items()},  # MI3
    "meta, a parent's": ("a.json", '{"parent_user_id": "<parent>"}', "<parent>"),  # MI2
    "meta, 15 digits": ("a.json", '{"user_id": "US.<n15>"}', "US.<n15>"),
    "meta, 128 digits": ("a.json", '{"user_id": "US.<n128>"}', "US.<n128>"),
    "meta, a date with milliseconds": ("a.md", "sales/BR." + "20241201153045123.csv", "BR." + "20241201153045123"),  # MI6: known false alarms
    "meta, a clock in microseconds": ("a.md", "dump/US." + "1733058000123456.json", "US." + "1733058000123456"),
    "meta, a tax invoice's key": ("a.md", "NF.<n44>", "NF.<n44>"),
    **{f"{kind}, after {name}": ("log.json", '{"text": "as' + escape + f'<{mark}>"' + "}", f"<{mark}>") for name, escape in ESCAPES.items() for kind, mark in (  # ES1
        ("token", "ghp"), ("cpf", "cpf"), ("cnpj", "cnpj"), ("phone", "tel"), ("home", "home"))},
    **{f"{kind}, bare, after {name}": ("log.json", '{"text": "as' + ESCAPES[name] + f'<{mark}>"' + "}", f"<{mark}>") for name in ("a break", "a tab", "a return and a break", "a link's space")
       for kind, mark in (("cpf", "cpf11"), ("cnpj", "cnpj14"), ("phone", "tel11"))},
    "cpf, after a link's space in a file's name": ("note%20<cpf>.txt", "note%20<cpf>.txt", "<cpf>", "path"),  # ES2
    "cpf, after a break in a message": ("", "A subject\n\nthe body\\n<cpf>\n", "<cpf>", "message"),
    **{f"home, {folder}, {('one bar', 'two bars')[bars - 1]}": ("a.txt", f"at <{folder}{bars}>", f"<{folder}{bars}>") for folder in ("nina", "tiago", "rita") for bars in (1, 2)},  # ES3
    **{f"home, {folder} after a break, {('one bar', 'two bars')[bars - 1]}": ("a.txt", f"at\\n<{folder}{bars}>", f"<{folder}{bars}>") for folder in ("nina", "tiago", "fabio", "vera") for bars in (1, 2)},  # ES4
    "home, nina after a break, in small letters": ("a.txt", "at\\n<small>", "<small>"), "cpf, after a link's hard space": ("a.txt", "https<u>site.test/?q=a%C2%A0<cpf>", "<cpf>"),
    "password, a tab before its value": ("a.py", "<K> =\\t'<v>'", "<v>"),  # ES5
    "password, a tab in JSON inside JSON before its value": ("a.json", "<K> =\\\\t'<v>'", "<v>"), "password, a space in two digits before its value": ("a.py", "<K> =\\x20'<v>'", "<v>"),
    "email, after a written break": ("a.json", '{"text": "as\\n<mail>"}', "n<mail>"),  # ES6: v1.0.0's excerpt stands
    "meta, after a written break": ("a.json", '{"text": "contact:\\n<id>"}', "<id>"),  # MI1's last two
    "meta, after a link's quote": ("a.txt", "q=%22user_id%22%3A%22<id>%22", "<id>"),
    "token, a name in camel case": ("a.js", "x = '<sk>loadingIndicatorWrapperOuter'", "<sk>loadingIndicatorWrapperOuter"),  # TN5: a known false alarm that stays
    # what the step's two reviews found, besides the reads above: what v1.0.0 stops, with its excerpt but for a URL whose user has a default, and what it lets through
    "url, a default after a colon alone": ("a.yml", "url: postgres<u>${DB_USER:app}:${DB_PW:<v>}<at>db:5432", "${DB_PW:<v>}"), "url, one in words": ("a.properties", "url=postgres<u>${DB_USER:app}:${db.pw:<words>}<at>db:5432", "${db.pw:<words>}"),
    "url, a user's default after a colon alone": ("a.yml", "url: postgres<u>${CRED:<v>}<at>db", "<v>}"), "url, a short default of its own": ("a.yml", "postgres<u>${U:-app}:${P:-abc123}<at>db", "${P:-abc123}"),
    "url, a field's value that changes three times": ("a.py", 'x = "postgres<u>admin:{abcDEFghi123}<at>db.com.br"', "{abcDEFghi123}"),
    "token, after a word that ends in users": ("a.log", "active_users\\n<ghp>", "<ghp>"), "home, after a link's accent and its space": ("a.txt", "caf%C3%A9%C2%A0<home>", "<home>"),
    **{f"password, {name}": row for name, row in {
        "a default in words after a colon alone": ("a.yml", "<K>: ${DB_PW:<w> <w2>}", "${DB_PW:<w>"), "a template's call with no parenthesis": ("a.yaml", '<K>: {{coalesce .Values.x "<words>"}}', "{{coalesce"),
        "words glued to a read by a comma": ("a.sh", "<K>=${PREFIX},<words>", "${PREFIX},<words>"), "by a semicolon, in a configuration file": ("a.ini", "<K>=${PREFIX};<words>", "${PREFIX};<words>"), "by an &, in one": ("a.properties", "<K>=${PREFIX}&<words>", "${PREFIX}&<words>"),
        "by a brace": ("a.sh", "<K>=${X}}<words>", "${X}}<words>"), "by a quote": ("a.sh", '<K>=$(kubectl get x)"<words>"', "$(kubectl"), "by a bar": ("a.sh", "<K>=${PREFIX}\\n<words>", "${PREFIX}\\n<words>"),
        "a sign first, after an apostrophe": ("a.py", "f(\"it's\"); <K> = ' + <words>'", " + <words>"), "a sign first, after an escaped quote": ("a.py", 'f("a \\" b"); <K> = " + <words>"', " + <words>"),
        "a sign first, after a comment's apostrophe": ("a.py", "x = 1  # don't set <K> = ' + <words>'", " + <words>"), "a sign first, after a quote of the other kind": ("a.py", "f(\"'\"); <K> = \" + <words>\"", " + <words>"),
        "a drawn value in braces, in JSON": ("a.py", '"{\\"<K>\\": \\"{<v>}\\"}"', "{<v>}"), "a short one of its own in a typed text": ("a.py", '<K>: str = "<T>=\'abc\' <words>"', "<T>='abc' <words>"), "a key of its own in a typed text": ("a.py", '<K>: str = "<T>=\'<words>\'"', "<words>"), "one between three quotes": ("a.py", '<K> = """<T>=\'<words>\'"""', "<words>"),
        "an escaped quote, then a space": ("a.py", '<K> = "a\\" quoted word"', 'a\\" quoted word'), "typed, a space first": ("a.py", '<K>: str = " sample value"', " sample value"), "Go's raw text with braces": ("a.go", "<K> := `x{sample}y`", "x{sample}y"),
        "Rust's raw text with a quote": ("a.rs", 'let <K> = r#"ab"<words>"#;', 'ab"<words>'), "a type that only holds Final": ("a.py", 'CONF_REFRESH_<T>: FinalState = "refresh_<T>"', "refresh_<T>"),
        "a pair whose user is a variable": ("a.sh", '<K>="$(longcommand <minus>u "$NAME:<words>" x)"', "$(longcommand <minus>u ")}.items()},
}
PASSES = {
    **{f"password, {name}": row for name, row in {  # PA11: a read, whole
        "a command with a space": ("a.sh", "<K>=$(openssl rand -hex 32)"), "a command with quotes inside": ("a.sh", '<K>="$(vault read -field=x "app/db")"'),
        "a read with a message": ("a.yml", "  - <K>=${DB:?set the value}"), "a template with a filter": ("a.yml", "<K>: {{ vault_pw | default(omit) }}"),
        "a backtick's command": ("a.sh", "<T>=`kubectl get cm app`"), "a template with a quote": ("a.tf", '<K> = "${lookup(var.db, "x")}"'),
        "a command with a name in capitals": ("a.sh", "<K>=$(aws secretsmanager get-secret-value --secret-id prod/db --query SecretString)"),
        "a command inside a command": ("a.sh", '<K>="$(basename $(pwd))"'), "a command before a written break": ("a.sh", 'printf "<K>=$(openssl rand -hex 32)\\n"'),
        "a command, then another": ("a.sh", "<K>=$(openssl rand -hex 32); run"), "one that goes on in the next line": ("a.sh", "<K>=$(kubectl get cm app \\"),
        "one that prints a variable": ("a.sh", '<S>="$(echo -n "$X" | base64)"'), "one whose name ends as a key": ("a.sh", '<T>="$(gcloud auth print-access-<T> --account "x")"'),
        "an option named as a key, with a variable": ("a.sh", '<T>="$(mycli login --<K> "$X")"'), "a secret's name": ("a.sh", '<K>="$(az keyvault <S> show --name "db" --query value)"'),
        "a template with a filter, glued": ("a.yml", "<K>: {{vault_pw | default(omit)}}"), "a lookup of a key's name": ("a.tf", '<K> = "${lookup(var.db, "<K>")}"'),
        "a backtick's command after export": ("a.sh", "export <T>=`kubectl get cm app`"), "a backtick's command between quotes": ("a.sh", '<T>="`kubectl get cm app`"'),
        # and the reads that only look for a key, or for its file
        "a literal in a command that passes whole": ("a.sh", """<T>="$(curl -d '<K>=<words>' https<u>h.test/x)\""""),  # still silent, a line of not-caught.md
        "grep, then cut, between quotes": ("a.sh", """<T>="$(grep '^<T>=' .env | cut -d'=' -f2)\""""), "grep, then cut": ("a.sh", "<T>=$(grep '^<T>=' .env | cut -d'=' -f2)"), "grep, then awk": ("a.sh", """<T>=$(grep "<T>: " config.yml | awk "{print \\$2}")"""),
        "grep with no quotes": ("a.sh", "<T>=$(grep <T>: config.yml | cut -d' ' -f2)"), "awk's own pattern": ("a.sh", """<T>="$(awk '/<K>: /{print $2}' "conf.yml")\""""), "jq, then a file": ("a.sh", """<T>="$(jq -r '.<K>' "config.json")\""""),
        "a field, then a path": ("a.sh", '<T>="$(vault kv get -field=<K> "secret/app/database")"'), "JSON with a variable in a command": ("a.sh", """<T>="$(curl -d '{"<K>": "$LONG_NAME_OF_IT"}' https<u>h.test/x)\""""),
        "JSON with a placeholder in a command": ("a.sh", """<T>="$(curl -d '{"<K>": "changeme"}' https<u>h.test/x)\""""),
        # and, after the step's reviews, those that its reader's second writing could have stopped
        "a pattern after a colon": ("a.sh", "<K>=$(grep -o '<T>: [a-z0-9]*$' conf)"), "a command, then another glued to it": ("a.sh", "<K>=$(openssl rand -hex 32);run"),
        "names and signs": ("a.sh", '<K>="$(longcommand "Param*Value+2" x)"'), "a date's own form": ("a.sh", '<K>="$(longcommand "+%Y%m%dT%H%M%SZ" x)"'), "a command of three lines": ("a.sh", "<K>=$(kubectl get secret app \\\n  -o jsonpath='{.data.x}' \\\n  | base64 -d)"), "a command's output, printed": ("a.sh", '<K>="$(echo -n "$(date +%s)-$RANDOM" | sha256sum)"'), "a variable on a command's input": ("a.sh", '<K>="$(base64 -d <<< "$encoded_value")"'),
        "a site after -u": ("a.sh", '<K>="$(longcommand <minus>u https<u>h.test "x")"'), "a file's name after a colon": ("a.sh", "<K>=$(longcommand -A1 <T>: production.yaml)"), "a workspace compared": ("a.tf", '<K> = "${terraform.workspace == "production" ? var.a : var.b}"'),
        "an index's name": ("a.tf", '<K> = "${aws_ssm_parameter.db["production-primary"].value}"'), "a path in a template": ("a.yaml", "<K>: {{lookup('file', 'credentials/production.txt')}}"), "a key's own name in a template": ("a.yaml", '<K>: {{lookup("env", "DATABASE_<K>")}}'),
        # PA12: the quote after the key ends a text
        "a message's end": ("a.java", 'throw new E("Invalid <T>: " + value + " at line " + n);'), "a prompt": ("a.sh", 'read -rsp "<K>: " PW; echo "all of it read"'),
        "a text's end": ("a.py", 'print("<K>: " + name + " characters")'), "a text's end in a notebook": ("a.ipynb", '    "print(\\"<K>: \\" + name + \\" characters\\")\\n",'),
        "two texts' ends in a line": ("a.py", 'print("<K>: " + name + " and <T>: " + another + " too")'),
        # PA13: common lines
        "a key's index": ("a.py", '<T>[0] = "identifier"'), "a type in a configuration file": ("a.yaml", '<K>: String = "<words>"'), "a raw expression": ("a.py", '<T> = r"[A-Za-z_]+"'),
        "a one-line if over a constant": ("a.py", 'if <T>: settings.MODE = "confidential"'),
        "a parameter, then a default": ("a.py", 'def f(<T>: str, region: str = "us-east-1-north"):'), "a call after the type": ("a.py", '<K>: str = Field(..., alias="X-Long-Header")'),
        "a comparison after a colon": ("a.py", 'f(lambda <T>: <T>.kind == "identifier")'), "a one-line if": ("a.py", 'if ready(f(x)) and y[1:2] and <S>: label = "confidential"'),
        "a one-line except": ("a.py", 'except Invalid<T>: label = "not a valid one"'), "a one-line class": ("a.py", 'class <T>: kind = "identifier"'),
        "one in a notebook": ("a.ipynb", '    "class <T>: kind = \\"identifier\\"\\n",'), "a one-line async with": ("a.py", 'async with lock as <T>: kind = "identifier"'),
        "a field in a text": ("a.py", '<T> = f"Bearer {access}"'), "a field in a backtick's text": ("a.ts", "const <T> = `Bearer ${f({a: 1})}`;"),
        "a backtick in a document": ("a.md", "Use `<T>=`followed by its value`x`."), "a destructured name": ("a.ts", 'const { <K>: name, other = "<words>" } = opts;'),
        "a one-line if in a diff": ("a.patch", '+    if <T>: label = "confidential"'), "a one-line class in a quote": ("a.md", '> class <T>: kind = "identifier"'),
        "a one-line if, a line taken out": ("a.patch", '-if <T>: label = "confidential"'), "a filter in SQL": ("a.sql", "SELECT a FROM b WHERE <K> IS NOT NULL AND c = '<words>';"),
        "prose": ("a.md", 'Set the <K> for the app whose name = "<words>" first.'), "a typed key's own name": ("a.py", '<K>: str = "<K>"'),
        **{f"a one-line {name}, then a capital": ("a.py", f'{head}: Label = "some words here"') for name, head in BODIES.items()}, "a one-line if, then a type's name": ("a.py", 'if <T>: text = "some words here"'),
        "a capital in a diff": ("a.patch", '+    if <T>: Label = "some words here"'), "a capital in a quote": ("a.md", '> class <T>: Label = "some words here"'), "a capital in a doctest": ("a.md", '>>> if <T>: Label = "some words here"'),
        "a capital in a notebook": ("a.ipynb", '    "if <T>: Label = \\"some words here\\"\\n",'), "a capital in a switch": ("a.ts", 'switch (x) { case <K>: Label = "some words"; break; }'),
        "a capital in a message's diff": ("", 'A subject\n\n+    if <T>: Label = "some words here"\n', "", "message"),
        "a one-line if in a message's diff": ("", 'A subject\n\n+    if <T>: label = "confidential"\n', "", "message"),
        "a constant whose value is the end of its name": ("a.py", 'CONF_REFRESH_<T>: Final = "refresh_<T>"'), "the same, Final of a text": ("a.py", 'CONF_REFRESH_<T>: Final[str] = "refresh_<T>"'),
        "a one-line if inside a string": ("a.json", '{"x": "a\\nif <T>: label = \\"confidential\\""}'), "a one-line if after a log's date": ("a.log", '2026-12-01 INFO if <T>: label = "confidential"'),
        "a constant after a log's date": ("a.log", '2026-12-01 INFO if <T>: settings.MODE = "confidential"'),
        # PA16: still silent, a line of not-caught.md each
        "SecretStr": ("a.py", '<K> = SecretStr("<v>")'), "a field's default": ("a.py", '<K>: str = Field(default="<v>")'), "Rust's Some": ("a.rs", 'let <K> = Some("<v>");'), "a list": ("a.py", '<K> = ["<v>"]'),
        "??=": ("a.ts", '<K> ??= "<v>"'), "Zig's slice": ("a.zig", 'const <K>: []const u8 = "<v>";'), "the next line": ("a.py", '<K> = \\\n    "<v>"'), "a text with a field and a literal": ("a.py", '<K> = f"<v>{x}"'),
        "#define": ("a.h", '#define <K> "<v>"'), "a user's pair after -u": ("a.sh", "curl -u app:<words> https<u>x.test/y"), "a user's pair after --user": ("a.md", "Run `curl --user app:<v> https<u>x.test/y` first."),
        "the pair in a command": ("a.sh", "<T>=$(curl -u app:<words> https<u>x.test/y)"), "the pair in a command between quotes": ("a.sh", '<T>="$(curl -u app:<words> https<u>x.test/y)"'),
        # PA17: the losses that the owner accepts (decision 181)
        "words as a command's argument": ("a.sh", '<T>="$(mycli --key "<words>")"'), "backticks in a quoted here-document": ("a.sh", "cat <<'END'\n<K>=`<words>`\nEND")}.items()},
    **{f"url, fields: {name}": ("a.yml", f"u db<u>{user}<at>{host}/x") for name, (user, host) in {  # UR4: nothing is written there
        "f-string": ("{user}:{password}", "localhost"), "a call": ("{u}:{quote(p)}", "db.internal"), "format": ("{}:{}", "localhost"), "printf": ("%s:%s", "localhost"),
        "a name in camel case": ("{dbUser}:{dbUserPassword}", "localhost"), "java": ("%1$s:%2$s", "localhost"), "swift": ("\\(u):\\(p)", "api.internal"), "two fields": ("{u}:{salt}{p}", "localhost"), "compose": ("${U:-app}:${P:-app}", "db:5432"),
        "compose, a key's name": ("${U:-app}:${P:-password}", "db:5432"), "a user's default alone": ("${U:-app}", "db:5432"),
        "compose, the same words twice": ("${U:-<words>}:${P:-<words>}", "db:5432"), "php": ("{$user}:{$c->password}", "localhost"), "php, no braces": ("$this->user:$this->pass", "localhost"),
        "a host's too": ("{user-name}:{api-key}", "{host}"), "a conversion": ("{u}:{p!s}", "{host}"),
        "compose, a default each": ("${U:-postgres}:${P:-postgres}", "${H:-db}"), "compose, a default in words each": ("${U:-app}:${P:-<words>}", "${H:-db}"),
        "compose, no password": ("${U:-<words>}", "${H:-db}")}.items()},
    "url, an image's digest": ("a.yml", "    uses: docker<u>alpine:3.19<at>sha256:<h64>"),  # UR5
    "url, a key's name in prose": ("a.md", "Prefix it with `https<u>oauth2:TOKEN<at>`. Then clone."),  # UR6
    "url, a key's name before a placeholder": ("a.md", "Use https<u>user:password<at><your-domain>/x now."),
    "url, a grammar": ("a.txt", "db<u>[user[:password]<at>][host][:port]"),
    "url, an expression that masks": ("a.py", "re.sub(r'\\w+<u>[^:]+:[^<at>]+<at>', 'x', url)"),
    "url, its host the next argument": ("a.js", 'x = concat("db<u>app:<v><at>", host)'),  # still silent, a line of not-caught.md each
    "url, a field with a space as its user": ("a.yml", "u db<u>{{ user }}:<v><at>db:5432/x"),
    "url, a word in a field's braces": ("a.txt", "postgres<u>admin:{<under>}<at>db"),  # PA17: a loss that the owner accepts (decision 181)
    **{f"email, an image's density: {name}": ("a.css", f"url(<w><at>{name})") for name in ("2x.png", "1.5x.jpeg", "3x.android.png", "2X.WEBP")},  # ML2
    "email, an image's density in a file's name": ("img/<w><at>2x.png", "img/<w><at>2x.png", "", "path"),
    "email, a URL's user": ("a.txt", "u https<u><mail>/x"),  # ML4
    "email, a URL's variable": ("a.txt", "u https<u>$USER<at>github.com/x"),
    **{f"email, {name}, the sign {sign.strip(BAR)}": ("a.md", form.replace("<sign>", sign)) for sign in ("%40", "\\u0040", "&#64;") for name, form in {  # EA2
        "reserved domains": "<w><sign>example.com <w2><sign>loja.test", "an image's density": "url(<w><sign>2x.png)", "a handle": "https<u>x.test/<sign>joao.silva",
        "alone": 's.replace("<sign>", "x"); a = "<sign>media"', "before a field": 'f"user<sign>{host}"', "Git's SSH remote": "clone?url=git<sign>github.com:org/repo.git"}.items()},
    **{f"email, in a link, {name}": ("a.md", form) for name, form in {  # EA3
        "a scoped package": "https<u>x.test/package/%40types%2Fnode", "a package's version": "https<u>unpkg.test/react%4018.2.0/umd/x.js",
        "a handle": "u=https%3A%2F%2Fx.test%2F%40joao.silva%2Fpost", "Git's SSH remote": "clone?url=git%40github.com%3Aorg%2Frepo.git",
        "a reserved login": "git clone https<u><w>%40example.com<at>git.x.com.br/r.git"}.items()},
    **{f"email, the sign written {sign.strip(BAR)}": ("a.html", f"mail <w>.<w2>{sign}lojadelas.com.br now")  # EA8: still silent, a line of not-caught.md
       for sign in ("&#x40;", "&#064;", "&commat;", "\\x40", "\\U00000040", "%2540")},
    **{f"email, a decorator in {name}, after {mark}": ("a.patch", mark + form) for mark in ("+", "-", "++") for name, form in DECORATORS.items()},  # DD1
    **{f"email, a decorator in {name}, in a message": ("", f"A subject\n\n+{form}\n", "", "message") for name, form in DECORATORS.items()},
    **{f"meta, {name}": ("a.md", form) for name, form in {  # MI4: what is like it, and is none
        "a version": "BR.2024.12.1 and IT.1.2.3", "a day": "sales/BR.20241201.csv", "a date and a time": "sales/MX.20241201153045.csv", "a clock in milliseconds": "dump/US.1733058000123.json",
        "a share": "HK.00700,KR.005930", "a security": "DE.0005140008,JP.3633400001", "a free number": "BR.08001234567", "a phone abroad": "US.8005551234 AR.5491123456789",
        "a patent": "US.2019123456.A1 DE.102019123456.A1", "a tax number": "IT.12345678901,SE.556677889901", "a bar code": "BR.17891234567892", "a domain": "LOJA.COM.BR 1.168.192.IN-ADDR.ARPA",
        "code": "user_id = DB.fetch(row); x = ID.next()", "129 digits": "BR.<n129>", "a letter before": "x<id>", "a decimal after": "<id>.5", "no country": "OS.<n20>",
        "letters in it": "BR.<a24>", "14 digits": "BR.<n14>", "10 digits": "BR.<n10>", "glued to an underscore": "contact_<id>.json"}.items()},  # MI7: the last four, still silent
    "password, a text's end after a break": ("a.py", 'print("<K>:\\n" + given + "\\n")'),  # ES7
    "password, a text's end after a tab": ("a.py", "f.write('<T>:\\t' + given + ' end')"),
    "home, a site's folder after an accent": ("a.md", "https<u>site.test/caf%C3%A9/home/menu"),
    "email, a login with a hard space in a link": ("a.md", "https<u><w>%C2%A0b<at>git.loja.com.br/x.git"),
    "email, a reserved login with an escaped sign": ("a.md", "https<u><w>%40example.com<at>git.loja.com.br/x.git"),
    "token, a name that starts as one": ("a.py", "<ghs>hazard_statement_codes_table = 1"),  # TN2
    "token, a marker in it": ("a.log", "t <ghs>1_eyJ<a48>EXAMPLE<a48>"),
    **{f"token, {name}": ("a.css", f".<sk>{form} x") for name, form in {  # TN3: words alone after sk-
        "a loader's class": "loading-indicator-wrapper", "a library's class": "toggleable__label-arrow", "a short number": "grid-column-width-12", "a capital first": "SK-Chirp3-HD-Achernar",
        "an SSH key's type": "ecdsa-sha2-nistp256-cert-v01", "a placeholder": "YOUR_OPENAI_API_KEY_HERE"}.items()},
    # and, of the same two reviews, common lines with no secret
    "url, a variable by its name": ("a.yml", "url: mysql<u>${env:DB_USERNAME}:${env:DB_<K>}<at>db.com.br"), "url, an empty default": ("a.yml", "postgres<u>${U:-app}:${P:-}<at>db"),
    "email, a tilde in a URL's user": ("a.txt", "ssh<u>build~deploy<at>internal.local/x"), "cpf, after a link's underscore": ("a.txt", "https<u>h.com.br/?q=id%5F<cpf11>"), "cpf, after JSON's": ("a.json", '{"id\\u005f<cpf11>": 1}'),
    **{f"password, {name}": row for name, row in {
        "JSON joined from texts": ("a.java", '"{\\"<K>\\":\\"" + pw + "\\"}"'), "a builder's": ("a.java", 'append("\\"<K>\\":\\"").append(pw).append("\\"");'), "a field alone in JSON": ("a.cs", '$"{{\\"<K>\\":\\"{user.pw}\\"}}"'),
        "a typed key's text that ends": ("a.py", 'print("<K>: str = " + value + " given")'), "a field of JavaScript's": ("a.js", "<K> = `x${sample}y`"), "a text's end, after an apostrophe": ("a.py", 'print("Can\'t set <K>: " + value + " at line ")'),
        "a short value that a bar ends, in SQL": ("a.sql", "SET <K> = 'abc\\', name = 'long enough';"), "a list's item between quotes": ("a.yaml", '  - "<K>=${DATABASE_X}"'), "a break after it, in a quoted text": ("a.yaml", 'run: "<K>=${DATABASE_X}\\nrun"'),
        "a typed read with quotes inside": ("a.kt", 'val <K>: String = "${config.get("db.<w>")}"'), "a list's command between quotes": ("a.yaml", '  - "<K>=$(longcommand x)"'),
        "a map's value": ("a.yaml", "{<K>: ${DATABASE_X}, user: app}"), "both of a pair in variables": ("a.sh", '<K>="$(longcommand <minus>u "$NAME:$PASS" "x")"')}.items()},
}


@pytest.mark.parametrize("case", BLOCKS)
def test_these_forms_block(searched, case):
    assert searched(case, *BLOCKS[case]) == {(KINDS[case.split(",")[0]], True)}


@pytest.mark.parametrize("case", PASSES)
def test_these_forms_pass(searched, case):
    assert searched(case, *PASSES[case]) == set()


HOSTILE = {  # LM2: a file, then what opens its text, what fills it and what ends it
    **{f"{name} alone": ("a.txt", "", escape, "\\n") for name, escape in ESCAPES.items()}, "a key after each": ("a.txt", "", '"\\n<K>": ', "\\n"), "values": ("a.txt", "", "\\n<tel> <mail>", "\\n"),
    "many hits, one escape": ("a.txt", "", "<short>\n", "\\n"), "a letter's bytes": ("a.txt", "", "%C3%AD", "\\n"), "short lines": ("a.txt", "", "a\n\\n\n", ""),
    "an open read": ("a.sh", "", "<T>=${", ""), "an open template": ("a.yaml", "", "<T>:{{", ""), "an open command": ("a.sh", "", "<T>=$(", ""), "a typed key": ("a.py", "", "<T>: a ", ""),
    "an open bracket": ("a.py", "", "<T>: A[b[c ", ""), "spaces after a sign": ("a.py", "<K>=", " ", "x"), "spaces after a sign in a configuration file": ("a.yaml", "<K>:", " ", "\n"), "spaces after a type": ("a.py", "<K>: str", " ", "x"), "statements": ("a.py", "", 'if a and <T>: Ab = "abcdefgh" ', ""), "statements' marks": ("a.py", "", ":" * 99 + '<T>: Ab = "abcdefgh" ', ""), "a key and an escaped quote": ("a.py", "", '<K>=\\"', ""), "an open text": ("a.sh", "", '<T>="$(a "', ""), "a statement": ("a.py", "", "if x <T>: a = b ", ""),
    "a space first": ("a.py", "", '<K>=" x" ', ""), "a type that is a key": ("a.py", "", "<K>: <K> ", ""), "an open accessor": ("a.cs", "", "<K> { get;aaaa", ""), "an escaped quote": ("a.py", '<K>="', '\\"', ""),
    "short commands that never close": ("a.sh", "", "<T>=$(a ", ""), "keys inside a read": ("a.sh", "<T>=$(abcdefgh ", "<K>: ", ")"), "quoted keys inside a read": ("a.sh", "<T>=$(abcdefgh ", '"<K>": ', ")"), "a read full of keys": ("a.sh", "", "<T>=${", "}"), "texts' ends": ("a.py", "", '<K>=" + abcd + " ', ""), "commands that go on": ("a.sh", "", "<T>=$(abcdefgh ", "echo <words> \\"),
    "raw texts": ("a.rs", "", '<K>=r#"a ', ""), "a type's module": ("a.py", "<K>: ", "a.", ""), "bars": ("a.py", "", "\\", '"<K>"'), "echoes": ("a.sh", "<T>=$(abcdefgh ", "echo ", ")"),
    "defaults in a read": ("a.yaml", "<T>=${{abcdefgh ", "default || ? ", "}}"), "a field's braces": ("a.py", '<K>=f"', "a{", '"'), "pairs": ("a.sh", "<T>=$(abcdefgh ", "-u a", ")"),
    "braces": ("a.txt", "a<u>", "{", ""), "doubled braces": ("a.txt", "a<u>", "{{", ""), "variables": ("a.txt", "a<u>", "${a", ""), "defaults": ("a.txt", "a<u>", "${a:-b}", ""),
    "fields": ("a.txt", "a<u>u:", "{a}", "<at>{h}"), "ats": ("a.txt", "a<u>u:p", "<at>!", ""), "spaces after the end": ("a.txt", 'a<u>u:p<at>"', " ", ""), "commas": ("a.txt", "a<u>", "a,", ""),
    "words": ("a.txt", "<sk>", "A-", "aB"), "separators": ("a.txt", "<sk>", "_-", "aB"), "an id": ("a.txt", "<ghs>", "12", ""), "dots": ("a.txt", "<ghs>1_eyJaaaa", ".ab", ""),
    "a union of types": ("a.ts", "<T>: Abc", " | Abc", ";"), "a type of one word": ("a.py", "<K>: A", "b", " "), "a URL of defaults": ("a.txt", "a<u>", "${a:-abcdefgh}", ":x<at>db"), "texts that nothing closes": ("a.rs", "", '<K> = r#"', ""),
    "a command of many lines": ("a.sh", "", "<K>=$(kubectl \\\n", "x"), "fields that nothing closes, printed": ("a.sh", "<T>=$(abcdefgh echo ", "${a ", ")"), "options with nothing after them": ("a.sh", "<T>=$(abcdefgh ", "--<K> ", ")"), "an option's many letters": ("a.sh", "<T>=$(abcdefgh -", "u", ")"),
    **{name: ("a.md", "", unit, " x%40") for name, unit in {  # a sign at the end alone, so that the whole text is asked
        "signs": "%40", "letters and signs": "a%40", "a link's plus signs": "%2B", "bars": "a" + "\\" * 99, "marks": "+", "marks and signs": "+<at>", "labels": "a%40a-a-", "short addresses": "a&#" + "64;b.cc "}.items()},
}


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_text_ends_in_time(monkeypatch, name):  # a quarter of the size limit, with ten times the search's: what grows as a square takes minutes
    file, *parts = HOSTILE[name]  # here on any machine, and what grows in a line does not fall on a busy one; the 2 s themselves are measured apart, at rest
    monkeypatch.setattr(engine, "TIMEOUT", 20)
    head, unit, tail = (filled(name, part) for part in parts)
    text = head + unit * ((engine.SIZE_LIMIT // 4 - len(head + tail)) // len(unit)) + tail
    with Engine(list(cli.RULES)) as searcher:
        assert searcher.search(text, "content", file)[1] is None


def test_a_line_full_of_keys_is_walked_once():  # counted, with no clock: however many keys it holds, where it ends is asked once
    class Text(str):
        asked = 0

        def find(self, *args):
            Text.asked += 1
            return super().find(*args)
    line = rules.Line(Text("one two three\nfour"))
    for at in (0, 4, 8, 13, 14, 16):
        line.move(at)
    assert (Text.asked, line.start, line.end) == (2, 14, 18)
    assert len(engine.read_again([rules.PasswordAssignment()], "\\t" + 50 * filled("full", ' <K>="<v>"'), "content", "a.py", [])) == 50  # and each key of the line gives its hit


EXCEPTED = {  # a form, the type and the excerpt that a list of v1.0.0's has, and what is left
    "url, a user's default": ("a.yml", "u db<u>${U:-app}:<v><at>db.internal/x", "url_credentials", "-app}:<v>", ["a.yml:1: url_credentials"]),  # UR2: accepted (decision 181)
    "email, a base's login": ("a.yml", "url: postgres<u><link>:<v><at>db.x.com.br/x", "url_credentials", "<v>", ["a.yml:1: email"]),  # EA7: accepted (decision 181)
    "email, after a written break": ("a.json", '{"text": "as\\n<mail>"}', "email", "n<mail>", []),  # ES6
    "email, with both signs": ("a.sh", "ftp <link><at>ftp.x.com.br", "email", "<link><at>ftp.x.com.br", []),  # EA4
    "password, an escaped quote past its eighth character": ("a.py", '<K> = "<v>\\"<v2>"', "password_assignment", "<v>\\", ["a.py:1: password_assignment"]),  # PA15 (decision 165)
    "url, a password that v1.0.0 read so": ("a.txt", "u db<u>app:{<v>}<at>db.internal/x", "url_credentials", "{<v>}", []),
}


@pytest.mark.parametrize("case", EXCEPTED)
def test_what_an_exception_of_before_still_lifts(tmp_path, monkeypatch, capsys, case):
    file, form, kind, excerpt, left = EXCEPTED[case]
    monkeypatch.chdir(tmp_path)
    Path(".privacy-kit").mkdir()
    held = [{"path": file, "type": kind, "sha256": hashlib.sha256(filled(case, excerpt).encode()).hexdigest(), "reason": "a test"}]
    Path(".privacy-kit/exceptions.json").write_text(json.dumps(held))
    Path(file).write_text(filled(case, form) + "\n")
    code = cli.main(["--no-private-terms", "scan", file])
    assert (code, capsys.readouterr().out.splitlines()[:-1]) == (1 if left else 0, left)


def test_a_phone_after_its_country_s_letters_is_one_type(searched):  # MI5: its exception of today stands
    assert searched("MI5", "a.md", "Tel BR.<phone>", "<phone>") == {("phone", True)}


def test_the_countries_are_iso_3166_s():
    from privacy_kit import personal
    assert (len(personal.COUNTRIES), {"BR", "US", "PT", "AX", "ZW"} <= personal.COUNTRIES, {"XK", "OS", "UK", "EU"} & personal.COUNTRIES) == (249, True, set())
    meta = next(rule for rule in personal.rules(False) if rule.type == "meta_user_id")
    assert [country for country in sorted(personal.COUNTRIES) if not meta(f"{country}." + 4 * "12345", "content", "a.txt")] == []  # and the rule knows each one


@pytest.mark.parametrize("text", ["Bras\\u00edlia", "Bras%C3%ADlia", "Bras\\xedlia"], ids=["JSON's", "a link's", "in two digits"])
def test_an_escape_that_writes_a_letter_ends_no_word(text):  # ES8: a term of the owner's list as a whole word
    with Engine([terms.PrivateTerms(terms.parse(b"word:lia\n"))]) as searcher:
        assert searcher.search(text) == ([], None)


def test_an_escape_that_writes_a_space_ends_a_word():  # ES8's other side
    with Engine([terms.PrivateTerms(terms.parse(b"word:lia\n"))]) as searcher:
        assert searcher.search("Bras\\x0alia") == ([Hit(8, 11, "private_term")], None)


def test_the_second_reading_keeps_the_header_of_a_csv():  # ES10: a CNPJ shaped as a date is one by its column's word alone
    base = next(text for n in range(10 ** 6) if digits.is_datetime(text := (first := f"2024{n % 12 + 1:02d}{n % 28 + 1:02d}10{n % 60:02d}") + digits.cnpj_digits(first)))
    with Engine(list(rules.build(True))) as searcher:
        text = f"cnpj,note\n1,a line between\n\\t{base},x\n"
        assert [(hit.type, text[hit.start:hit.end] == base) for hit in searcher.search(text, "content", "a.csv")[0]] == [("cnpj_numeric", True)]


def fails_on_the_second(text, place, path):
    if "\\n" not in text:
        raise ValueError
    return [Hit(0, 3, "marker")]


def slow(text, place, path):
    time.sleep(0.6)
    return []


def test_a_rule_that_fails_in_the_second_reading_alone_sends_to_review():  # ES11: never a silence, nor half of a finding
    assert (engine.second_reading("one\\ntwo") or [""])[0] == "one  two"  # what the second reads holds no escape, so that the rule fails there
    with Engine([fails_on_the_second]) as searcher:
        assert searcher.search("one\\ntwo") == (None, "failed")


def test_the_limit_is_a_whole_text_s(monkeypatch):  # ES12: each reading within it, and their sum past it
    monkeypatch.setattr(engine, "TIMEOUT", 1.0)
    with Engine([slow]) as searcher:
        assert [searcher.search(text) for text in ("one", "one\\ntwo")] == [([], None), (None, "time")]


def test_the_two_readings_are_joined_with_a_map_a_type():  # ES13: counted, with no clock; and a hit of the second that a first one of its type overlaps is out
    class Text(str):
        asked = 0

        def __len__(self):
            Text.asked += 1
            return super().__len__()
    first = [Hit(n, n + 1, kind) for n in range(30) for kind in ("a", "b")]
    found = engine.joined(Text("x" * 40), first, [Hit(29, 31, "a"), Hit(35, 36, "a"), Hit(0, 1, "c")])
    assert (Text.asked, found) == (2, [*first, Hit(35, 36, "a"), Hit(0, 1, "c")])


def test_an_escaped_address_in_the_identities_list_passes(tmp_path, monkeypatch, capsys):  # EA6
    monkeypatch.chdir(tmp_path)
    Path(".privacy-kit").mkdir()
    Path(".privacy-kit/identities").write_text(filled("EA6", "Ana Example <<link>>\n"))
    assert (cli.main(["--no-private-terms", "scan", ".privacy-kit/identities"]), capsys.readouterr().out) == (0, "kit: clean: 1 file\n")


@pytest.mark.parametrize("form, said", [("<at>pytest.fixture\ndef one(): pass\n", (0, "kit: clean: the message")), ("<mail>\n", (1, "kit: blocked: 1 finding"))],
                         ids=["a decorator", "an address"])
def test_a_commit_that_shows_its_diff(tmp_path, monkeypatch, form, said):  # DD3: with -v, Git hands the whole diff to the commit-msg hook (decision 69)
    for key, value in {**ENVIRONMENT, "GIT_CONFIG_NOSYSTEM": "1", "GIT_EDITOR": 'f() { { echo A subject; cat "$1"; } > "$1.n"; mv "$1.n" "$1"; }; f'}.items():
        monkeypatch.setenv(key, value)
    repo, text = tmp_path / "r", filled("DD3", form)
    held = {"path": "a.py", "type": "email", "sha256": hashlib.sha256(text.strip().encode()).hexdigest(), "reason": "a test"}  # the file itself is let through
    made(repo, {".privacy-kit/exceptions.json": json.dumps([held])})
    subprocess.run([str(make_venv(tmp_path / "venv")), "-I", "-m", "privacy_kit", "install"], cwd=repo, check=True, capture_output=True)
    (repo / "a.py").write_text(text)
    git(repo, "add", "a.py")
    done = subprocess.run(["git", "commit", "-v"], cwd=repo, capture_output=True, text=True)
    assert (done.returncode, done.stderr.splitlines()[-1]) == said


class Counted:
    """A pattern that counts how often it is asked."""
    def __init__(self, pattern, asked):
        self.pattern, self.asked = pattern, asked

    def finditer(self, text):
        self.asked.append(self.pattern.pattern)
        return self.pattern.finditer(text)


def test_a_url_s_repeated_default_is_judged_once(monkeypatch):  # counted, with no clock: a generated file repeats one by the thousand
    judged, drawn = [], rules.DRAWN
    monkeypatch.setattr(rules, "DRAWN", type("Counted", (), {"search": staticmethod(lambda value: (judged.append(value), drawn.search(value))[1])}))
    text = filled("repeated", "a<u>" + 1000 * "${a:-<w><w>}" + ":x<at>db")
    assert (engine.read_again([rules.UrlCredentials()], text + "\\n", "content", "a.txt", []), len(judged)) == ([], 1)


def test_a_token_s_expression_is_asked_only_where_its_prefix_is(monkeypatch):  # decision 168, its note: counted, with no clock
    asked = []
    monkeypatch.setattr(rules, "TOKENS", tuple(Counted(one, asked) if isinstance(one, re.Pattern) else (one[0], Counted(one[1], asked)) for one in rules.TOKENS))
    counts = []
    for text in ("a text with no token\\n", "a name, sk-y, of one vendor's\\n"):
        asked.clear()
        counts.append((engine.read_again([rules.Token()], text, "content", "a.txt", []), len(asked)))
    assert counts == [([], 0), ([], 1)]


@pytest.mark.parametrize("name", ["rules.py", "personal.py", "engine.py"])
def test_no_name_is_given_twice_in_a_module(name):  # Git merges two of a name with no conflict, and the second one's shape breaks the first one's search
    given = Counter(target.id for node in ast.parse(engine.decode((SRC / name).read_bytes())).body if isinstance(node, ast.Assign) for part in node.targets
                    for target in ast.walk(part) if isinstance(target, ast.Name))
    assert (bool(given), [one for one, times in given.items() if times > 1]) == (True, [])
