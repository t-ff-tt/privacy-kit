"""Rule: the identity check (2.8): the author, the committer, the tagger
and each identity trailer must be an exact pair on .privacy-kit/identities.
Every e-mail is in a reserved domain, and every name is made of syllables."""

from lib import case as C
from lib import files as F
from lib import text as T

TYPE = "identity"
SOB = "Signed-off-by"
CAB = "Co-authored-by"


def split(ident):
    name, rest = ident.split(" <", 1)
    return name, rest[:-1]


def near_name(rng, ident):
    name, mail = split(ident)
    first, last = name.split(" ", 1)
    vowels = [i for i, c in enumerate(last) if c in "aeiou"]
    i = vowels[-1]
    new = rng.choice([v for v in "aeiou" if v != last[i]])
    return "%s %s <%s>" % (first, last[:i] + new + last[i + 1:], mail)


def near_mail(rng, ident):
    name, mail = split(ident)
    local, dom = mail.split(T.AT, 1)
    return "%s <%s%s%s>" % (name, local + rng.choice("bdgkpvz") + "a", T.AT, dom)


def near_domain(rng, ident):
    name, mail = split(ident)
    local, dom = mail.split(T.AT, 1)
    while True:
        other = T.reserved_domain(rng)
        if other != dom:
            return "%s <%s%s%s>" % (name, local, T.AT, other)


def pick(rng, listed, how):
    """An identity for one place: on the list, or off it in some way."""
    if how == "in":
        return listed[rng.randrange(len(listed))]
    if how == "out":
        while True:
            x = T.identity(rng)
            if x not in listed:
                return x
    base = listed[rng.randrange(len(listed))]
    fn = {"name": near_name, "mail": near_mail, "domain": near_domain}[how]
    return fn(rng, base)


def make(author="in", committer="in", tagger=None, trailers=(), near=False):
    def build(rng):
        listed = []
        while len(listed) < 3:
            x = T.identity(rng)
            if x not in listed:
                listed.append(x)
        a = pick(rng, listed, author)
        c = pick(rng, listed, committer)
        lines = []
        for key, how in trailers:
            lines.append("%s: %s" % (key, pick(rng, listed, how)))
        msg, _, tnums = F.message(rng, [], lines)
        findings = []
        if author != "in":
            findings.append(C.finding(TYPE, "author"))
        if committer != "in":
            findings.append(C.finding(TYPE, "committer"))
        for (key, how), n in zip(trailers, tnums):
            if how != "in":
                findings.append(C.finding(TYPE, "trailer", None, n))
        tag = None
        if tagger is not None:
            t = pick(rng, listed, tagger)
            tm, _ = F.tag_message(rng)
            tag = {"name": F.tag_name(rng), "tagger": t, "message": tm}
            if tagger != "in":
                findings.append(C.finding(TYPE, "tagger"))
        files = [F.clean_file(rng), C.identities_file(listed)]
        return C.new(files, C.both(C.outcome(findings)), near_miss=near,
                     message=msg, author=a, committer=c, tag=tag)
    return build


CASES = [
    ("01", make(author="out")),
    ("02", make(committer="out")),
    ("03", make(author="out", committer="out")),
    ("04", make(tagger="out")),
    ("05", make(trailers=[(SOB, "out")])),
    ("06", make(trailers=[(CAB, "out")])),
    ("07", make(author="out", trailers=[(SOB, "in")])),
    ("08", make(trailers=[(SOB, "in"), (CAB, "out")])),
    ("09", make(tagger="out", trailers=[(CAB, "out")])),
    ("10", make(author="out", tagger="in")),
    ("11", make(committer="out", trailers=[(CAB, "in")])),
    ("12", make()),
    ("13", make(trailers=[(SOB, "in")])),
    ("14", make(tagger="in")),
    ("15", make(trailers=[(SOB, "in"), (CAB, "in")], tagger="in")),
    ("16", make(trailers=[(CAB, "in")])),
    ("17", make(author="name", near=True)),
    ("18", make(author="mail", near=True)),
    ("19", make(trailers=[(SOB, "name")], near=True)),
    ("20", make(tagger="mail", near=True)),
    ("21", make(committer="domain", near=True)),
    ("22", make(trailers=[(CAB, "domain")], near=True)),
    ("23", make(trailers=[(SOB, "in"), (CAB, "in")], near=True)),
]

CLOSED = True
