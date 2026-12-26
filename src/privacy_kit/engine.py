"""The engine (PLAN.md, 2.3; decisions 8 and 43): every search ends.

Every search, of a path and of a content, runs in one child process, which lasts the whole run
and serves every file. When a search passes its time limit, the parent kills that child and the
file goes to review, which blocks; the next search starts another child. The child is a fresh
Python, started by spawn, so that no thread or lock of the parent's goes with it, as a fork's
would; it receives the detectors by pickle, so each is a module-level function or an instance of
a module-level class. Each detector gets the text, its place ("path" or "content") and the file's path, so
that a rule can tell a name from a content, and a configuration file from code (P4).

A value right after a written escape, a break as JSON and a log write it or a link's `%20`, has the escape's last letter glued to it, which
no rule's edge lets by. So the lines that hold one are read a second time, each escape in blanks, and the two readings are joined (decisions
167 and 168). No rule knows of it; the limit is a whole text's, both readings and their joining in it.
"""
import bisect
import multiprocessing
import os
import re
import signal
import sys
from typing import Any

from privacy_kit.findings import Hit

TIMEOUT = 2.0  # seconds per search: an estimate, measured by tools/timing.py
SIZE_LIMIT = 1 << 20  # a file over 1 MiB goes to review, unread
SIZE_CEILING = 16 << 20  # whatever is measured, 16 MiB or more goes to review (the owner, at R's pre-flight)
if not SIZE_LIMIT < SIZE_CEILING:
    raise ImportError("the size limit must stay below 16 MiB (PLAN.md, 2.3)")
BINARY_WINDOW = 8000  # a NUL in the first 8000 bytes is binary, Git's own rule
START_LIMIT = 10.0  # seconds for a child to start, apart from any search's time
PDF = re.compile(rb"(?:\xef\xbb\xbf)?\s*%PDF-")  # at a file's start, whatever its name
EXT = r"(?:ext-[0-9]-\w[^ \n]* sha256:[0-9a-f]{64}(?:\r?\n)+)*"  # an extension's line; Git LFS's own reader takes it before any of the three, and blank lines too
POINTER = re.compile(EXT + r"version (?:https://(?:git-lfs|hawser)\.github\.com/spec/v1|http://git-media\.io/v/2)(?:\r?\n)+"  # its three addresses
                     + EXT + r"oid sha256:[0-9a-f]{64}(?:\r?\n)+" + EXT + r"size [+-]?[0-9]+", re.A)
POINTER_LIMIT = 1024  # bytes: a pointer has fewer, by its specification (git-lfs, docs/spec.md)
ESCAPE = r"[^\n]*?(?:\\[fnrtuvx]|%[0-9A-Fa-f])[^\n]*"  # a line that holds one
LINES = re.compile(rf"(?m)^{ESCAPE}(?:\n{ESCAPE})*")
FOLDER = "".join(rf"(?<![\\/](?i:users)\\{{{bars}}}.)" for bars in (1, 2))  # after \Users\, the letter is a folder's first one
BREAKS = tuple((re.compile(rf"\\{{{bars}}}[fnrtv]" + FOLDER), " " * (bars + 1)) for bars in (2, 1))
LINK, MARK = re.compile(r"%(?:[0-2][0-9A-Fa-f]|[37][B-Fb-f]|5[B-Eb-e]|3[Aa]|[46]0)"), "\x01"  # what writes no letter nor _; and what stands in its place, since a link goes on past it
NEXT = r"(?:%[89ABab][0-9A-Fa-f])"  # the bytes that go on a link's character
OTHERS = re.compile(rf"\\x[0-9A-Fa-f]{{2}}|\\u[0-9A-Fa-f]{{4}}|%[Ff][0-7]{NEXT}{{3}}|%[Ee][0-9A-Fa-f]{NEXT}{{2}}|%[C-Dc-d][0-9A-Fa-f]{NEXT}|%[89A-Fa-f][0-9A-Fa-f]")


def blanked(m):
    """An escape in as many blanks as its characters; or itself, when it writes a letter or a digit, since the word goes on in it."""
    from urllib.parse import unquote  # here, since its import is felt at each start and few texts ask for it
    said = m.group()
    written = unquote(said) if said[0] == "%" else chr(int(said[2:], 16))
    return said if re.search(r"\w", written) else (MARK if said[0] == "%" else " ") * len(said)


def second_reading(text):
    """The lines of a text that hold an escape, after its first line, which may be a CSV's header, each escape in blanks; and where each run of lines
    starts there and in the text. None, when no line does."""
    runs = [(m.start(), m.group()) for m in LINES.finditer(text)] if "\\" in text or "%" in text else []
    if not runs:
        return None
    if runs[0][0]:
        runs.insert(0, (0, text[:text.index("\n")]))
    part, starts = "\n".join(run for _, run in runs), [0]
    for _, run in runs[:-1]:
        starts.append(starts[-1] + len(run) + 1)
    for pattern, blanks in (*BREAKS, (LINK, MARK * 3)):
        part = pattern.sub(blanks, part)
    return OTHERS.sub(blanked, part), starts, [start for start, _ in runs]


def joined(text, first, second):
    """The two readings' hits: every one of the first, with its excerpt, over which an exception is taken; and, of the second, what overlaps none of its
    type there. One map a type, however many the hits."""
    maps: dict[str, bytearray] = {}
    for hit in first:
        if hit.type not in maps:
            maps[hit.type] = bytearray(len(text))
        maps[hit.type][hit.start:hit.end] = b"\1" * (hit.end - hit.start)
    return first + [hit for hit in second if hit.type not in maps or 1 not in maps[hit.type][hit.start:hit.end]]


def read_again(detectors, text, place, path, first):
    """The first reading's hits, and those that every detector finds in the second alone, when the text holds an escape."""
    again = second_reading(text)
    if again is None:
        return first
    part, starts, places = again
    second = []
    for hit in [hit for detect in detectors for hit in detect(part, place, path)]:
        run = bisect.bisect_right(starts, hit.start) - 1
        second.append(Hit(hit.start + places[run] - starts[run], hit.end + places[run] - starts[run], hit.type))
    return joined(text, first, second)


def serve(conn, detectors):
    """The child's loop: each text received, with its place and its file's path, its hits sent back; None, after a detector raised.
    Nothing the child writes reaches the kit's output, which never shows a value (decision 9): its
    standard output and error go to the null device, a traceback of its end included."""
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.dup2(null, 2)
    sys.stdout = sys.stderr = open(os.devnull, "w")
    conn.send("ready")
    while True:
        text, place, path = conn.recv()
        try:
            hits = [hit for detect in detectors for hit in detect(text, place, path)]
            hits = read_again(detectors, text, place, path, hits)
        except Exception:
            hits = None  # no message: it might hold the text
        conn.send(hits)


def decode(data):
    """A file's text, or None when it is binary: a NUL in its first 8000 bytes; or, when it is not
    valid UTF-8, a NUL anywhere, so a UTF-16 file never reaches Latin-1, which gives every other
    byte a character (decision 43)."""
    if b"\0" in data[:BINARY_WINDOW]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None if b"\0" in data else data.decode("latin-1")


def unread(data, text):
    """Why a file that has a text was not read whole by its search, or None: a PDF, whose own text may be compressed inside it; or a Git LFS
    pointer, the whole file, which stands for one that is elsewhere (decision 170). A message is never asked."""
    if PDF.match(data):
        return "pdf"
    return "pointer" if len(data) < POINTER_LIMIT and POINTER.fullmatch(text.strip()) else None


class Engine:
    """The child and its time limit: `search` gives (the hits, None) or (None, "time" or "failed")."""

    def __init__(self, detectors):
        self.detectors, self.children = detectors, 0
        self.child: Any = None  # the process and the pipe's end that reaches it: both there, or neither
        self.conn: Any = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.stop()

    def start(self):
        context = multiprocessing.get_context("spawn")
        self.conn, other = context.Pipe()
        held = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT})  # the child keeps this mask: a Ctrl-C is the parent's alone, which ends it
        try:
            self.child = context.Process(target=serve, args=(other, self.detectors), daemon=True)
            self.child.start()
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, held)
        other.close()
        self.children += 1
        try:  # the child's start is not counted in a search's time
            return self.conn.poll(START_LIMIT) and self.conn.recv() == "ready"
        except (EOFError, OSError):
            return False

    def stop(self):
        if self.child is not None:
            self.child.kill()
            self.child.join()
            self.conn.close()
            self.child = None

    def search(self, text, place="content", path=""):
        if self.child is None and not self.start():
            self.stop()
            return None, "failed"
        try:
            self.conn.send((text, place, path))
            if not self.conn.poll(TIMEOUT):
                self.stop()
                return None, "time"
            hits = self.conn.recv()
        except (EOFError, OSError):  # the child died
            hits = None
        if hits is None:
            self.stop()
            return None, "failed"
        return hits, None
