"""The shapes of case shared by the rule modules: a value in a file's
content, in a file path, in the commit message or in a tag's message."""

from . import case as C
from . import files as F
from . import text as T


def _expect(typ, place, path, line, block, word_result=None):
    if block:
        o = C.block([C.finding(typ, place, path, line)])
    else:
        o = C.passes()
    if word_result is None:
        return C.both(o)
    w = C.block([C.finding(word_result, place, path, line)]) if word_result else C.passes()
    return C.branches(o, w)


def content(kind, value_fn, typ, block=True, near=False, key=None, word_result=None):
    """The value on one line of a file of the given kind."""
    def make(rng):
        value = value_fn(rng)
        line = F.embed(rng, kind, value, key)
        f, nums = F.make_file(rng, kind, [line])
        exp = _expect(typ, "content", f["path"], nums[0], block, word_result)
        return C.new([f], exp, near_miss=near)
    return make


def content_line(kind, line_fn, typ, block=True, near=False, word_result=None, path_fn=None):
    """A whole line written by the rule, in a file of the given kind."""
    def make(rng):
        line = line_fn(rng)
        path = path_fn(rng) if path_fn else None
        f, nums = F.make_file(rng, kind, [line], path=path)
        exp = _expect(typ, "content", f["path"], nums[0], block, word_result)
        return C.new([f], exp, near_miss=near)
    return make


def in_path(value_fn, typ, block=True, near=False):
    def make(rng):
        value = value_fn(rng)
        path = "%s/%s/%s.md" % (T.word(rng), value, T.word(rng))
        f, _ = F.make_file(rng, "md", path=path)
        exp = _expect(typ, "path", path, None, block)
        return C.new([f], exp, near_miss=near)
    return make


def in_message(value_fn, typ, block=True, near=False):
    def make(rng):
        value = value_fn(rng)
        line = "%s %s %s" % (T.cap(T.word(rng)), T.word(rng), value)
        msg, nums, _ = F.message(rng, [line])
        f = F.clean_file(rng)
        exp = _expect(typ, "message", None, nums[0], block)
        return C.new([f], exp, near_miss=near, message=msg)
    return make


def in_tag(value_fn, typ, block=True, near=False):
    def make(rng):
        value = value_fn(rng)
        who = T.identity(rng)
        line = "%s %s %s" % (T.cap(T.word(rng)), T.word(rng), value)
        tm, nums = F.tag_message(rng, [line])
        tag = {"name": F.tag_name(rng), "tagger": who, "message": tm}
        files = [F.clean_file(rng), C.identities_file([who])]
        exp = _expect(typ, "tag_message", None, nums[0], block)
        return C.new(files, exp, near_miss=near, author=who, committer=who, tag=tag)
    return make


CLOSED = True
