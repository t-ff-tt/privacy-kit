"""The check of citations (P1c; AGENTS.md, 4.7): each type on the four axes, and the empties.

Each case builds its repository in a temporary folder, with files beside it that hold the
same text and the same records, so that a citation read outside the repository would pass;
the pages are served from 127.0.0.1 by the standard library's server.
"""
import functools
import hashlib
import http.server
import json
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from tools import citations

ROOT = Path(__file__).resolve().parent.parent
LINES = "the first line\nthe second  line, with two spaces\nthe third line\nthe fourth line\n"
RECORDS = [{"id": "a", "kills": "x"}, {"id": "b", "kills": "y"}, {"id": "b", "kills": "z"}]
TOOLS = {"tools/count.py": 'print("cases: 185")\nprint("traps: 288")\n',
         "tools/fails.py": 'print("cases: 185")\nraise SystemExit(1)\n',
         "tools/slow.py": 'import time\ntime.sleep(3)\nprint("cases: 185")\n',
         "evaluation/count.py": 'print("cases: 185")\n'}
PAGES = {
    "page.html": "<html><head><title>a page</title></head><body><nav>the top menu</nav><main><nav>only the menu</nav>"
                 "<p>the body\n  <b>says this</b></p><footer>only the footer</footer></main>"
                 "<article>only beside main</article></body></html>",
    "bare.html": "<html><head><title>only the title</title></head><body><header>only the header</header>"
                 "<p>a body without main</p><nav><nav>inner</nav>only the outer menu</nav></body></html>",
    "notes.txt": "a plain text page",
    "doc.pdf": "%PDF-1.7 a pdf holding the excerpt",
    "big.txt": "x" * 2000,
}
NOT_IN_BODY = "FAIL (not in the page's body)"
PDF_SHA = hashlib.sha256(PAGES["doc.pdf"].encode()).hexdigest()
FORMAT = "FAIL (the sha256 is not 64 hexadecimal digits in lowercase)"
OUTSIDE = "FAIL (not a file of the repository)"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/slow":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "6")
        self.end_headers()
        try:
            for _ in range(6):  # a byte every 0.4 s: no single wait reaches the limit, the whole does
                self.wfile.write(b"x")
                self.wfile.flush()
                time.sleep(0.4)
        except OSError:
            pass


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    folder = tmp_path_factory.mktemp("site")
    for name, text in PAGES.items():
        (folder / name).write_text(text)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    for name, text in {"notes.md": LINES, "records.json": json.dumps(RECORDS), **TOOLS}.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    (tmp_path / "outside.md").write_text(LINES)
    (tmp_path / "outside.json").write_text(json.dumps(RECORDS))
    (root / "link.md").symlink_to(tmp_path / "outside.md")
    return root


def check(kind, root, **fields):
    return citations.verdict({"type": kind, **fields}, root)


@pytest.mark.parametrize("file, line, excerpt, expected", [
    pytest.param("notes.md", 3, "the third line", "ok", id="at-line"),
    pytest.param("notes.md", 2, "two spaces\nthe third", "ok", id="two-lines"),
    pytest.param("notes.md", 1, "the third line", "FAIL (not at line 1; it is at line 3)", id="elsewhere"),
    pytest.param("notes.md", 2, "the third line", "FAIL (not at line 2; it is at line 3)", id="next-line"),
    pytest.param("notes.md", 2, "the second line, with two spaces", "FAIL (not at line 2)", id="whitespace"),
    pytest.param("notes.md", 9, "the third line", "FAIL (not at line 9; it is at line 3)", id="past-the-end"),
    pytest.param("notes.md", 3, "", "FAIL (missing or empty field: excerpt)", id="empty-excerpt"),
    pytest.param("gone.md", 3, "the third line", OUTSIDE, id="missing-file"),
    pytest.param("../outside.md", 3, "the third line", OUTSIDE, id="outside"),
    pytest.param("link.md", 3, "the third line", OUTSIDE, id="link"),
])
def test_repository(repo, file, line, excerpt, expected):
    assert check("repository", repo, file=file, line=line, excerpt=excerpt) == expected


def test_repository_refuses_an_absolute_path(repo):
    assert check("repository", repo, file=str(repo.parent / "outside.md"), line=3, excerpt="the third line") == OUTSIDE


@pytest.mark.parametrize("name, excerpt, expected", [
    pytest.param("page.html", "the body says this", "ok", id="across-tags"),
    pytest.param("notes.txt", "a plain text page", "ok", id="plain-text"),
    pytest.param("bare.html", "a body without main", "ok", id="no-main"),
    pytest.param("bare.html", "only the title", NOT_IN_BODY, id="title"),
    pytest.param("page.html", "only the menu", NOT_IN_BODY, id="menu"),
    pytest.param("page.html", "only the footer", NOT_IN_BODY, id="footer"),
    pytest.param("page.html", "only beside main", NOT_IN_BODY, id="beside-main"),
    pytest.param("bare.html", "only the header", NOT_IN_BODY, id="header"),
    pytest.param("bare.html", "only the outer menu", NOT_IN_BODY, id="nested-menu"),
    pytest.param("doc.pdf", "a pdf holding the excerpt", "FAIL (a page of type application/pdf, which this tool cannot read)", id="pdf"),
    pytest.param("gone.html", "anything", "FAIL (HTTP 404)", id="missing"),
])
def test_page(site, name, excerpt, expected):
    assert check("page", ROOT, url=site + name, excerpt=excerpt) == expected


def test_page_refuses_other_schemes(tmp_path):
    (tmp_path / "local.txt").write_text("a plain text page")
    url = (tmp_path / "local.txt").as_uri()
    assert check("page", ROOT, url=url, excerpt="a plain text page") == "FAIL (only an http or https address)"


def test_page_past_its_time(site, monkeypatch):
    monkeypatch.setattr(citations, "TIMEOUT", 1)
    assert check("page", ROOT, url=site + "slow", excerpt="x") == "FAIL (the page ran past its limit of 1 s)"


def test_page_past_its_size(site, monkeypatch):
    monkeypatch.setattr(citations, "MAX_BYTES", 1000)
    assert check("page", ROOT, url=site + "big.txt", excerpt="x") == "FAIL (over 1000 bytes)"


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.mark.parametrize("name, sha256, expected", [
    pytest.param("doc.pdf", PDF_SHA, "ok", id="same"),
    pytest.param("doc.pdf", "0" * 64, f"FAIL (another file downloaded: its sha256 is {PDF_SHA})", id="other-file"),
    pytest.param("gone.pdf", PDF_SHA, "FAIL (not downloaded: HTTP 404)", id="missing"),
    pytest.param(None, PDF_SHA, "FAIL (not downloaded: URLError)", id="no-server"),
    pytest.param("doc.pdf", PDF_SHA.upper(), FORMAT, id="capitals"),
    pytest.param("doc.pdf", PDF_SHA[:63], FORMAT, id="short"),
    pytest.param("doc.pdf", "", "FAIL (missing or empty field: sha256)", id="empty"),
])
def test_download(site, name, sha256, expected):
    url = site + name if name else f"http://127.0.0.1:{free_port()}/doc.pdf"
    assert check("download", ROOT, url=url, sha256=sha256) == expected


def test_download_past_its_time(site, monkeypatch):
    monkeypatch.setattr(citations, "TIMEOUT", 1)
    expected = "FAIL (not downloaded: the download ran past its limit of 1 s)"
    assert check("download", ROOT, url=site + "slow", sha256="0" * 64) == expected


def test_download_past_its_size(site, monkeypatch):
    monkeypatch.setattr(citations, "MAX_BYTES", 1000)
    assert check("download", ROOT, url=site + "big.txt", sha256="0" * 64) == "FAIL (not downloaded: over 1000 bytes)"


def test_download_refuses_other_schemes(tmp_path):
    (tmp_path / "local.pdf").write_bytes(PAGES["doc.pdf"].encode())
    expected = "FAIL (not downloaded: only an http or https address)"
    assert check("download", ROOT, url=(tmp_path / "local.pdf").as_uri(), sha256=PDF_SHA) == expected


@pytest.mark.parametrize("file, where, field, value, expected", [
    pytest.param("records.json", {"id": "a"}, "kills", "x", "ok", id="match"),
    pytest.param("records.json", {"id": "a"}, "kills", "y", "FAIL (the field has another value, or none)", id="other-value"),
    pytest.param("records.json", {"id": "c"}, "kills", "x", "FAIL (0 records match)", id="no-record"),
    pytest.param("records.json", {"id": "b"}, "kills", "y", "FAIL (2 records match)", id="two-records"),
    pytest.param("records.json", {"id": "a"}, "case", "x", "FAIL (the field has another value, or none)", id="no-field"),
    pytest.param("records.json", {}, "kills", "x", "FAIL (missing or empty field: where)", id="empty-where"),
    pytest.param("../outside.json", {"id": "a"}, "kills", "x", OUTSIDE, id="outside"),
])
def test_record(repo, file, where, field, value, expected):
    assert check("record", repo, file=file, where=where, field=field, value=value) == expected



def test_record_without_its_value(repo):
    expected = "FAIL (missing or empty field: value)"
    assert check("record", repo, file="records.json", where={"id": "a"}, field="kills") == expected


@pytest.mark.parametrize("script, pattern, value, expected", [
    pytest.param("tools/count.py", r"cases: (\d+)", "185", "ok", id="match"),
    pytest.param("tools/count.py", r"cases: (\d+)", "186", "FAIL (it gives 185)", id="other-value"),
    pytest.param("tools/count.py", r"alarms: (\d+)", "185", "FAIL (the pattern matches 0 times)", id="no-match"),
    pytest.param("tools/count.py", r": (\d+)", "185", "FAIL (the pattern matches 2 times)", id="twice"),
    pytest.param("tools/count.py", r"185", "185", "FAIL (the pattern needs one group)", id="no-group"),
    pytest.param("tools/fails.py", r"cases: (\d+)", "185", "FAIL (the tool exited 1)", id="exit"),
    pytest.param("evaluation/count.py", r"cases: (\d+)", "185", "FAIL (not a file of tools)", id="outside-tools"),
])
def test_number(repo, script, pattern, value, expected):
    assert check("number", repo, script=script, pattern=pattern, value=value) == expected


def test_number_past_its_time(repo, monkeypatch):
    monkeypatch.setattr(citations, "TIMEOUT", 1)
    expected = "FAIL (the tool ran past its limit of 1 s)"
    assert check("number", repo, script="tools/slow.py", pattern=r"cases: (\d+)", value="185") == expected


def test_unknown_type():
    found = [citations.verdict(citation, ROOT) for citation in ({"type": "pdf", "url": "x"}, {"url": "x"})]
    assert found == ["FAIL (unknown type: pdf)", "FAIL (unknown type: None)"]


def command(folder, listed, root):
    (folder / "citations.json").write_text(listed if isinstance(listed, str) else json.dumps(listed))
    return subprocess.run([sys.executable, str(ROOT / "tools" / "citations.py"), str(folder / "citations.json"),
                           "--root", str(root)], capture_output=True, text=True)


@pytest.mark.parametrize("listed", [[], {"citations": []}, "not json"], ids=["list", "object", "not-json"])
def test_command_refuses_an_empty_list(tmp_path, listed):
    done = command(tmp_path, listed, tmp_path)
    assert (done.returncode, done.stdout) == (1, "no citation to check: an empty list is a failure\n")


def test_command_prints_verdicts_and_counts_never_an_excerpt(repo, tmp_path):
    listed = [{"id": "C-01", "type": "repository", "file": "notes.md", "line": 3, "excerpt": "the third line"},
              {"type": "repository", "file": "notes.md", "line": 1, "excerpt": "the third line"}]
    done = command(tmp_path, listed, repo)
    assert done.returncode == 1
    assert done.stdout.splitlines() == ["C-01 (repository): ok", "#2 (repository): FAIL (not at line 1; it is at line 3)",
                                        "citations: 2; ok: 1; failed: 1"]


def test_command_passes_when_every_citation_holds(repo, tmp_path):
    record = {"type": "record", "file": "records.json", "where": {"id": "a"}, "field": "kills", "value": "x"}
    done = command(tmp_path, {"citations": [record]}, repo)
    assert (done.returncode, done.stdout.splitlines()) == (0, ["#1 (record): ok", "citations: 1; ok: 1; failed: 0"])
