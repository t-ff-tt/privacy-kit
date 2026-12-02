"""Rule: the private terms (2.5), measured with a fake list the case brings:
a substring, ignoring case and accents; a word: line matches the whole word
only; comment lines and blank lines are ignored. The owner's list never
comes in. Each case sets its own message, author and committer."""

from lib import case as C
from lib import files as F
from lib import text as T

TYPE = "private_term"
ACUTE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}


def accent(rng, term):
    idx = [i for i, c in enumerate(term) if c in ACUTE]
    i = rng.choice(idx)
    return term[:i] + ACUTE[term[i]] + term[i + 1:]


def change_one(rng, term):
    i = rng.randrange(0, len(term), 2)
    c = rng.choice([x for x in T.CONS if x != term[i]])
    return term[:i] + c + term[i + 1:]


def terms_text(lines):
    return "".join(l + "\n" for l in lines)


def make(where, form="plain", listed="plain", block=True, near=False, extra=0,
         comment=False):
    """where: md, py, csv, json, yaml, txt, path or message. form: how the
    term shows in the text. listed: how the list writes it."""
    def build(rng):
        terms = []
        while len(terms) < 1 + extra:
            t = T.fake_term(rng)
            if t not in terms:
                terms.append(t)
        term = terms[0]
        if form == "plain":
            shown = term
        elif form == "upper":
            shown = term.upper()
        elif form == "accent":
            shown = accent(rng, term)
        elif form == "inside":
            shown = T.word(rng, 1, 1) + term + T.word(rng, 1, 1)
        elif form == "split":
            shown = term[:2] + " " + term[2:]
        elif form == "changed":
            shown = change_one(rng, term)
        elif form == "glued":
            shown = term + T.word(rng, 1, 1)
        elif form == "absent":
            shown = T.word(rng)
        else:
            raise ValueError(form)
        if listed == "plain":
            first = term
        elif listed == "accent":
            first = accent(rng, term)
        elif listed == "word":
            first = "word:" + term
        elif listed == "comment":
            first = "# " + term
        else:
            raise ValueError(listed)
        lines = ["# " + T.word(rng)] if comment else []
        lines += [first] + terms[1:]
        if comment:
            lines += [""]
        if listed == "comment":
            lines.append(T.fake_term(rng))
        who = T.identity(rng)
        files = [C.identities_file([who])]
        line = "%s %s %s %s" % (T.cap(T.word(rng)), T.word(rng), shown, T.word(rng))
        if where == "path":
            path = "%s/%s/%s.md" % (T.word(rng), shown, T.word(rng))
            f, _ = F.make_file(rng, "md", path=path)
            files.insert(0, f)
            msg, _, _ = F.message(rng)
            finding = C.finding(TYPE, "path", path, None)
        elif where == "message":
            msg, nums, _ = F.message(rng, [line])
            files.insert(0, F.clean_file(rng))
            finding = C.finding(TYPE, "message", None, nums[0])
        else:
            if where in ("md", "txt"):
                planted = line
            else:
                planted = F.embed(rng, where, shown)
            f, nums = F.make_file(rng, where, [planted])
            files.insert(0, f)
            msg, _, _ = F.message(rng)
            finding = C.finding(TYPE, "content", f["path"], nums[0])
        exp = C.both(C.block([finding]) if block else C.passes())
        return C.new(files, exp, near_miss=near, message=msg, author=who,
                     committer=who, terms=terms_text(lines))
    return build


CASES = [
    ("01", make("md")),
    ("02", make("py")),
    ("03", make("csv")),
    ("04", make("json")),
    ("05", make("path")),
    ("06", make("message")),
    ("07", make("txt", form="upper")),
    ("08", make("md", form="accent")),
    ("09", make("yaml", listed="accent")),
    ("10", make("txt", form="inside")),
    ("11", make("md", listed="word")),
    ("12", make("json", extra=2, comment=True)),
    ("13", make("md", form="absent", block=False)),
    ("14", make("txt", form="split", block=False)),
    ("15", make("py", form="changed", block=False)),
    ("16", make("json", form="absent", block=False, extra=2)),
    ("17", make("message", form="changed", block=False)),
    ("18", make("md", form="glued", listed="word", block=False, near=True)),
    ("19", make("txt", listed="comment", block=False, near=True)),
    ("20", make("md", form="upper", listed="accent", near=True)),
    ("21", make("txt", form="inside", listed="word", block=False, near=True)),
    ("22", make("csv", form="split", block=False, near=True, comment=True)),
    ("23", make("md", form="accent", listed="word", near=True)),
]

CLOSED = True
