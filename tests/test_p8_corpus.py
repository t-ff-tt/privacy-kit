"""The corpus measure's second run (P8's expectation, C; decision 100): P5's R-07, no `+` before the glued `55`; P5's R-08, a
file whose search fails in the word's branch still read when the branch without the word ended; and the secrets' counts by a
class of path, fixed before the run. Every value is built at run time; the stand-in corpus is the one tests/test_corpus.py
writes.
"""
from caught import caught
from privacy_kit import personal
from tools import corpus


def forms(text):
    hits = [hit for rule in personal.rules(False) for hit in rule(text, "content", "a.txt") if hit.type == "phone"]
    return sorted({corpus.form(hit, text) for hit in hits})


def test_an_e164_number_is_not_a_glued_form():  # CO1, R-07
    from test_personal import mobile, rng
    text = f"call +55{''.join(mobile(rng('CO1')))} now\n"
    assert forms(text) == ["formatted"]


def test_fifty_five_glued_with_no_plus_stays_glued():  # CO2
    from test_personal import mobile, rng
    text = f"call 55{''.join(mobile(rng('CO2')))} now\n"
    assert forms(text) == ["glued"]


def why(seen):
    return caught((AttributeError,), lambda: corpus.unread(seen))


def test_a_failed_search_in_the_word_s_branch_keeps_the_file_read():  # CO3, R-08, beside the shipped branch's failure
    assert (why({"without": [("content", 1, "cpf", "bare")], "with": None}),
            why({"without": None, "with": [("content", 1, "cpf", "bare")]})) == (None, "search")


def test_a_failed_search_in_the_shipped_branch_sends_the_file_to_review():  # CO4
    assert (why({"without": None, "with": []}), why({"without": [], "with": []})) == ("search", None)


def classes(*names):
    return [caught((AttributeError,), lambda name=name: corpus.path_class(name)) for name in names]


def test_the_classes_of_path():  # CO5
    assert classes("tests/a.py", "src/test_a.py", "conftest.py", "docs/a.py", "notes/a.md", "examples/a.py", "src/a.py") == [
        "tests", "tests", "tests", "docs and examples", "docs and examples", "docs and examples", "the rest"]


def test_the_classes_edges():  # CO6
    assert classes("contest/a.py", "latest/a.py", "testimony.py", "Tests/a.py", "DOCS/a.py", "docs/test_a.md") == [
        "the rest", "the rest", "the rest", "tests", "docs and examples", "tests"]


def test_the_secrets_counts_by_class(tmp_path, capsys):  # CO7
    from test_corpus import filler, stand_in
    from test_personal import rng, word
    line = lambda seed: ("pass" + "word: " + '"' + "".join(word(rng(seed), 6) for _ in range(2)) + '"' + "\n").encode()
    files = filler(4) + [("tests/a.yaml", line("CO7a")), ("docs/b.yaml", line("CO7b")), ("deploy/c.yaml", line("CO7c"))]
    folder, manifest = stand_in(tmp_path, files)
    code = corpus.main(["secrets", "--folder", str(folder), "--manifest", str(manifest)])
    out = capsys.readouterr().out.splitlines()
    assert (code, [l for l in out if l.startswith("password_assignment: ")]) == (
        0, ["password_assignment: 3 files, 3 findings; files by class: tests 1, docs and examples 1, the rest 1"])
