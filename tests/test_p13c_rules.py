"""The password's shapes that no list named (the expectation of P13c; decision 183), by P12's own marks and its own search, through every rule and the engine. First the proof of what must not be lost, before any
code of the step: the places where v1.0.0 stops a template for the text inside it, by its own cut, each with kinds of value that read as something else. What the code of now lets by there waits in WAITS.
"""
import pytest

from test_p12_rules import searched  # noqa: F401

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
WAITS = ["super<S>", "admin_<K>", "my<S><K>", "Primavera.2024", "acme.prod", "verde/campo/novo", "azul$verde99", "pa$$<words>", "${x}<words>"]  # what the code of now lets by in each of these places, against v1.0.0: the rule's own commit empties it


@pytest.mark.parametrize("place", FIRST)
def test_a_template_s_text_counts_wherever_v1_0_0_stops_it(searched, place):  # noqa: F811  # W1: the grid's own places, by its kinds of value
    file, form, taken = FIRST[place]
    assert [kind for kind in KINDS if searched(f"{place}, {kind}", file, form.replace("§", kind), taken) != {("password_assignment", True)}] == WAITS


@pytest.mark.parametrize("place", NAMES)
def test_where_a_name_is_asked_for_a_password_counts_and_a_name_does_not(searched, place):  # noqa: F811  # W2
    file, form, taken = NAMES[place]
    names = {"admin_<K>", "super<S>", "my<S><K>", "verde/campo/novo", "acme.prod"}
    found = {kind for kind in KINDS if searched(f"{place}, {kind}", file, form.replace("§", kind), taken) == {("password_assignment", True)}}
    assert (names & found, {"<v>", "<words>", "azul$verde99"} - found) == (set(), {"azul$verde99"} & set(WAITS))
