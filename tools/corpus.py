"""The public corpus (P1b; PLAN.md, 2.12; decisions 30 and 39): its choice, its download and its check.

choose: decision 30's points, read mechanically in P1b's expectation, judged on GitHub's API (with the
token of GITHUB_TOKEN when it is set, never printed nor written), in a record of the queries, their
time, the first 30 results and each verdict. download: each chosen repository's archive at its pinned
commit, through the check of citations' fetch, extracted into a folder of its own by tarfile's "data"
filter, with every link skipped and no execution bit kept, into the manifest. check: each repository's
content sha256, again. Only names, counts and sha256 are printed, never a path or a value of the
corpus, and nothing of it runs. Exits 1 on any failure.
Usage: python tools/corpus.py choose|download|check [--api URL] [--date DAY] [--record FILE] [--folder DIR] [--manifest FILE]
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import sys
import tarfile
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools import citations  # noqa: E402  the same download code as the check of citations (decision 38)

KINDS = {"agents": ("ai-agents", "llm-agent"), "api-or-sdk": ("rest-api", "api", "sdk"),
         "data": ("data-engineering", "etl", "analytics")}
DATA = {".csv", ".tsv", ".json", ".jsonl", ".parquet", ".xlsx", ".sql"}
WORDS = {"cpf", "cnpj", "phone", "phones", "phonenumbers", "faker"}
LICENSES = (("MIT", ("Permission is hereby granted, free of charge",)),
            ("BSD", ("Redistribution and use in source and binary forms",)), ("Apache-2.0", ("Apache License", "Version 2.0")))
LICENSE_FILE = re.compile(r"(licen[cs]e|copying)(\.(md|txt|rst))?", re.I)
FIRST, LOW, HIGH, LARGEST = 30, 3400, 6000, 0.47
THREE_BYTES = ARCHIVE_BYTES = UNPACKED_BYTES = 400_000_000
API_BYTES = 100_000_000  # a tree's listing runs to 100,000 entries, past a page's limit
ARCHIVE_TIME = 900


class Refused(Exception):
    """A failure the tool reports, and stops on."""


def get(api, path, query=""):
    credential = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {credential}"} if credential else {})}
    try:
        return json.loads(citations.fetch(f"{api}{path}{query}", "the API", headers=headers, cap=API_BYTES)[3])
    except citations.Fail as reason:
        raise Refused(f"the API refused: {reason}")


def judge(api, item, kind, since):
    """The first of decision 30's points that the candidate fails, or "passes" and what the record keeps."""
    topics, full = set(item.get("topics") or ()), item["full_name"]
    if topics & {topic for earlier in list(KINDS)[:list(KINDS).index(kind)] for topic in KINDS[earlier]}:
        return "point 1: of an earlier kind", None
    if item["stargazers_count"] < 1000:
        return "point 4: under 1000 stars", None
    if topics & {"dataset", "datasets"}:
        return "point 5: its topics say it is data", None
    words = re.split(r"[^a-z0-9]+", " ".join([item["name"], item.get("description") or "", *topics]).lower())
    if WORDS & set(words) or " public records " in f" {' '.join(words)} ":
        return "point 6: it is about personal documents", None
    head = get(api, f"/repos/{full}/commits/{item['default_branch']}")
    if head["commit"]["committer"]["date"][:10] < since:
        return f"point 4: no commit since {since}", None
    tree = get(api, f"/repos/{full}/git/trees/{head['sha']}", "?recursive=1")
    if tree.get("truncated"):
        return "point 7: its tree is truncated", None
    blobs = [entry for entry in tree["tree"] if entry["type"] == "blob" and entry["mode"] != "120000"]
    if not LOW <= len(blobs) <= HIGH:
        return f"point 7: {len(blobs)} files", None
    data = sum(Path(entry["path"]).suffix.lower() in DATA for entry in blobs)
    if data * 10 >= len(blobs):
        return "point 5: data files are 10% or more of its files", None
    if any(word in entry["path"].lower() for entry in tree["tree"] for word in ("cpf", "cnpj")):
        return "point 6: it is about personal documents", None
    languages = get(api, f"/repos/{full}/languages")
    if languages.get("Python", 0) * 2 <= sum(languages.values()):
        return "point 2: Python is not over half its bytes", None
    named = sorted(entry["path"] for entry in blobs if LICENSE_FILE.fullmatch(entry["path"]))
    text = base64.b64decode(get(api, f"/repos/{full}/git/blobs/" + next(
        entry["sha"] for entry in blobs if entry["path"] == named[0]))["content"]).decode("utf-8", "replace") if named else ""
    license = next((name for name, marks in LICENSES if all(mark in text for mark in marks)), None)
    if license is None:
        return "point 3: no MIT, BSD or Apache-2.0 license file", None
    return "passes", {"repository": full, "stars": item["stargazers_count"], "commit": head["sha"],
                      "committed": head["commit"]["committer"]["date"], "files": len(blobs), "data_files": data,
                      "unpacked_bytes": sum(entry["size"] for entry in blobs),
                      "python_share": round(languages["Python"] / sum(languages.values()), 3), "license": license,
                      "license_file": named[0]}


def choose(api, day, record):
    since, kept, lines, chosen = str(datetime.date.fromisoformat(day).replace(year=int(day[:4]) - 1)), [], [], []
    for kind, topics in KINDS.items():
        queries = [f"topic:{topic} language:Python stars:>=1000 pushed:>={since}" for topic in topics]
        searched, merged = time.strftime("%Y-%m-%d %H:%M:%S %z"), {}
        for query in queries:
            found = get(api, "/search/repositories", "?" + urllib.parse.urlencode(
                {"q": query, "sort": "stars", "order": "desc", "per_page": FIRST}))
            for item in found["items"]:
                merged.setdefault(item["full_name"], item)
        results = sorted(merged.values(), key=lambda item: (-item["stargazers_count"], item["full_name"]))[:FIRST]
        judged, pick = [], None
        for item in results:
            verdict, facts = judge(api, item, kind, since)
            judged.append({"repository": item["full_name"], "verdict": verdict})
            if facts:
                pick = {"kind": kind, **facts}
                break
        kept.append({"kind": kind, "topics": list(topics), "queries": queries, "searched_at": searched, "judged": judged,
                     "results": [{"repository": item["full_name"], "stars": item["stargazers_count"]} for item in results],
                     "chosen": pick})
        chosen.append(pick)
        lines.append(f"{kind}: {pick['repository']} at {pick['commit'][:12]}, {pick['files']} files, {pick['license']}" if pick
                     else f"{kind}: no repository passes in its first {FIRST}: back to the owner (decision 30)")
    code = 1
    if all(chosen):
        files, size = sum(pick["files"] for pick in chosen), sum(pick["unpacked_bytes"] for pick in chosen)
        largest = max(pick["files"] for pick in chosen) / files
        kept.append({"kind": "all three", "files": files, "largest_share": round(largest, 3), "unpacked_bytes": size})
        if files < 3 * LOW or largest > LARGEST:
            lines.append(f"all three: {files} files, the largest {largest:.0%}: back to the owner")
        elif size >= THREE_BYTES:
            lines.append(f"all three: over {THREE_BYTES} bytes unpacked: back to the owner")
        else:
            lines.append(f"all three: {files} files; the largest {largest:.0%}; {size} bytes unpacked")
            code = 0
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(kept, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(lines))
    return code


def by_the_reserve(folder):
    machine, folder = (Path.home() / ".local" / "share" / "privacy-kit").resolve(), folder.resolve()
    return folder.is_relative_to(machine) or machine.is_relative_to(folder)


def member_filter(counts):
    def keep(member, path):
        if member.islnk() or member.issym():
            counts["links"] += 1
            return None
        try:
            member = tarfile.data_filter(member, path)
        except tarfile.FilterError:
            counts["refused"] += 1
            return None
        return member.replace(mode=0o644, deep=False) if member.isfile() else member
    return keep


def content(folder):
    """The number of files under folder, and the sha256 of each one's path and sha256, in order."""
    found = sorted((path.relative_to(folder).as_posix(), path) for path in folder.rglob("*") if path.is_file() and not path.is_symlink())
    lines = [f"{name}\0{hashlib.sha256(path.read_bytes()).hexdigest()}" for name, path in found]
    return len(lines), hashlib.sha256("\n".join(lines).encode()).hexdigest()


def download(api, record, folder, manifest):
    if by_the_reserve(folder):
        raise Refused("the folder is by the blind reserve: refused")
    known = {entry["repository"]: entry for entry in (json.loads(manifest.read_text()) if manifest.exists() else [])}
    for pick in [entry["chosen"] for entry in json.loads(record.read_text()) if entry.get("chosen")]:
        full, commit = pick["repository"], pick["commit"]
        target, url = folder / full.replace("/", "__"), f"{api}/repos/{full}/tarball/{commit}"
        if target.exists():
            raise Refused(f"{full}: already in the folder")
        archive = folder / "archives" / f"{full.replace('/', '__')}-{commit}.tar.gz"
        archive.parent.mkdir(parents=True, exist_ok=True)
        try:
            with archive.open("wb") as sink:
                digest = citations.fetch(url, "the download", sink=sink, limit=ARCHIVE_TIME, cap=ARCHIVE_BYTES)[2]
        except citations.Fail as reason:
            archive.unlink()
            raise Refused(f"{full}: not downloaded: {str(reason).removeprefix('not downloaded: ')}")
        if full in known and known[full]["archive_sha256"] != digest:
            archive.unlink()
            raise Refused(f"{full}: another file downloaded: its sha256 is {digest}")
        counts = {"links": 0, "refused": 0}
        with tarfile.open(archive, "r:gz") as tar:
            if sum(member.size for member in tar.getmembers() if member.isfile()) > UNPACKED_BYTES:
                raise Refused(f"{full}: unpacks to over {UNPACKED_BYTES} bytes")
            tar.extractall(target, filter=member_filter(counts))
        files, inside = content(target)
        known[full] = {"kind": pick["kind"], "repository": full, "address": f"https://github.com/{full}", "commit": commit,
                       "license": pick["license"], "archive_url": url, "archive_sha256": digest,
                       "archive_bytes": archive.stat().st_size, "files": files, "links_skipped": counts["links"],
                       "members_refused": counts["refused"], "content_sha256": inside,
                       "downloaded_at": time.strftime("%Y-%m-%d %H:%M:%S %z")}
        manifest.write_text(json.dumps(list(known.values()), indent=1) + "\n")
        print(f"{full}: {files} files; links skipped: {counts['links']}; members refused: {counts['refused']}; "
              f"archive sha256 {digest}")
    return 0


def check(manifest, folder):
    entries = json.loads(manifest.read_text()) if manifest.exists() else []
    if not entries:
        raise Refused("no repository to check: an empty manifest is a failure")
    changed = [entry["repository"] for entry in entries
               if content(folder / entry["repository"].replace("/", "__"))[1] != entry["content_sha256"]]
    if changed:
        print("\n".join(f"{full}: changed" for full in changed))
        return 1
    print(f"corpus: {len(entries)} {'repository' if len(entries) == 1 else 'repositories'}; "
          f"{sum(entry['files'] for entry in entries)} files; all match")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="corpus")
    parser.add_argument("action", choices=("choose", "download", "check"))
    parser.add_argument("--api", default="https://api.github.com")
    parser.add_argument("--date", default=time.strftime("%Y-%m-%d"))
    parser.add_argument("--record", type=Path, default=ROOT / "docs" / "method" / "P1b" / "corpus-choice.json")
    parser.add_argument("--folder", type=Path)
    parser.add_argument("--manifest", type=Path, default=ROOT / "evaluation" / "corpus.json")
    args = parser.parse_args(argv)
    folder = args.folder or Path.home() / "portfolio-corpus" / "privacy-kit"
    try:
        if args.action == "choose":
            return choose(args.api, args.date, args.record)
        return download(args.api, args.record, folder, args.manifest) if args.action == "download" else check(args.manifest, folder)
    except Refused as reason:
        print(reason)
        return 1


if __name__ == "__main__":
    sys.exit(main())
