"""The public corpus (P1b; decisions 30 and 39): the choice by its points, the safe download and the check.

GitHub's API is a fake served from 127.0.0.1, with the trees and the archives built by each test; the
home folder is a temporary one, so that the machine folder the tool keeps away from is the test's.
"""
import base64
import hashlib
import http.server
import io
import json
import re
import tarfile
import threading
import urllib.parse

import pytest

from tools import corpus

MIT = "Permission is hereby granted, free of charge, to any person obtaining a copy"
GPL = "GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007"
DAY = "2026-11-23"


class Fake(http.server.BaseHTTPRequestHandler):
    repos, seen, status = {}, [], None

    def log_message(self, *args):
        pass

    def reply(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        Fake.seen.append(self.headers.get("Authorization"))
        if Fake.status:
            return self.reply(Fake.status, {"message": "refused"})
        url = urllib.parse.urlsplit(self.path)
        parts, query = url.path.strip("/").split("/"), urllib.parse.parse_qs(url.query)
        if parts[:2] == ["search", "repositories"]:
            topic = re.search(r"topic:(\S+)", query["q"][0]).group(1)
            found = sorted((r["item"] for r in Fake.repos.values() if topic in r["item"]["topics"]),
                           key=lambda item: -item["stargazers_count"])
            return self.reply(200, {"items": found[:int(query["per_page"][0])]})
        repo, rest = Fake.repos["/".join(parts[1:3])], parts[3:]
        if rest[0] == "tarball":
            return self.reply(200, repo["archive"], "application/x-gzip")
        answers = {"commits": lambda: {"sha": repo["sha"], "commit": {"committer": {"date": repo["date"]}}},
                   "trees": lambda: {"tree": repo["tree"], "truncated": repo["truncated"]},
                   "languages": lambda: repo["languages"],
                   "blobs": lambda: {"content": base64.b64encode(repo["blobs"][rest[-1]]).decode(), "encoding": "base64"}}
        self.reply(200, answers[rest[1] if rest[0] == "git" else rest[0]]())


@pytest.fixture(scope="module")
def server():
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


@pytest.fixture
def api(server, tmp_path, monkeypatch):
    Fake.repos, Fake.seen, Fake.status = {}, [], None
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    return server


def add(name, stars=5000, topics=("ai-agents",), files=4000, data=0, paths=(), links=0, size=100,
        date="2026-10-01T00:00:00Z", python=90, license=MIT, description="a library", truncated=False, archive=b""):
    """A repository of the fake; `files` counts its blobs that are not links, the license file included."""
    blob = lambda path, sha, mode="100644": {"path": path, "type": "blob", "mode": mode, "size": size, "sha": sha}
    tree = [blob(path, f"p{n}") for n, path in enumerate(paths)] + [blob(f"data/d{n}.csv", f"d{n}") for n in range(data)]
    blobs = {}
    if license is not None:
        tree.append(blob("LICENSE", "license"))
        blobs["license"] = license.encode()
    tree += [blob(f"src/m{n}.py", f"m{n}") for n in range(files - len(tree))]
    tree += [blob(f"links/l{n}", f"l{n}", "120000") for n in range(links)] + [{"path": "src", "type": "tree", "mode": "040000"}]
    item = {"full_name": f"owner/{name}", "name": name, "description": description, "topics": list(topics),
            "stargazers_count": stars, "default_branch": "main"}
    Fake.repos[item["full_name"]] = {"item": item, "sha": f"{name}-sha", "date": date, "tree": tree, "truncated": truncated,
                                     "languages": {"Python": python, "Shell": 100 - python}, "blobs": blobs, "archive": archive}


def choose(api, tmp_path, capsys):
    record = tmp_path / "choice.json"
    code = corpus.main(["choose", "--api", api, "--date", DAY, "--record", str(record)])
    return code, capsys.readouterr().out, json.loads(record.read_text()) if record.exists() else None


def verdicts(record, kind="agents"):
    return [(one["repository"], one["verdict"]) for one in next(entry for entry in record if entry["kind"] == kind)["judged"]]


def test_choose_takes_the_first_that_passes_by_stars(api, tmp_path, capsys):
    add("zeta", stars=9000, files=7000)
    add("beta", stars=5000)
    add("alpha", stars=4000)
    assert verdicts(choose(api, tmp_path, capsys)[2]) == [("owner/zeta", "point 7: 7000 files"), ("owner/beta", "passes")]


def test_choose_merges_the_topics_of_a_kind(api, tmp_path, capsys):
    add("first", stars=3000, topics=("ai-agents",))
    add("second", stars=6000, topics=("llm-agent",))
    assert verdicts(choose(api, tmp_path, capsys)[2]) == [("owner/second", "passes")]


PERSONAL = "point 6: it is about personal documents"


@pytest.mark.parametrize("kind, fields, verdict", [
    pytest.param("data", {"topics": ("etl", "sdk")}, "point 1: of an earlier kind", id="point-1-earlier-kind"),
    pytest.param("agents", {"python": 50}, "point 2: Python is not over half its bytes", id="point-2-half"),
    pytest.param("agents", {"license": GPL}, "point 3: no MIT, BSD or Apache-2.0 license file", id="point-3-other-license"),
    pytest.param("agents", {"license": None}, "point 3: no MIT, BSD or Apache-2.0 license file", id="point-3-no-file"),
    pytest.param("agents", {"stars": 999}, "point 4: under 1000 stars", id="point-4-stars"),
    pytest.param("agents", {"date": "2025-11-22T23:59:59Z"}, "point 4: no commit since 2025-11-23", id="point-4-old"),
    pytest.param("agents", {"topics": ("ai-agents", "dataset")}, "point 5: its topics say it is data", id="point-5-topic"),
    pytest.param("agents", {"data": 400}, "point 5: data files are 10% or more of its files", id="point-5-tenth"),
    pytest.param("agents", {"description": "Validates a CPF, fast"}, PERSONAL, id="point-6-word"),
    pytest.param("agents", {"paths": ("utils/cnpj_tools.py",)}, PERSONAL, id="point-6-path"),
    pytest.param("agents", {"files": 3399}, "point 7: 3399 files", id="point-7-small"),
    pytest.param("agents", {"files": 6001}, "point 7: 6001 files", id="point-7-big"),
    pytest.param("agents", {"truncated": True}, "point 7: its tree is truncated", id="point-7-truncated"),
])
def test_choose_judges_each_point(api, tmp_path, capsys, kind, fields, verdict):
    add("one", **{"topics": {"agents": ("ai-agents",), "data": ("etl",)}[kind], **fields})
    assert verdicts(choose(api, tmp_path, capsys)[2], kind)[0] == ("owner/one", verdict)


@pytest.mark.parametrize("files", [3400, 6000])
def test_choose_size_edges(api, tmp_path, capsys, files):
    add("one", files=files)
    assert verdicts(choose(api, tmp_path, capsys)[2]) == [("owner/one", "passes")]


def test_choose_reads_a_tree_past_a_page_size(api, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(corpus.citations, "MAX_BYTES", 1000)
    add("one")
    assert choose(api, tmp_path, capsys)[1].splitlines()[0] == "agents: owner/one at one-sha, 4000 files, MIT"


def test_choose_counts_no_link_as_a_file(api, tmp_path, capsys):
    add("one", files=3399, links=1)
    assert verdicts(choose(api, tmp_path, capsys)[2]) == [("owner/one", "point 7: 3399 files")]


def test_choose_stops_at_thirty(api, tmp_path, capsys):
    for n in range(31):
        add(f"r{n:02d}", stars=10_000 - n, topics=("ai-agents",) if n % 2 else ("llm-agent",), files=4000 if n == 30 else 100)
    code, out, record = choose(api, tmp_path, capsys)
    assert (code, len(record[0]["results"]), record[0]["chosen"]) == (1, 30, None)
    assert "agents: no repository passes in its first 30: back to the owner (decision 30)\n" in out


def test_choose_never_writes_the_token(api, tmp_path, capsys, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "token-marker-4821")
    add("one")
    _, out, record = choose(api, tmp_path, capsys)
    assert "Bearer token-marker-4821" in Fake.seen
    assert "token-marker-4821" not in out + json.dumps(record)


def three_kinds(size=100):
    add("agent", topics=("ai-agents",), size=size)
    add("service", stars=4000, topics=("rest-api",), files=3500, size=size)
    add("pipeline", stars=3000, topics=("etl",), files=5000, size=size)


def test_choose_record(api, tmp_path, capsys):
    three_kinds()
    code, out, record = choose(api, tmp_path, capsys)
    assert code == 0
    assert record[0]["chosen"] == {"kind": "agents", "repository": "owner/agent", "stars": 5000, "commit": "agent-sha",
                                   "committed": "2026-10-01T00:00:00Z", "files": 4000, "data_files": 0, "unpacked_bytes": 400000,
                                   "python_share": 0.9, "license": "MIT", "license_file": "LICENSE"}
    assert (record[0]["topics"], record[0]["queries"]) == (["ai-agents", "llm-agent"], [
        "topic:ai-agents language:Python stars:>=1000 pushed:>=2025-11-23", "topic:llm-agent language:Python stars:>=1000 pushed:>=2025-11-23"])
    assert (record[0]["results"], re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d [+-]\d{4}", record[0]["searched_at"]) is not None) == (
        [{"repository": "owner/agent", "stars": 5000}], True)
    assert [entry["chosen"]["repository"] for entry in record[:3]] == ["owner/agent", "owner/service", "owner/pipeline"]
    assert record[3] == {"kind": "all three", "files": 12500, "largest_share": 0.4, "unpacked_bytes": 1250000}
    assert out.splitlines() == ["agents: owner/agent at agent-sha, 4000 files, MIT", "api-or-sdk: owner/service at service-sha, 3500 files, MIT",
                                "data: owner/pipeline at pipeline-sha, 5000 files, MIT",
                                "all three: 12500 files; the largest 40%; 1250000 bytes unpacked"]


def test_choose_three_over_400_mb(api, tmp_path, capsys):
    three_kinds(size=40_000)
    code, out, _ = choose(api, tmp_path, capsys)
    assert (code, out.splitlines()[-1]) == (1, "all three: over 400000000 bytes unpacked: back to the owner")


def test_choose_fails_on_an_api_error(api, tmp_path, capsys):
    Fake.status = 403
    assert choose(api, tmp_path, capsys) == (1, "the API refused: HTTP 403\n", None)


def member(name, data=b"one\n", kind=tarfile.REGTYPE, link="", mode=0o644):
    info = tarfile.TarInfo(name)
    info.type, info.linkname, info.mode = kind, link, mode
    info.size = len(data) if kind == tarfile.REGTYPE else 0
    return info, io.BytesIO(data) if kind == tarfile.REGTYPE else None


def archive(*members):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for info, data in members:
            tar.addfile(info, data)
    return buffer.getvalue()


THREE = {"r-sha/a.txt": b"one\n", "r-sha/c.txt": b"three\n", "r-sha/sub/b.txt": b"two\n"}


def three():
    return archive(*(member(name, data) for name, data in THREE.items()))


def download(api, tmp_path, capsys, data, folder=None):
    add("r", archive=data)
    pick = {"kind": "agents", "repository": "owner/r", "commit": "r-sha", "license": "MIT"}
    (tmp_path / "choice.json").write_text(json.dumps([{"kind": "agents", "chosen": pick}]))
    folder = folder or tmp_path / "corpus"
    code = corpus.main(["download", "--api", api, "--record", str(tmp_path / "choice.json"), "--folder", str(folder),
                        "--manifest", str(tmp_path / "corpus.json")])
    return code, capsys.readouterr().out, folder / "owner__r"


def test_download_extracts_and_writes_the_manifest(api, tmp_path, capsys):
    data = three()
    code, out, target = download(api, tmp_path, capsys, data)
    lines = [f"{name}\0{hashlib.sha256(body).hexdigest()}" for name, body in sorted(THREE.items())]
    entry = json.loads((tmp_path / "corpus.json").read_text())[0]
    assert code == 0
    assert {name: (target / name).read_bytes() for name in THREE} == THREE
    assert (entry["archive_sha256"], entry["content_sha256"], entry["files"]) == (
        hashlib.sha256(data).hexdigest(), hashlib.sha256("\n".join(lines).encode()).hexdigest(), 3)
    assert [entry[key] for key in ("kind", "repository", "commit", "license", "links_skipped", "members_refused")] == [
        "agents", "owner/r", "r-sha", "MIT", 0, 0]
    assert out == f"owner/r: 3 files; links skipped: 0; members refused: 0; archive sha256 {hashlib.sha256(data).hexdigest()}\n"


@pytest.mark.parametrize("name, links, refused", [("up", 0, 1), ("absolute", 0, 0), ("link-out", 1, 0), ("link-in", 1, 0),
                                                   ("hardlink", 1, 0), ("device", 0, 1)])
def test_download_refuses_unsafe_members(api, tmp_path, capsys, name, links, refused):
    outside = tmp_path / "escape.txt"
    bad = {"up": lambda: member("../../escape.txt"), "absolute": lambda: member(str(outside)),
           "link-out": lambda: member("r-sha/out", kind=tarfile.SYMTYPE, link=str(tmp_path)),
           "link-in": lambda: member("r-sha/in", kind=tarfile.SYMTYPE, link="a.txt"),
           "hardlink": lambda: member("r-sha/hard", kind=tarfile.LNKTYPE, link="r-sha/a.txt"),
           "device": lambda: member("r-sha/dev", kind=tarfile.CHRTYPE)}[name]()
    code, out, target = download(api, tmp_path, capsys, archive(member("r-sha/a.txt"), bad))
    found = [path for path in target.rglob("*") if path.is_symlink()]
    assert (code, outside.exists(), found, (target / "r-sha/a.txt").read_bytes()) == (0, False, [], b"one\n")
    assert f"links skipped: {links}; members refused: {refused};" in out


def test_download_extracts_no_executable(api, tmp_path, capsys):
    code, _, target = download(api, tmp_path, capsys, archive(member("r-sha/run.sh", b"#!/bin/sh\n", mode=0o755)))
    assert (code, (target / "r-sha/run.sh").stat().st_mode & 0o111) == (0, 0)


def test_download_refuses_another_archive(api, tmp_path, capsys):
    (tmp_path / "corpus.json").write_text(json.dumps([{"repository": "owner/r", "archive_sha256": "0" * 64}]))
    data = three()
    code, out, target = download(api, tmp_path, capsys, data)
    expected = f"owner/r: another file downloaded: its sha256 is {hashlib.sha256(data).hexdigest()}\n"
    assert (code, out, target.exists()) == (1, expected, False)


def test_download_past_its_size(api, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(corpus, "ARCHIVE_BYTES", 100)
    code, out, target = download(api, tmp_path, capsys, three())
    assert (code, out, target.exists()) == (1, "owner/r: not downloaded: over 100 bytes\n", False)


def test_download_unpacks_under_its_cap(api, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(corpus, "UNPACKED_BYTES", 5)
    code, out, target = download(api, tmp_path, capsys, three())
    assert (code, out, target.exists()) == (1, "owner/r: unpacks to over 5 bytes\n", False)


@pytest.mark.parametrize("where", ["inside", "above"])
def test_download_refuses_a_folder_by_the_reserve(api, tmp_path, capsys, where):
    home = tmp_path / "home"
    folder = home / ".local" / "share" / "privacy-kit" / "corpus" if where == "inside" else home
    code, out, _ = download(api, tmp_path, capsys, three(), folder)
    assert (code, out) == (1, "the folder is by the blind reserve: refused\n")


def test_download_refuses_a_repository_already_there(api, tmp_path, capsys):
    (tmp_path / "corpus" / "owner__r").mkdir(parents=True)
    code, out, _ = download(api, tmp_path, capsys, three())
    assert (code, out) == (1, "owner/r: already in the folder\n")


def check(tmp_path, capsys):
    code = corpus.main(["check", "--manifest", str(tmp_path / "corpus.json"), "--folder", str(tmp_path / "corpus")])
    return code, capsys.readouterr().out


def test_check_matches(api, tmp_path, capsys):
    download(api, tmp_path, capsys, three())
    assert check(tmp_path, capsys) == (0, "corpus: 1 repository; 3 files; all match\n")


def test_check_finds_a_change(api, tmp_path, capsys):
    _, _, target = download(api, tmp_path, capsys, three())
    (target / "r-sha" / "a.txt").write_bytes(b"onE\n")
    assert check(tmp_path, capsys) == (1, "owner/r: changed\n")


def test_check_refuses_an_empty_manifest(tmp_path, capsys):
    (tmp_path / "corpus.json").write_text("[]")
    assert check(tmp_path, capsys) == (1, "no repository to check: an empty manifest is a failure\n")


# the measure (the expectation of P5; decision 56), on a stand-in corpus that each case writes

def stand_in(tmp_path, files):
    """A corpus of one repository: its files (name, bytes) under the archive's top folder, and its manifest."""
    folder = tmp_path / "corpus"
    target = folder / "owner__r"
    for name, data in files:
        path = target / "r-sha" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    count, inside = corpus.content(target)
    manifest = tmp_path / "corpus.json"
    manifest.write_text(json.dumps([{"repository": "owner/r", "files": count, "content_sha256": inside}]))
    return folder, manifest


def measured(tmp_path, capsys, files):
    folder, manifest = stand_in(tmp_path, files)
    code = corpus.main(["measure", "--folder", str(folder), "--manifest", str(manifest)])
    return code, capsys.readouterr().out.splitlines()


def filler(count, start=0):
    return [(f"src/f{n:05d}.py", f"line {n} of the file\n".encode()) for n in range(start, start + count)]


def bare(seed, word=""):
    from test_personal import eleven, rng
    return f"the one {word}{eleven(rng(seed), True, False)} here\n".encode()


def line_of(out, start):
    found = [line for line in out if line.startswith(start)]
    return found[0] if len(found) == 1 else found


def test_one_per_thousand_stays_without_the_word(tmp_path, capsys):  # CM1
    code, out = measured(tmp_path, capsys, filler(999) + [("src/a.py", bare("CM1"))])
    assert (code, line_of(out, "alarms: "), out[-1]) == (0, "alarms: 1 file of 1000 read, 1.000 per 1,000; findings: 1",
                                                         "the branch: without the word")


def test_past_one_per_thousand_takes_the_word(tmp_path, capsys):  # CM2
    code, out = measured(tmp_path, capsys, filler(998) + [("src/a.py", bare("CM2a")), ("src/b.py", bare("CM2b"))])
    assert (code, line_of(out, "alarms: "), out[-1]) == (0, "alarms: 2 files of 1000 read, 2.000 per 1,000; findings: 2",
                                                         "the branch: with the word")


def test_review_is_out_of_the_base(tmp_path, capsys):  # CM3
    binary = [(f"bin/b{n:05d}.bin", b"\0" + bytes([n % 256])) for n in range(1000)]
    code, out = measured(tmp_path, capsys, filler(998) + binary + [("src/a.py", bare("CM3a")), ("src/b.py", bare("CM3b"))])
    assert (code, line_of(out, "measure: "), line_of(out, "alarms: "), out[-1]) == (
        0, "measure: files read: 1000; in review: 1000 (over 1 MiB 0, binary 1000, unreadable 0, by its search 0)",
        "alarms: 2 files of 1000 read, 2.000 per 1,000; findings: 2", "the branch: with the word")


def test_a_file_is_one_alarm(tmp_path, capsys):  # CM4
    many = b"".join(bare(f"CM4{n}") for n in range(5))
    code, out = measured(tmp_path, capsys, filler(999) + [("src/a.py", many)])
    assert (code, line_of(out, "alarms: "), out[-1]) == (0, "alarms: 1 file of 1000 read, 1.000 per 1,000; findings: 5",
                                                         "the branch: without the word")


def test_fifty_five_glued_stop(tmp_path, capsys):  # CM5
    from test_personal import mobile, rng
    glued = [(f"src/g{n}.py", f"call 55{''.join(mobile(rng(f'CM5{n}')))} now\n".encode()) for n in range(2)]
    code, out = measured(tmp_path, capsys, filler(998) + glued)
    assert (code, line_of(out, "alarms: "), line_of(out, "the forms with 55 glued: ")) == (
        1, "alarms: 0 files of 1000 read, 0.000 per 1,000; findings: 0",
        "the forms with 55 glued: 2 files, 2.000 per 1,000 files read: stop, the owner's question (decision 56)")


def test_the_measure_prints_no_value_nor_path(tmp_path, capsys):  # CM6
    files = filler(997) + [("src/a.py", bare("CM6a")), (f"d/{bare('CM6b').decode().split()[2]}.txt", b"x\n"),
                           ("src/c.py", b"to joao.silva" + b"@" + b"empresa.com.br\n")]
    code, out = measured(tmp_path, capsys, files)
    values = [bare("CM6a").decode().split()[2], bare("CM6b").decode().split()[2], "joao.silva", "empresa.com.br"]
    names = [name for name, _ in files]
    assert (code, [value for value in values if value in "\n".join(out)], [name for name in names if name in "\n".join(out)]) == (0, [], [])


def test_a_changed_corpus_is_refused(tmp_path, capsys):  # CM7
    folder, manifest = stand_in(tmp_path, filler(10))
    (folder / "owner__r" / "r-sha" / "src" / "f00000.py").write_bytes(b"changed\n")
    code = corpus.main(["measure", "--folder", str(folder), "--manifest", str(manifest)])
    assert (code, capsys.readouterr().out) == (1, "owner/r: changed\n")


def test_a_bare_value_in_a_path_alarms(tmp_path, capsys):  # CM8
    names = [(f"d/{bare(f'CM8{n}').decode().split()[2]}.txt", b"x\n") for n in range(2)]
    code, out = measured(tmp_path, capsys, filler(998) + names)
    assert (code, line_of(out, "alarms: "), out[-1]) == (0, "alarms: 2 files of 1000 read, 2.000 per 1,000; findings: 2",
                                                         "the branch: with the word")


def test_the_word_branch_beside(tmp_path, capsys):  # CM9
    code, out = measured(tmp_path, capsys, filler(998) + [("src/a.py", bare("CM9a", "cpf ")), ("src/b.py", bare("CM9b"))])
    assert (code, line_of(out, "the branch with the word would give: "), line_of(out, "cpf, bare: "),
            line_of(out, "cpf, formatted: ")) == (0, "the branch with the word would give: 1 file", "cpf, bare: 2 files, 2 findings",
                                                   "cpf, formatted: 0 files, 0 findings")



def test_one_glued_per_thousand_does_not_stop(tmp_path, capsys):  # CM10, the owner's: the stop's edge, exactly 1 per 1,000
    from test_personal import mobile, rng
    code, out = measured(tmp_path, capsys, filler(999) + [("src/g.py", f"call 55{''.join(mobile(rng('CM10')))} now\n".encode())])
    assert (code, line_of(out, "the forms with 55 glued: ")) == (0, "the forms with 55 glued: 1 file, 1.000 per 1,000 files read")


def secrets_baseline(tmp_path, capsys):
    from test_personal import rng, word
    literal = "".join(word(rng("SB"), 6) for _ in range(2))
    files = filler(8) + [("deploy/app.yaml", ("pass" + "word: " + '"' + literal + '"' + "\n").encode()), ("config/.env", b"NAME=one\n")]
    folder, manifest = stand_in(tmp_path, files)
    code = corpus.main(["secrets", "--folder", str(folder), "--manifest", str(manifest)])
    return code, capsys.readouterr().out.splitlines(), [literal] + [name for name, _ in files]


def test_the_secrets_baseline(tmp_path, capsys):  # SB1, the expectation of P5, its note of 16:18: counts, no branch, no verdict
    code, out, _ = secrets_baseline(tmp_path, capsys)
    by = lambda rest: f"; files by class: tests 0, docs and examples 0, the rest {rest}"  # P8 (decision 100, (3))
    assert (code, out[1:]) == (0, ["secrets: files read: 10; in review: 0 (over 1 MiB 0, binary 0, unreadable 0, by its search 0)",
                                   "private_key: 0 files, 0 findings" + by(0), "token: 0 files, 0 findings" + by(0),
                                   "password_assignment: 1 file, 1 finding" + by(1), "url_credentials: 0 files, 0 findings" + by(0),
                                   "env_file: 1 file, 1 finding" + by(1)])


def test_the_secrets_baseline_prints_no_value_nor_path(tmp_path, capsys):  # SB2
    code, out, planted = secrets_baseline(tmp_path, capsys)
    assert (code, [item for item in planted if item in "\n".join(out)]) == (0, [])


def test_the_measure_refuses_a_folder_by_the_reserve(tmp_path, capsys, monkeypatch):  # CM11: decision 39, by a home of the test's
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    folder = tmp_path / "home" / ".local" / "share" / "privacy-kit" / "corpus"
    folder.mkdir(parents=True)
    code = corpus.main(["measure", "--folder", str(folder), "--manifest", str(tmp_path / "corpus.json")])
    assert (code, capsys.readouterr().out) == (1, "the folder is by the blind reserve: refused\n")
