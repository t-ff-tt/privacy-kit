"""The password's shapes that no list named, and the punctuated CPF and CNPJ glued to a letter (the expectation of P13c; decisions 56, 58, 64 and 183): a row a form, by P12's own marks and
its own search, through every rule and the engine. A row that blocks names its excerpt, over which an exception's sha256 is taken, and nothing else may be found; a failure shows no value.
"""
import string

import pytest

from privacy_kit import cli, engine, rules
from privacy_kit.engine import Engine
from test_p12_rules import MARKS, filled, of, searched  # noqa: F401

MARKS |= {"az88": lambda g: of(string.ascii_letters + string.digits, 86)(g) + "==", "azpub": lambda g: "Eby8vdM02xN" + of(string.ascii_letters + string.digits, 75)(g) + "==", "cosmos": lambda g: "C2y6yDjf5/" + of(string.ascii_letters + string.digits, 76)(g) + "==", "az44": lambda g: of(string.ascii_letters + string.digits, 43)(g) + "=", "b": lambda g: of(string.ascii_letters + string.digits, 20)(g)}
KINDS = ("<v>", "super<S>", "admin_<K>", "my<S><K>", "Primavera.2024", "acme.prod", "verde/campo/novo", "azul$verde99", "pa$$<words>", "<words>", "${x}<words>")  # one that reads as a key's name, a file's, a path, a variable
FIRST = {  # W: a template's text, where v1.0.0 stops the whole, by its own cut: (the file, the form, what v1.0.0 took)
    "a default": ("a.yaml", '<K>: "{{ .Values.pw | default "§" }}"', "{{ .Values.pw | default "), "a default with no space": ("a.yaml", '<K>: {{.Values.pw|default "§"}}', "{{.Values.pw|default"),
    "between single quotes": ("a.yaml", "<K>: '{{ pw | default('§') }}'", "{{ pw | default("), "after or": ("a.yaml", '<K>: "{{ or .Values.pw "§" }}"', "{{ or .Values.pw "),
    "after a variable named as a function": ("a.yaml", '<K>: "{{ or .Values.<S>.pw "§" }}"', "{{ or .Values.<S>.pw "), "after one named file": ("a.yaml", '<K>: "{{ or .Values.file.pw "§" }}"', "{{ or .Values.file.pw "),
    "after one named index": ("a.yaml", '<K>: "{{ coalesce .Values.index "§" }}"', "{{ coalesce .Values.index "), "in Jinja's or": ("a.yml", '<K>: "{{ pw or "§" }}"', "{{ pw or "),
    "in Jinja's else": ("a.yml", '<K>: "{{ pw if pw else "§" }}"', "{{ pw if pw else "), "after a test that names a value": ("a.yml", '<K>: "{{ pw if mode is eq "prod" else "§" }}"', "{{ pw if mode is eq "),
    "after a call that closed": ("a.yaml", '<K>: "{{ or (get .Values "pw") "§" }}"', "{{ or (get .Values "), "a workflow's alternative": ("a.yml", "<K>: ${{secrets.PW||'§'}}", "${{secrets.PW||"),
    "Terraform's condition": ("a.tf", '<K> = "${var.env == "prod" ? var.pw : "§"}"', "${var.env == "), "Terraform's coalesce": ("a.tf", '<K> = "${coalesce(var.pw, "§")}"', "${coalesce(var.pw, "),
    "the first side of Terraform's condition": ("a.tf", '<K> = "${var.env == "prod" ? "§" : var.pw}"', "${var.env == "), "a map's own value, after a colon": ("a.yml", "<K>: '{{ fetch({'pw': '§'}) }}'", "{{ fetch({"),
    "the default of Terraform's lookup": ("a.tf", '<K> = "${lookup(var.db, "pw", "§")}"', "${lookup(var.db, "), "a function of a value": ("a.tf", '<K> = "${base64encode("§")}"', "${base64encode("),
    "a map's own value": ("a.tf", '<K> = "${templatefile("a.tpl", {pw = "§"})}"', "${templatefile("), "a list's": ("a.tf", '<K> = "${joined("", ["§"])}"', "${joined("),
    "a default deep in a map": ("a.yaml", '<K>: "{{ (dig "db" "pw" "§" .Values) }}"', "{{ (dig "),
    # W7: in a call or a keyword of its own, inside a function that asks for a name; and between backticks
    "a default in a call of its own": ("a.yaml", '<K>: "{{ tpl (default "§" .Values.pw) . }}"', "{{ tpl (default "), "the same, given to a chart's template": ("a.yaml", '<K>: "{{ include "a.b" (default "§" .Values.pw) }}"', "{{ include "),
    "a map's value, given to one": ("a.yaml", '<K>: "{{ include "a.b" (dict "value" "§") }}"', "{{ include "), "the default of Jinja's lookup": ("a.yml", "<K>: '{{ lookup('env', 'PW', default='§') }}'", "{{ lookup("),
    "a default between backticks": ("a.yaml", "<K>: {{.Values.pw|default `§`}}", "{{.Values.pw|default"),
}
NAMES = {  # W: where a name is asked for, a key's name and a path are one, and a password is not
    "Helm's index": ("a.yaml", '<K>: "{{ index .Values.map "§" }}"', "{{ index .Values.map "), "a chart's template": ("a.yaml", '<K>: "{{ include "§" . }}"', "{{ include "),
    "a chart's file": ("a.yaml", '<K>: "{{ .Files.Get "§" }}"', "{{ .Files.Get "), "Terraform's lookup": ("a.tf", '<K> = "${lookup(var.db, "§")}"', "${lookup(var.db, "),
    "Terraform's file": ("a.tf", '<K> = "${templatefile("§", {})}"', "${templatefile("), "a map's key": ("a.tf", '<K> = "${jsonencode({"§" = var.pw})}"', "${jsonencode({"),
}
BLOCKS = {
    # W: a template that v1.0.0 lets pass, with a text in a value's place; its excerpt is the template, whole
    **{f"password, in a value's place: {name}": (file, f"<K>: {form}" if form[0] != "'" else f"<K>: {form}", form.strip("\"'") if form[:2] in ('"{', '"$', "'{") else form) for name, (file, form) in {
        "a default after a space": ("a.yaml", '{{ .Values.pw | default "<words>" }}'), "one between quotes of two kinds": ("a.yml", "\"{{ pw | default('<words>') }}\""), "a text that a filter takes": ("a.yaml", '{{ "<v>" | b64enc }}'),
        "one that Ansible hashes": ("a.yml", "\"{{ '<words>' | password_hash('sha512') }}\""), "a workflow's alternative": ("a.yml", "${{ secrets.PW || '<words>' }}"), "one between quotes": ("a.yml", "\"${{ secrets.PW || '<words>' }}\""),
        "one after a condition": ("a.yml", "${{ inputs.pw != '' && inputs.pw || '<words>' }}"), "Jinja's else": ("a.yml", "\"{{ pw if env == 'production' else '<words>' }}\""), "coalesce": ("a.yaml", '{{ coalesce .Values.a .Values.b "<words>" }}'),
        "or, after a variable named as a function": ("a.yaml", '{{ or .Values.<S>.pw "<words>" }}'), "ternary": ("a.yaml", '{{ ternary "<words>" .Values.pw .Values.dev }}'), "a default in a call": ("a.yaml", '{{ default "<words>" (get .Values "pw") }}'),
        "a user's own hash": ("a.yaml", '{{ htpasswd .Values.user "<words>" }}'), "the first of a list": ("a.yml", "\"{{ ['<words>'] | first }}\""), "a trimmed template": ("a.yaml", '{{- .Values.pw | default "<words>" -}}'),
        "what a condition gives": ("a.yml", "${{ github.ref == 'x' && '<words>' || secrets.B }}"), "between brackets": ("a.yaml", '{{ .Values.pw | default ("<words>") }}'), "the only thing there": ("a.yml", "\"{{ '<words>' }}\""), "after a call that closed": ("a.yml", "\"{{ lookup('env', 'PW') | default('<words>') }}\""),
        "one with an escaped quote in it": ("a.yaml", "'{{ \"ab\\\"<words>\" | b64enc }}'"),
    }.items()},
    "password, a default with an escaped quote in it": ("a.yaml", '<K>: "{{ .Values.pw | default "ab\\"<words>" }}"', "{{ .Values.pw | default "),  # W8
    "password, a default with braces of its own": ("a.sh", "<K>=${X:-ab{cd}<w>}", "${X:-ab{cd}<w>}"), "password, the same in a properties file": ("a.properties", "db.<K>=${PW:a{b}<w>}", "${PW:a{b}<w>}"),
    "password, one inside a command": ("a.sh", '<K>="$(longcommand -p "${PW:-<words>}")"', "$(longcommand -p "),  # as before: what reads a default that starts the value does not see it
    # S: a connection string inside a text
    **{f"password, in a connection string: {name}": (file, form, "<v>") for name, (file, form) in {
        "SQL Server's": ("a.cs", 'var c = "Server=db;Database=x;User Id=app;Password=<v>;";'), "with a port": ("a.json", '"Main": "Server=tcp:db,1433;Password=<v>;Encrypt=True"'), "its short name": ("web.config", '<add connectionString="Data Source=db;Uid=app;Pwd=<v>" />'),
        "Oracle's": ("a.cs", 'Open("Data Source=//db:1521/x;User Id=app;Password=<v>;")'), "the password first": ("a.cs", '"Password=<v>;Server=db;"'), "spaces around its sign": ("a.cs", '"Server = db; User Id = app; Password = <v>;"'),
        "JDBC's": ("a.java", 'String u = "jdbc:postgresql<u>db/x?user=app&password=<v>";'), "JDBC's in XML": ("a.xml", "<url>jdbc:mysql<u>db/x?user=app&amp;password=<v></url>"), "Postgres's own": ("a.py", 'connect("host=db user=app password=<v> dbname=x")'),
        "in a message": ("message", "try host=db user=app password=<v>\n"), "in a log": ("a.log", "2024-01-02 dsn host=db port=5432 passwd=<v> sslmode=require"), "in prose": ("README.md", "Use `Server=db;Uid=app;Pwd=<v>;` here."),
        "a digit alone tells it": ("a.cs", '"Host=db;Username=app;Password=<v>"'), "aligned signs": ("a.cs", '"Server    =db;Password  =<v>;"'),
    }.items()},
    "password, in a connection string: words and a sign": ("a.cs", '"Server=db;Password=<Word>!;"', "<Word>!"), "password, in a connection string: words and an @": ("a.cs", '"Server=db;Password=p<at><Word>;"', "p<at><Word>"),
    "password, Azure's storage key": ("a.cs", '"AccountName=x;AccountKey=<az88>;EndpointSuffix=y"', "<az88>"), "password, the same in a configuration file": ("a.yml", "conn: AccountName=x;AccountKey=<az88>", "<az88>"),
    "password, Azure's shared access key": ("a.json", '"Endpoint=sb<u>x/;SharedAccessKeyName=y;SharedAccessKey=<az44>"', "<az44>"),
    # S: the files where a tool keeps its own credential
    "password, npm's token": (".npmrc", "//r.test/:_authToken=<v>\n", "<v>"), "password, npm's password": ("web/.npmrc", "//r.test/:_<K>=<b64>", "<b64>"),
    "password, npm's user and password": (".npmrc", "//r.test/:_auth=<b>==\n", "<b>=="), "password, the same with Windows' line ends": (".npmrc", "//r.test/:_auth=<b>==\r\nx=1\r\n", "<b>=="), "password, PyPI's": (".pypirc", "[pypi]\nusername = __token__\n<K> = <v>\n", "<v>"),
    "password, .netrc's": (".netrc", "machine h.test login app password <v>\n", "<v>"), "password, .netrc's in the next line": ("_netrc", "machine h.test\nlogin app\npassword\n  <v>\n", "<v>"),
    # URL: a default that ends in a key's word, in a URL whose user has a default too, as v1.0.0 (class 8 keeps a key's word alone)
    "url, a default that ends in a key's word": ("compose.yml", "url: postgres<u>${U:-app}:${P:-super<S>}<at>db/x", "${P:-super<S>}"),
    # N
    **{f"cpf, glued: {name}": (file, form, "<cpf>") for name, (file, form) in {"to a letter before": ("a.txt", "a<cpf> x"), "to a _ before": ("a.txt", "contrato_<cpf>"), "to a letter after": ("a.txt", "<cpf>a"), "to a _ after": ("a.txt", "<cpf>_final")}.items()},
    **{f"cnpj, glued: {name}": (file, form, "<cnpj>") for name, (file, form) in {"to a letter before": ("a.txt", "cnpj<cnpj>"), "to a _ before": ("a.txt", "nota_<cnpj>"), "to a letter after": ("a.txt", "<cnpj>a"), "to a _ after": ("a.txt", "<cnpj>_a")}.items()},
}
PASSES = {
    # W: a template that v1.0.0 lets pass, with no text in a value's place
    **{f"a template, {name}": (file, f"<K>: {form}") for name, (file, form) in {
        "a message": ("a.yaml", '{{ required "Set the <K> of the database" .Values.pw }}'), "a chart's own template": ("a.yaml", '{{ include "common.names.<S>" . }}'), "a chart's file": ("a.yaml", '{{ .Files.Get "files/tls.key" | b64enc }}'),
        "a name that is built": ("a.yaml", '{{ printf "%s-postgresql" .Release.Name | quote }}'), "a default that is built": ("a.yaml", '{{ .Values.x | default (printf "%s-postgresql" .Release.Name) }}'), "a format's text": ("a.yml", "\"{{ '%s-credentials' | format(app) }}\""),
        "a text that % fills": ("a.yml", "\"{{ 'Bearer %s' % access }}\""), "a lookup": ("a.yml", "\"{{ lookup('password', '/dev/null length=16') }}\""), "a lookup's own option": ("a.yml", "\"{{ lookup('password', path, chars='ascii_letters') }}\""),
        "a text compared before": ("a.yml", "${{ 'pull_request' == github.event_name && secrets.A || secrets.B }}"), "one compared after": ("a.yml", "${{ github.event_name == 'pull_request' && secrets.A || secrets.B }}"),
        "a member of a list": ("a.yml", "\"{{ 'controlplane' in group_names }}\""), "none of it": ("a.yml", "\"{{ 'controlplane' not in group_names }}\""), "a branch's name": ("a.yml", "${{ startsWith(github.ref, 'refs/heads/main') && secrets.A || secrets.B }}"),
        "a hash of files": ("a.yml", "${{ hashFiles('**/package-lock.json') }}"), "the name of a secret": ("a.yml", "${{ secrets[github.ref == 'refs/heads/main' && 'PROD_DEPLOY_KEY' || 'STAGING_DEPLOY_KEY'] }}"),
        "one that is built": ("a.yml", "${{ secrets[format('DEPLOY_KEY_{0}', matrix.env)] }}"), "a default given to another call": ("a.yml", "\"{{ pw | default(creds.get('db_main_pw')) }}\""), "a variable alone": ("a.yaml", "{{ .Values.secrets.awsSecretsmanagerSessionToken }}"),
        "a short text": ("a.yaml", '{{ .Values.pw | default "short" }}'), "a marker": ("a.yaml", '{{ .Values.pw | default "changeme" }}'), "an example's mark": ("a.yml", "\"{{ lookup('env', 'PW') | default('CHANGE_ME', true) }}\""), "a key's word alone": ("a.yml", "\"{{ pw | default('<K>') }}\""), "its own variables alone": ("a.tf", '"${format("%s", "${var.a}-${var.b}")}"'), "a file by a variable": ("a.tf", '"${file("${path.module}/tls.key")}"'),
        "a name in a call of its own": ("a.yaml", '{{ include (default "postgresql.fullname" .Values.x) . }}'), "a default between backticks": ("a.yaml", "{{ .Values.pw | default `<words>` }}"),
        "another's text, in the next line": ("a.yaml", '{{ .Values.pw }}\nname: {{ .Values.name | default "<words>" }}'),
    }.items()},
    # S: what has a connection's words and no password
    **{f"a connection, {name}": row for name, row in {
        "SQL with parameters": ("a.cs", '"SELECT x FROM users WHERE UserName=@UserName AND Password=@Password"'), "PHP's": ("a.php", '"WHERE user = :user AND password = :password"'), "a question mark": ("a.java", '"UPDATE t SET password=? WHERE host=h"'),
        "an argument with a digit": ("a.py", "connect(host=h1, password=a1b2c3d4e5)"), "one after a call": ("a.py", "connect(host=h1) password=<v>"), "a function of SQL": ("a.sql", "SELECT 1 FROM users WHERE uid=7 AND password=SHA2(x,256);"), "a call's arguments": ("a.py", "connect(host=h, user=u, password=login_password)"), "the same with a digit": ("a.py", "connect(host=h1, password=read_pw_2(x))"),
        "a log that hides it": ("a.log", "user=ana host=db password=REDACTED"), "stars": ("a.log", "user=ana host=db password=********"), "a field": ("a.cs", '$"Server={h};Password={pw};"'), "a program's format": ("a.c", '"host=%s password=%s"'),
        "a variable": ("a.md", "`host=db password=$PGPASSWORD`"), "a placeholder": ("a.md", "`Server=db;Password=<your-password>;`"), "a build's own": ("web.config", '"Server=__DB_HOST__;Password=__DB_PASSWORD__;"'), "a key's own name": ("a.md", "`Server=db;Password=MyPassword;`"), "the same with a digit in it": ("web.config", '"Server=db;Password=__DB1_PASSWORD__;"'),
        "a shell's folder": ("a.log", "HOME=/root USER=root PWD=/srv/app/2024"), "no field beside it": ("a.md", "then password=<v> as said"), "a field on another line": ("a.md", "host=db\npassword=<v>"), "one after a quote": ("a.md", '"host=db" password=<v>'),
        "a longer key": ("a.txt", "host=db my.password=<v>"), "a short one": ("a.cs", '"Server=db;Password=a1b2c3;"'), "a name of Azure's": ("a.md", "AccountKey=<your-account-key>"), "a short key of Azure's": ("a.md", "AccountKey=<v>=="),
        "the key that Microsoft publishes for its storage emulator": ("compose.yml", "STORAGE: AccountName=devstoreaccount1;AccountKey=<azpub>;BlobEndpoint=x"),
        "the one of its Cosmos DB emulator": ("appsettings.Development.json", '"Cosmos": "AccountEndpoint=https<u>localhost:8081/;AccountKey=<cosmos>"'),
    }.items()},
    "npm, a variable": (".npmrc", "//r.test/:_authToken=${NPM_TOKEN}\nregistry=https<u>r.test/\n"), "npm, its other options": (".npmrc", "save-exact=true\nauth-type=legacy\n"), ".netrc, a variable": (".netrc", "machine h login u password $TOKEN\n"),
    ".netrc, no password": (".netrc", "machine h login u password\nmachine k login u\n"), ".netrc, a key's name": (".netrc", "machine h login u password yourpassword\n"), "PyPI, a variable": (".pypirc", "[pypi]\npassword = ${PYPI_TOKEN}\n"),
    "url, a default that is a key's word": ("compose.yml", "url: postgres<u>${U:-app}:${P:-<K>}<at>db/x"), "url, a default that stands twice": ("compose.yml", "url: postgres<u>${U:-<w>}:${P:-<w>}<at>db/x"),
    # N: what may be another number's own
    "a CPF after a digit": ("a.txt", "1<cpf>"), "a CPF before a digit": ("a.txt", "<cpf>1"), "a CPF after a decimal": ("a.txt", "1.<cpf>"), "a CNPJ after a capital": ("a.txt", "CNPJ<cnpj>"), "a CNPJ after a digit": ("a.txt", "1<cnpj>"), "a bare CPF after a _": ("a.txt", "x_<cpf11>"),
}


VARIABLES = {  # V: a shell's variable named as a key, in the names that people write: (the file, the form, what stops it, each type with its excerpt)
    "a user named as a key, in a script": ("deploy.sh", 'git push "https<u>x-access-token:${GH_TOKEN}<at>github.com/o/r.git" HEAD', {}), "in a workflow": ("ci.yml", "run: git clone https<u>x-access-token:${{secrets.GH_TOKEN}}<at>github.com/o/r", {}),
    "with no braces": ("deploy.sh", "git push https<u>x-access-token:$GH_TOKEN<at>github.com/o/r", {}), "from a command": ("deploy.sh", 'git push "https<u>x-access-token:$(app-token)<at>github.com/o/r"', {}),
    "a message": ("compose.yml", "DB_PASSWORD: ${DB_PASSWORD:?Variable not set}", {}), "a message alone": ("a.sh", ': "${DB_PASSWORD:?Variable not set}"', {}), "one with a lone quote": ("compose.yml", "DB_PASSWORD: ${DB_PASSWORD:?DB_PASSWORD isn't set}", {}),
    "a message in a URL": ("compose.yml", "url: postgres<u>app:${DB_PASSWORD:?Variable not set}<at>db/app", {}), "a message in a command": ("a.sh", '<K>="$(cmd "${DB_PASSWORD:?Variable not set}")"', {}),
    "a short default in a URL": ("compose.yml", "DATABASE_URL: postgres<u>${DB_USER:-app}:${DB_PASSWORD:-app}<at>db/app", {}), "a marker": ("compose.yml", "url: postgres<u>app:${DB_PASSWORD:-changeme}<at>db/app", {}), "another variable": ("a.sh", 'curl -H "X: ${GITHUB_TOKEN:-${GH_TOKEN}}" x', {}),
    # what goes on stopped, by the excerpt of before
    "a default of eight letters in a URL": ("compose.yml", "url: postgres<u>app:${DB_PASSWORD:-postgres}<at>db/app", {"password_assignment": "-postgres}<at>db/app"}), "the same alone": ("a.sh", 'run "${DB_PASSWORD:-postgres}"', {"password_assignment": "-postgres}"}),
    "a drawn default in a URL": ("compose.yml", "url: postgres<u>app:${DB_PASSWORD:-<v>}<at>db/app", {"password_assignment": "-<v>}<at>db/app", "url_credentials": "${DB_PASSWORD:-<v>}"}), "a drawn one alone": ("a.sh", 'run "${DB_PASSWORD:-<v>}"', {"password_assignment": "-<v>}"}),
    "what is glued after the brace": ("a.sh", "run ${DB_PASSWORD:-abc}def1234", {"password_assignment": "-abc}def1234"}), "what is drawn after an @": ("a.sh", "run ${DB_PASSWORD:-app}<at><v>", {"password_assignment": "-app}<at><v>"}),
    "a command that prints words": ("a.sh", 'run "${DB_PASSWORD:-$(printf <words>)}"', {"password_assignment": "-$(printf"}), "a key given one in a message": ("a.sh", ': "${DB_PASSWORD:?run with DB_PASSWORD=<v> first}"', {"password_assignment": "<v>"}),
    "a token written in the URL": ("deploy.sh", 'git push "https<u>x-access-token:<v><at>github.com/o/r"', {"password_assignment": "<v><at>github.com/o/r", "url_credentials": "<v>"}),
    "one glued to a variable": ("deploy.sh", 'git push "https<u>x-access-token:${X}<v><at>github.com/o/r"', {"password_assignment": "${X}<v><at>github.com/o/r", "url_credentials": "${X}<v>"}),
    "a default of words in it": ("deploy.sh", 'git push "https<u>x-access-token:${X:-<words>}<at>github.com/o/r"', {"password_assignment": "${X:-<words>}<at>github.com/o/r"}),
    "a variable and an @ in no URL": ("a.yml", "<K>: ${X}<at><v>", {"password_assignment": "${X}<at><v>"}), "a key before :? in a command, in no braces": ("a.sh", '<K>="$(cmd password:?Variable7 "x")"', {"password_assignment": "$(cmd password:?Variable7 "}),
}


@pytest.mark.parametrize("case", VARIABLES)
def test_a_shell_s_variable_is_no_password(case):
    file, form, stops = VARIABLES[case]
    text = filled(case, form)
    assert {(hit.type, text[hit.start:hit.end]) for rule in cli.RULES for hit in rule(text, "content", file)} == {(kind, filled(case, excerpt)) for kind, excerpt in stops.items()}


@pytest.mark.parametrize("place", FIRST)
def test_a_template_s_text_counts_wherever_v1_0_0_stops_it(searched, place):  # noqa: F811  # W1: the grid's own places, by its kinds of value
    file, form, taken = FIRST[place]
    assert [kind for kind in KINDS if searched(f"{place}, {kind}", file, form.replace("§", kind), taken) != {("password_assignment", True)}] == []


@pytest.mark.parametrize("place", NAMES)
def test_where_a_name_is_asked_for_a_password_counts_and_a_name_does_not(searched, place):  # noqa: F811  # W2
    file, form, taken = NAMES[place]
    names = {"admin_<K>", "super<S>", "my<S><K>", "Primavera.2024", "verde/campo/novo", "acme.prod"}
    found = {kind: searched(f"{place}, {kind}", file, form.replace("§", kind), taken) for kind in KINDS}
    assert found == {kind: set() if kind in names else {("password_assignment", True)} for kind in KINDS}


@pytest.mark.parametrize("case", BLOCKS)
def test_these_forms_block(searched, case):  # noqa: F811
    file, form, excerpt = BLOCKS[case]
    kinds = {"url": "url_credentials", "cpf": "cpf", "cnpj": "cnpj_numeric"}
    assert searched(case, file, form, excerpt) == {(kinds.get(case.split(",")[0], "password_assignment"), True)}


@pytest.mark.parametrize("case", PASSES)
def test_these_forms_pass(searched, case):  # noqa: F811
    assert searched(case, *PASSES[case]) == set()


def test_a_glued_number_in_a_file_s_name(tmp_path, monkeypatch, capsys):  # N: the bracket hides the number alone
    monkeypatch.chdir(tmp_path)
    name = filled("a path", "contrato_<cpf>.pdf")
    (tmp_path / name).write_text("x\n")
    assert cli.main(["--no-private-terms", "scan", name]) == 1
    assert capsys.readouterr().out.splitlines()[0] == "contrato_[cpf].pdf: in the path: cpf"


def test_each_function_of_a_template_has_its_place(searched):  # noqa: F811  # W3: whose text is the value itself, and which asks for a name
    given = "or default d coalesce ternary b64enc quote squote print htpasswd bcrypt".split()
    asked = ("lookup query include template tpl index get env expandenv file templatefile glob required fail eq ne haskey secret vault split splitlist trimprefix trimsuffix trimleft trimright trimall hasprefix hassuffix "
             "contains date strftime").split()
    assert [name for name in given if searched(name, "a.yaml", f'<K>: {{{{ {name} "<words>" }}}}', f'{{{{ {name} "<words>" }}}}') != {("password_assignment", True)}] == []
    assert [name for name in asked if searched(name, "a.yaml", f'<K>: "{{{{ x | {name} "app/<K>s" }}}}"') != set()] == []


def test_each_neighbour_says_that_a_string_is_a_connection(searched):  # noqa: F811  # S
    words = ("server=x", "Data Source=x", "host=x", "hostaddr=x", "HostName=x", "addr=x", "address=x", "User=x", "User Id=x", "UserName=x", "uid=x", "dbname=x", "Database=x", "Initial Catalog=x", "port=1", "endpoint=x", "jdbc:x", "x<u>y")
    assert [word for word in words if searched(word, "a.cs", f'"{word};Password=<v>;"', "<v>") != {("password_assignment", True)}] == []


def test_what_starts_as_no_password_does_is_none(searched):  # noqa: F811  # S: a variable, a field, a path, a parameter, a mark
    values = ("$PGPASS_1.x", "%PGPASS_1%", "#{pgpass_1}", "{pgpass_1}", "[pgpass_1]", "/run/pg/pass_1", "~/.pg/pass_1", ":pgpass_1", "<at>pgpass_1", "?pgpass_1", "(pgpass_1", "*pgpass_1*")
    assert [value for value in values if searched(value, "a.cs", f'"Server=db;Password={value};"') != set()] == []


def test_an_exception_of_before_still_lifts_its_string():  # S: the password inside a string that a key takes whole adds no second finding
    text = filled("whole", '<K> = "Server=db;User Id=app;Password=<v>;"')
    assert [text[hit.start:hit.end] for hit in rules.PasswordAssignment()(text, "content", "a.cs")] == [text.split('"')[1]]


def test_a_connection_s_neighbours_are_asked_once_a_string(monkeypatch):  # S: counted, with no clock
    asked, back, neighbours, ends = [], [], rules.BESIDE, rules.ENDS

    class Counted:
        def search(self, *args):
            asked.append(1)
            return neighbours.search(*args)

    class Bounded:
        search = ends.search

        def finditer(self, text, start, end):
            back.append(end - start)
            return ends.finditer(text, start, end)
    monkeypatch.setattr(rules, "BESIDE", Counted())
    monkeypatch.setattr(rules, "ENDS", Bounded())
    text = filled("many", "password=<v>;" * 50 + "host=db\n" + "password=<v>;" * 50)
    assert (len(rules.PasswordAssignment()(text, "content", "a.md")), len(asked), max(back) <= 500) == (50, 2, True)


HOSTILE = {  # as P12's: what comes first, what repeats, how it ends
    "a template's texts": ("a.yaml", "<K>: {{ ", '"a b c d e" ', "}}"), "a template's functions": ("a.yaml", "<K>: {{ ", 'include "a_b_c_d_e" ', "}}"), "a template's brackets": ("a.yaml", "<K>: {{ ", '(x "a_b_c_d" ', "}}"),
    "templates in a line": ("a.yaml", "", '<K>: {{ x | default "a" }} ', ""), "a connection's fields, no neighbour": ("a.md", "", "password=<v>;", ""), "the same between quotes": ("a.md", "", '"password=<v>" ', ""),
    "the same with a neighbour each": ("a.md", "", '"host=a;password=<v>" ', ""), "a field and blanks": ("a.md", "", "pwd =        ", ""), "keys that take a string with one": ("a.cs", "", '<K>="host=a;password=<v>" ', ""),
    "a CNPJ's periods": ("a.txt", "", "11.222.", ""), ".netrc's words": (".netrc", "", "password ", ""), "npm's": (".npmrc", "", "_auth=abcdefgh ", ""), "Azure's key, short": ("a.md", "", "AccountKey=abc", ""),
    "a variable's own name": ("a.sh", "", "${DB_PASSWORD:-app}<at>", ""), "a message that never closes": ("a.sh", "", "${DB_PASSWORD:?it is ", ""), "variables in variables": ("a.sh", "", "${DB_PASSWORD:-", ""), "a URL's user, over and over": ("a.sh", "", "https<u>x-token:$X<at>", ""),
}


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_text_ends_in_time(monkeypatch, name):  # P12's own bounds: a quarter of the size limit, with ten times the search's
    file, *parts = HOSTILE[name]
    monkeypatch.setattr(engine, "TIMEOUT", 20)
    head, unit, tail = (filled(name, part) for part in parts)
    text = head + unit * ((engine.SIZE_LIMIT // 4 - len(head + tail)) // len(unit)) + tail
    with Engine(list(cli.RULES)) as searcher:
        assert searcher.search(text, "content", file)[1] is None
