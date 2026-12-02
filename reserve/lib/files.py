"""Files, messages and lines of each kind, with planted lines placed at
random among filler lines, and the line number of each planted line."""

from . import text as T

EXT = {
    "py": ".py", "js": ".js", "ts": ".ts", "sh": ".sh",
    "yaml": ".yaml", "toml": ".toml", "ini": ".ini", "conf": ".conf",
    "properties": ".properties", "csv": ".csv", "tsv": ".tsv",
    "json": ".json", "md": ".md", "txt": ".txt", "minjs": ".min.js",
}
DIRS = {
    "py": "src", "js": "web", "ts": "web", "sh": "scripts",
    "yaml": "config", "toml": "config", "ini": "config", "conf": "config",
    "properties": "config", "csv": "data", "tsv": "data", "json": "data",
    "md": "docs", "txt": "notes", "minjs": "static",
}


def default_path(rng, kind):
    return "%s/%s%s" % (DIRS[kind], T.word(rng), EXT[kind])


def filler_line(rng, kind):
    w = T.word
    if kind == "py":
        k = rng.randint(0, 2)
        if k == 0:
            return "import %s" % w(rng)
        if k == 1:
            return "def %s(%s):" % (w(rng), w(rng))
        return "    return %s" % w(rng)
    if kind in ("js", "ts"):
        if rng.randint(0, 1):
            return "const %s = %s(%s);" % (w(rng), w(rng), w(rng))
        return "function %s(%s) { return %s; }" % (w(rng), w(rng), w(rng))
    if kind == "sh":
        return "echo %s %s" % (w(rng), w(rng))
    if kind == "yaml":
        return "%s: %s" % (w(rng), w(rng))
    if kind == "toml":
        return '%s = "%s"' % (w(rng), w(rng))
    if kind in ("ini", "conf"):
        return "%s = %s" % (w(rng), w(rng))
    if kind == "properties":
        return "%s.%s=%s" % (w(rng), w(rng), w(rng))
    if kind == "csv":
        return ",".join(T.words(rng, 3))
    if kind == "tsv":
        return "\t".join(T.words(rng, 3))
    if kind == "json":
        return '  "%s": "%s"' % (w(rng), w(rng))
    if kind == "md":
        k = rng.randint(0, 2)
        if k == 0:
            return "- " + " ".join(T.words(rng, 3))
        if k == 1:
            return ""
        return T.sentence(rng)
    return T.sentence(rng)


def embed(rng, kind, value, key=None):
    """One line of the given kind that holds the value, with clean edges."""
    key = key or T.word(rng)
    if kind == "py":
        return '%s = "%s"' % (key, value)
    if kind in ("js", "ts"):
        return 'const %s = "%s";' % (key, value)
    if kind == "sh":
        return 'echo "%s"' % value
    if kind == "yaml":
        return '%s: "%s"' % (key, value)
    if kind == "toml":
        return '%s = "%s"' % (key, value)
    if kind in ("ini", "conf"):
        return "%s = %s" % (key, value)
    if kind == "properties":
        return "%s=%s" % (key, value)
    if kind == "csv":
        return "%s,%s,%s" % (T.word(rng), value, T.word(rng))
    if kind == "tsv":
        return "%s\t%s\t%s" % (T.word(rng), value, T.word(rng))
    if kind == "json":
        return '  "%s": "%s"' % (key, value)
    if kind == "md":
        return "%s %s: %s" % (T.cap(T.word(rng)), T.word(rng), value)
    if kind == "minjs":
        return 'var %s="%s"' % (key, value)
    return "%s %s %s %s." % (T.cap(T.word(rng)), T.word(rng), value, T.word(rng))


def _place(rng, filler, planted, first=0):
    """Insert planted lines among filler lines; return lines and numbers."""
    lines = list(filler)
    spots = []
    for p in planted:
        i = rng.randint(first, len(lines))
        lines.insert(i, None)
        spots = [s + 1 if s >= i else s for s in spots]
        spots.append(i)
    for s, p in zip(spots, planted):
        lines[s] = p
    return lines, [s + 1 for s in spots]


def make_lines(rng, kind, planted, n=None):
    n = n if n is not None else rng.randint(3, 7)
    if kind == "minjs":
        parts = []
        while sum(len(p) + 1 for p in parts) < 1600:
            parts.append("function %s(%s){return %s}" % (
                T.word(rng), T.word(rng), T.word(rng)))
            parts.append("var %s=%s(%s)" % (
                T.word(rng), T.word(rng), T.word(rng)))
        for p in planted:
            parts.insert(rng.randint(1, len(parts) - 1), p)
        return [";".join(parts) + ";"], [1 for _ in planted]
    if kind == "json":
        body, nums = _place(rng, [filler_line(rng, kind) for _ in range(n)], planted)
        out = []
        for i, line in enumerate(body):
            out.append(line + ("," if i < len(body) - 1 else ""))
        return ["{"] + out + ["}"], [k + 1 for k in nums]
    if kind in ("csv", "tsv"):
        sep = "," if kind == "csv" else "\t"
        header = sep.join(T.words(rng, 3))
        body, nums = _place(rng, [filler_line(rng, kind) for _ in range(n)], planted)
        return [header] + body, [k + 1 for k in nums]
    head = []
    if kind == "md":
        head = ["# " + T.cap(" ".join(T.words(rng, 2))), ""]
    if kind == "sh":
        head = ["#!/bin/sh"]
    if kind == "ini":
        head = ["[%s]" % T.word(rng)]
    body, nums = _place(rng, [filler_line(rng, kind) for _ in range(n)], planted)
    return head + body, [k + len(head) for k in nums]


def join(lines):
    return ("\n".join(lines) + "\n").encode("utf-8")


def make_file(rng, kind, planted=(), path=None, n=None):
    lines, nums = make_lines(rng, kind, list(planted), n)
    return {"path": path or default_path(rng, kind), "data": join(lines)}, nums


def clean_file(rng, kind=None):
    kind = kind or rng.choice(["py", "md", "yaml", "json", "txt"])
    f, _ = make_file(rng, kind)
    return f


def message(rng, planted=(), trailers=()):
    """A commit message: subject, blank line, body, and trailers last."""
    subject = T.cap(" ".join(T.words(rng, rng.randint(3, 5))))
    body = [T.sentence(rng) for _ in range(rng.randint(1, 3))]
    body, nums = _place(rng, body, list(planted))
    lines = [subject, ""] + body
    nums = [k + 2 for k in nums]
    tnums = []
    if trailers:
        lines.append("")
        for t in trailers:
            lines.append(t)
            tnums.append(len(lines))
    return "\n".join(lines) + "\n", nums, tnums


def tag_message(rng, planted=()):
    text, nums, _ = message(rng, planted)
    return text, nums


def tag_name(rng):
    return "rel-" + T.word(rng)


CLOSED = True
