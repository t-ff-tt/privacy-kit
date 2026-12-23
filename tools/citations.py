"""The check of citations, by the type of each one (AGENTS.md, 4.7; decision 31).

Reads a JSON list of citations, or an object whose "citations" is that list, and checks each:
- "repository": the excerpt, letter by letter, at the cited line of the cited file;
- "page": the excerpt in the body of the page downloaded now, within the time limit, from the cited http or https
  address: its <main> when it has one, else its <body>; never the head, a menu, a header, a
  footer, an aside, a script or a style, at any depth; whitespace squashed, as HTML renders it;
- "download": the cited http or https address downloaded now, within the same limits, and its sha256
  against the cited one; it fails as "not downloaded" (the network or the address) or as "another
  file downloaded", with the new sha256 (decision 38 and its note);
- "record": in a JSON list of records, the one record that the cited fields select, and its
  cited field with the cited value;
- "number": the cited tool of tools/, run again from the root, exits 0, and the cited pattern,
  with one group, matches its output once, with the cited value.
Every cited file resolves inside the repository, through any link. An empty list, a type it
does not know, a missing or empty field and a citation that finds nothing fail: nothing to
check is a failure. Prints one verdict per citation and the counts, never an excerpt nor a
value; exits 1 on any failure.
Usage: python tools/citations.py FILE [--root DIR]
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = {"repository": {"file": str, "line": int, "excerpt": str}, "page": {"url": str, "excerpt": str},
          "download": {"url": str, "sha256": str}, "record": {"file": str, "where": dict, "field": str, "value": object},
          "number": {"script": str, "pattern": str, "value": str}}
SKIP = {"head", "title", "nav", "header", "footer", "aside", "script", "style", "noscript", "template"}
MAX_BYTES, TIMEOUT = 10_000_000, 60
MISSING = object()


class Fail(Exception):
    """A citation that does not hold, with its reason."""


class Body(HTMLParser):
    """The text a reader sees as the page's body: inside <main> when there is one."""

    def __init__(self):
        super().__init__()
        self.skip, self.inside, self.seen, self.main, self.rest = 0, 0, False, [], []

    def handle_starttag(self, tag, attrs):
        self.skip += tag in SKIP
        self.inside += tag == "main"
        self.seen = self.seen or tag == "main"

    def handle_endtag(self, tag):
        self.skip -= tag in SKIP and self.skip > 0
        self.inside -= tag == "main" and self.inside > 0

    def handle_data(self, data):
        if not self.skip:
            (self.main if self.inside else self.rest).append(data)


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def inside(root, name, folder=""):
    """The cited file, resolved through any link, inside the repository or its folder."""
    path = (root / name).resolve()
    if not path.is_relative_to((root / folder).resolve()) or not path.is_file():
        raise Fail(f"not a file of {folder or 'the repository'}")
    return path


def repository(citation, root):
    lines = inside(root, citation["file"]).read_text(encoding="utf-8", errors="replace").split("\n")
    excerpt, span = citation["excerpt"], citation["excerpt"].count("\n")
    at = [number for number in range(1, len(lines) + 1) if excerpt in "\n".join(lines[number - 1:number + span])]
    if citation["line"] not in at:
        raise Fail(f"not at line {citation['line']}" + (f"; it is at line {at[0]}" if at else ""))


def fetch(url, what="the page", sink=None, headers=None, limit=None, cap=None):
    """An http or https address downloaded: its type, its charset, its sha256 and its bytes (none, with a sink),
    within one time limit for the whole download and one size limit. A page, a citation's download and
    the corpus's archives all come through here (decision 38)."""
    limit, cap = TIMEOUT if limit is None else limit, MAX_BYTES if cap is None else cap
    if not url.startswith(("http://", "https://")):
        raise Fail("only an http or https address")
    request = urllib.request.Request(url, headers={"User-Agent": "privacy-kit-citations", **(headers or {})})
    deadline, parts, size, digest, chunk = time.monotonic() + limit, [], 0, hashlib.sha256(), b"-"
    try:
        with urllib.request.urlopen(request, timeout=limit) as answer:
            kind, charset = answer.headers.get_content_type(), answer.headers.get_content_charset() or "utf-8"
            while chunk and size <= cap:  # one limit for the whole download, not for each wait
                if time.monotonic() > deadline:
                    raise Fail(f"{what} ran past its limit of {limit} s")
                chunk = answer.read1(65_536)
                size += len(chunk)
                digest.update(chunk)
                if sink is None:
                    parts.append(chunk)  # a list joined once: a growing bytes object is copied at each chunk
                else:
                    sink.write(chunk)
    except urllib.error.HTTPError as error:
        raise Fail(f"HTTP {error.code}") from None
    except (OSError, ValueError) as error:
        raise Fail(f"not downloaded: {type(error).__name__}") from None
    if size > cap:
        raise Fail(f"over {cap} bytes")
    return kind, charset, digest.hexdigest(), b"".join(parts)


def page(citation, root):
    kind, charset, _, raw = fetch(citation["url"])
    text = raw.decode(charset, errors="replace")
    if kind in ("text/html", "application/xhtml+xml"):
        body = Body()
        body.feed(text)
        body.close()
        text = " ".join(body.main if body.seen else body.rest)
    elif kind != "text/plain":
        raise Fail(f"a page of type {kind}, which this tool cannot read")
    if squash(citation["excerpt"]) not in squash(text):
        raise Fail("not in the page's body")


def download(citation, root):
    if not re.fullmatch(r"[0-9a-f]{64}", citation["sha256"]):
        raise Fail("the sha256 is not 64 hexadecimal digits in lowercase")
    try:
        digest = fetch(citation["url"], "the download")[2]
    except Fail as reason:
        raise Fail(f"not downloaded: {str(reason).removeprefix('not downloaded: ')}") from None
    if digest != citation["sha256"]:
        raise Fail(f"another file downloaded: its sha256 is {digest}")


def record(citation, root):
    try:
        records = json.loads(inside(root, citation["file"]).read_text(encoding="utf-8"))
    except ValueError:
        raise Fail("not JSON") from None
    if not isinstance(records, list):
        raise Fail("not a list of records")
    found = [one for one in records if isinstance(one, dict)
             and all(one.get(key, MISSING) == value for key, value in citation["where"].items())]
    if len(found) != 1:
        raise Fail(f"{len(found)} records match")
    if found[0].get(citation["field"], MISSING) != citation["value"]:
        raise Fail("the field has another value, or none")


def number(citation, root):
    script = inside(root, citation["script"], "tools")
    try:
        groups = re.compile(citation["pattern"], re.M).groups
    except re.error:
        groups = 0
    if groups != 1:
        raise Fail("the pattern needs one group")
    try:
        done = subprocess.run([sys.executable, str(script), *map(str, citation.get("args", []))], cwd=root,
                              capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        raise Fail(f"the tool ran past its limit of {TIMEOUT} s") from None
    if done.returncode:
        raise Fail(f"the tool exited {done.returncode}")
    found = re.findall(citation["pattern"], done.stdout, re.M)
    if len(found) != 1:
        raise Fail(f"the pattern matches {len(found)} times")
    if found[0] != citation["value"]:
        raise Fail(f"it gives {found[0]}")


CHECKS = {"repository": repository, "page": page, "download": download, "record": record, "number": number}


def verdict(citation, root):
    """"ok", or "FAIL (the reason)"."""
    try:
        kind = citation.get("type") if isinstance(citation, dict) else None
        if kind not in FIELDS:
            raise Fail(f"unknown type: {kind}")
        for name, sort in FIELDS[kind].items():
            value = citation.get(name, MISSING)
            if value is MISSING or not isinstance(value, sort) or value in ("", {}):
                raise Fail(f"missing or empty field: {name}")
        CHECKS[kind](citation, Path(root).resolve())
        return "ok"
    except Fail as reason:
        return f"FAIL ({reason})"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="citations")
    parser.add_argument("file", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    try:
        listed = json.loads(args.file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        listed = None
    if isinstance(listed, dict):
        listed = listed.get("citations")
    if not isinstance(listed, list) or not listed:
        print("no citation to check: an empty list is a failure")
        return 1
    lines, ok = [], 0
    for position, citation in enumerate(listed, 1):
        result = verdict(citation, args.root)
        ok += result == "ok"
        name, kind = (citation.get("id") or f"#{position}", citation.get("type")) if isinstance(citation, dict) else (f"#{position}", None)
        lines.append(f"{name} ({kind}): {result}")
    print("\n".join(lines + [f"citations: {len(listed)}; ok: {ok}; failed: {len(listed) - ok}"]))
    return 0 if ok == len(listed) else 1


if __name__ == "__main__":
    sys.exit(main())
