"""The engine (PLAN.md, 2.3; decisions 8 and 43): every search ends.

Every search, of a path and of a content, runs in one child process, which lasts the whole run
and serves every file. When a search passes its time limit, the parent kills that child and the
file goes to review, which blocks; the next search starts another child. The child is a fresh
Python, started by spawn, so that no thread or lock of the parent's goes with it, as a fork's
would; it receives the detectors by pickle, so each is a module-level function or an instance of
a module-level class. Each detector gets the text, its place ("path" or "content") and the file's path, so
that a rule can tell a name from a content, and a configuration file from code (P4).
"""
import multiprocessing
import os
import sys
from typing import Any

TIMEOUT = 2.0  # seconds per search: an estimate, measured by tools/timing.py
SIZE_LIMIT = 1 << 20  # a file over 1 MiB goes to review, unread
SIZE_CEILING = 16 << 20  # whatever is measured, 16 MiB or more goes to review (the owner, at R's pre-flight)
if not SIZE_LIMIT < SIZE_CEILING:
    raise ImportError("the size limit must stay below 16 MiB (PLAN.md, 2.3)")
BINARY_WINDOW = 8000  # a NUL in the first 8000 bytes is binary, Git's own rule
START_LIMIT = 10.0  # seconds for a child to start, apart from any search's time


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
        self.child = context.Process(target=serve, args=(other, self.detectors), daemon=True)
        self.child.start()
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
