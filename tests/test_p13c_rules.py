"""The password's shapes that no list named (the expectation of P13c; decisions 58, 64 and 183): a row a form, by P12's own marks and its own search, through every rule and the engine. A row that
blocks names its excerpt, over which an exception's sha256 is taken, and nothing else may be found; a failure shows no value.
"""
import pytest

from privacy_kit import cli, engine
from privacy_kit.engine import Engine
from test_p12_rules import filled, searched  # noqa: F401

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
    }.items()},
    "password, a default with braces of its own": ("a.sh", "<K>=${X:-ab{cd}<w>}", "${X:-ab{cd}<w>}"), "password, the same in a properties file": ("a.properties", "db.<K>=${PW:a{b}<w>}", "${PW:a{b}<w>}"),
    "password, one inside a command": ("a.sh", '<K>="$(longcommand -p "${PW:-<words>}")"', "$(longcommand -p "),  # as before: what reads a default that starts the value does not see it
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
        "another's text, in the next line": ("a.yaml", '{{ .Values.pw }}\nname: {{ .Values.name | default "<words>" }}'),
    }.items()},
}


@pytest.mark.parametrize("place", FIRST)
def test_a_template_s_text_counts_wherever_v1_0_0_stops_it(searched, place):  # noqa: F811  # W1: the grid's own places, by its kinds of value
    file, form, taken = FIRST[place]
    assert [kind for kind in KINDS if searched(f"{place}, {kind}", file, form.replace("§", kind), taken) != {("password_assignment", True)}] == []


@pytest.mark.parametrize("place", NAMES)
def test_where_a_name_is_asked_for_a_password_counts_and_a_name_does_not(searched, place):  # noqa: F811  # W2
    file, form, taken = NAMES[place]
    names = {"admin_<K>", "super<S>", "my<S><K>", "verde/campo/novo", "acme.prod"}
    found = {kind for kind in KINDS if searched(f"{place}, {kind}", file, form.replace("§", kind), taken) == {("password_assignment", True)}}
    assert (names & found, {"<v>", "<words>", "azul$verde99"} - found) == (set(), set())


@pytest.mark.parametrize("case", BLOCKS)
def test_these_forms_block(searched, case):  # noqa: F811
    file, form, excerpt = BLOCKS[case]
    kinds = {"url": "url_credentials", "cpf": "cpf", "cnpj": "cnpj_numeric"}
    assert searched(case, file, form, excerpt) == {(kinds.get(case.split(",")[0], "password_assignment"), True)}


@pytest.mark.parametrize("case", PASSES)
def test_these_forms_pass(searched, case):  # noqa: F811
    assert searched(case, *PASSES[case]) == set()


def test_each_function_of_a_template_has_its_place(searched):  # noqa: F811  # W3: whose text is the value itself, and which asks for a name
    given = "or default d coalesce ternary b64enc quote squote print htpasswd bcrypt".split()
    asked = ("lookup query include template tpl index get env expandenv file templatefile glob required fail eq ne haskey secret vault split splitlist trimprefix trimsuffix trimleft trimright trimall hasprefix hassuffix "
             "contains date strftime").split()
    assert [name for name in given if searched(name, "a.yaml", f'<K>: {{{{ {name} "<words>" }}}}', f'{{{{ {name} "<words>" }}}}') != {("password_assignment", True)}] == []
    assert [name for name in asked if searched(name, "a.yaml", f'<K>: "{{{{ {name} "app/<K>s" }}}}"') != set()] == []


HOSTILE = {  # as P12's: what comes first, what repeats, how it ends
    "a template's texts": ("a.yaml", "<K>: {{ ", '"a b c d e" ', "}}"), "a template's functions": ("a.yaml", "<K>: {{ ", 'include "a_b_c_d_e" ', "}}"), "a template's brackets": ("a.yaml", "<K>: {{ ", '(x "a_b_c_d" ', "}}"),
    "templates in a line": ("a.yaml", "", '<K>: {{ x | default "a" }} ', ""),
}


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_text_ends_in_time(monkeypatch, name):  # P12's own bounds: a quarter of the size limit, with ten times the search's
    file, *parts = HOSTILE[name]
    monkeypatch.setattr(engine, "TIMEOUT", 20)
    head, unit, tail = (filled(name, part) for part in parts)
    text = head + unit * ((engine.SIZE_LIMIT // 4 - len(head + tail)) // len(unit)) + tail
    with Engine(list(cli.RULES)) as searcher:
        assert searcher.search(text, "content", file)[1] is None
