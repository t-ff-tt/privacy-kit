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
import uuid
from collections import Counter
from pathlib import Path

import pytest

from evaluation import filler, planted
from privacy_kit import cli, engine
from privacy_kit.engine import Engine
from repos import ENVIRONMENT, git, made
from venvs import make_venv

SRC = Path(__file__).resolve().parent.parent / "src" / "privacy_kit"
HEX, BAR = "0123456789abcdef", "\\"  # a case's name holds no bar, which pytest would double in its id


def of(alphabet, size):
    return lambda g: "".join(g.choice(alphabet) for _ in range(size))


MARKS = {
    "at": lambda g: "@", "u": lambda g: "://", "sk": lambda g: "sk-", "ghs": lambda g: "ghs_", "xoxb": lambda g: "xoxb-",
    "v": planted.secret, "words": lambda g: "-".join(filler.word(g) for _ in range(3)), "under": lambda g: "_".join(filler.word(g) for _ in range(2)),
    "jwt": lambda g: planted.app_token(g).split("_", 2)[2], "a24": lambda g: "x" + of(string.ascii_letters + string.digits, 23)(g), "a48": of(string.ascii_letters + string.digits, 48), "s22": of(string.ascii_letters + string.digits + "-_", 22),
    "h32": of(HEX, 32), "h64": of(HEX, 64), "d8": lambda g: planted.number(g, 8, "123456789"), "uuid": lambda g: str(uuid.UUID(int=g.getrandbits(128))),
    "mail": planted.email, "link": lambda g: planted.email(g).replace("@", "%40"), "json": lambda g: planted.email(g).replace("@", "\\u0040"),
    "twice": lambda g: planted.email(g).replace("@", "\\\\u0040"), "html": lambda g: planted.email(g).replace("@", "&#64;"), "w": filler.word,
    "plus": lambda g: planted.email(g).replace("@", "%2B" + filler.word(g) + "%40"), "dense": lambda g: filler.word(g) + "@" + "2x.com.br",
    "id": lambda g: planted.meta_id(g, False), "parent": lambda g: planted.meta_id(g, True), "phone": lambda g: "55119" + of("2345678", 8)(g),
    **{f"n{size}": lambda g, size=size: planted.number(g, size, "123456789") for size in (10, 14, 15, 20, 44, 128, 129)},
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


KINDS = {kind.split("_")[0]: kind for kind in ("url_credentials", "token", "email", "meta_user_id")}  # a case's name starts with its rule's
DECORATORS = {"Python": "<at>pytest.fixture", "a route": '<at>app.route("/x")', "TypeScript": "<at>core.Component({", "Java": "<at>Builder.Default", "Razor": "<at>Model.Title"}
BLOCKS = {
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
    "token, a name in camel case": ("a.js", "x = '<sk>loadingIndicatorWrapperOuter'", "<sk>loadingIndicatorWrapperOuter"),  # TN5: a known false alarm that stays
}
PASSES = {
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
    "token, a name that starts as one": ("a.py", "<ghs>hazard_statement_codes_table = 1"),  # TN2
    "token, a marker in it": ("a.log", "t <ghs>1_eyJ<a48>EXAMPLE<a48>"),
    **{f"token, {name}": ("a.css", f".<sk>{form} x") for name, form in {  # TN3: words alone after sk-
        "a loader's class": "loading-indicator-wrapper", "a library's class": "toggleable__label-arrow", "a short number": "grid-column-width-12", "a capital first": "SK-Chirp3-HD-Achernar",
        "an SSH key's type": "ecdsa-sha2-nistp256-cert-v01", "a placeholder": "YOUR_OPENAI_API_KEY_HERE"}.items()},
}


@pytest.mark.parametrize("case", BLOCKS)
def test_these_forms_block(searched, case):
    assert searched(case, *BLOCKS[case]) == {(KINDS[case.split(",")[0]], True)}


@pytest.mark.parametrize("case", PASSES)
def test_these_forms_pass(searched, case):
    assert searched(case, *PASSES[case]) == set()


HOSTILE = {  # LM2: a file, then what opens its text, what fills it and what ends it
    "braces": ("a.txt", "a<u>", "{", ""), "doubled braces": ("a.txt", "a<u>", "{{", ""), "variables": ("a.txt", "a<u>", "${a", ""), "defaults": ("a.txt", "a<u>", "${a:-b}", ""),
    "fields": ("a.txt", "a<u>u:", "{a}", "<at>{h}"), "ats": ("a.txt", "a<u>u:p", "<at>!", ""), "spaces after the end": ("a.txt", 'a<u>u:p<at>"', " ", ""), "commas": ("a.txt", "a<u>", "a,", ""),
    "words": ("a.txt", "<sk>", "A-", "aB"), "separators": ("a.txt", "<sk>", "_-", "aB"), "an id": ("a.txt", "<ghs>", "12", ""), "dots": ("a.txt", "<ghs>1_eyJaaaa", ".ab", ""),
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


EXCEPTED = {  # a form, the type and the excerpt that a list of v1.0.0's has, and what is left
    "url, a user's default": ("a.yml", "u db<u>${U:-app}:<v><at>db.internal/x", "url_credentials", "-app}:<v>", ["a.yml:1: url_credentials"]),  # UR2: accepted (decision 181)
    "email, a base's login": ("a.yml", "url: postgres<u><link>:<v><at>db.x.com.br/x", "url_credentials", "<v>", ["a.yml:1: email"]),  # EA7: accepted (decision 181)
    "email, with both signs": ("a.sh", "ftp <link><at>ftp.x.com.br", "email", "<link><at>ftp.x.com.br", []),  # EA4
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


@pytest.mark.parametrize("name", ["rules.py", "personal.py", "engine.py"])
def test_no_name_is_given_twice_in_a_module(name):  # Git merges two of a name with no conflict, and the second one's shape breaks the first one's search
    given = Counter(target.id for node in ast.parse((SRC / name).read_text()).body if isinstance(node, ast.Assign) for part in node.targets
                    for target in ast.walk(part) if isinstance(target, ast.Name))
    assert (bool(given), [one for one, times in given.items() if times > 1]) == (True, [])
