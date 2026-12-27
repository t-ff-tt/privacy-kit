"""The public corpus (P1b; PLAN.md, 2.12; decisions 30 and 39): its choice, its download and its check.

choose: decision 30's points, read mechanically in P1b's expectation, judged on GitHub's API (with the
token of GITHUB_TOKEN when it is set, never printed nor written), in a record of the queries, their
time, the first 30 results and each verdict. download: each chosen repository's archive at its pinned
commit, through the check of citations' fetch, extracted into a folder of its own by tarfile's "data"
filter, with every link skipped and no execution bit kept, into the manifest. check: each repository's
content sha256, again. measure (P5; decision 56): after the check, each file searched, path and content, by the kit's
personal rules in the engine, in each branch of the context word, its alarms counted per 1,000 files read, which picks the
branch. Only names, counts and sha256 are printed, never a path or a value of the corpus, and nothing of it runs. Exits 1
on any failure, and when the forms with 55 glued alone pass 1 per 1,000 files read (the owner's question). secrets: the
secrets' rules on the corpus, each type's files and findings, a baseline with no limit and no verdict. versions (P14; decision
172): in one run, every rule of this kit and of another, whose `src/` --before gives, each in a process of its own, over each
file; what `measure` and `secrets` say of this kit, in their words, and beside it, for each type, the other's files and how many
files gain an alarm or lose one; and, of the files that gain an e-mail, in how many its at sign is written with an escape, so
that its limit can be judged with no hit opened (decision 191). In the three, what is in clear in a PDF or in a Git LFS pointer is searched too, and its alarms
counted, each file in review by its own cause (decision 170).
Usage: python tools/corpus.py choose|download|check|measure|secrets|versions [--before SRC] [--api URL] [--date DAY] [--record FILE] [--folder DIR] [--manifest FILE]
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import time
import urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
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
        raise Refused(f"the API refused: {reason}") from None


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
            raise Refused(f"{full}: not downloaded: {str(reason).removeprefix('not downloaded: ')}") from None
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


BARE = ("cpf", "phone", "cnpj_numeric", "cnpj_alphanumeric")  # the types a bare form's hits take
KINDS_SHOWN = [f"{kind}, {form}" for kind in BARE for form in ("formatted", "bare")] + ["email", "home_path"]


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


ESCAPES = ("%40", "\\u0040", "&#64;")  # an e-mail's at sign as a link, JSON and HTML write it, which v1.1 reads (decision 166)


def form(hit, text):
    """A hit's form, from its span, never printed: bare (its digits or characters alone), glued (55 and a phone's 10 or
    11 digits), escaped (an e-mail whose at sign is one of ESCAPES) or formatted."""
    span = text[hit.start:hit.end]
    if hit.type == "email" and any(sign in span for sign in ESCAPES):
        return "escaped"
    if hit.type not in BARE or not span.isalnum():
        return "formatted"
    return "glued" if hit.type == "phone" and len(span) in (12, 13) else "bare"


def paths_of(manifest, folder):
    """Each file of the manifest's repositories, sorted: its path from the repository's root (the archive's top folder dropped), and its place."""
    for entry in json.loads(manifest.read_text()):
        target = folder / entry["repository"].replace("/", "__")
        for path in sorted(item for item in target.rglob("*") if item.is_file() and not item.is_symlink()):
            yield path.relative_to(target).as_posix().split("/", 1)[-1], path


def files_of(manifest, folder):
    """Each file of the manifest's repositories, sorted: its path from the repository's root (the archive's top folder
    dropped), its text, or None when it has none, and the reason it goes to review, by the engine's own rules: a PDF and a
    pointer have both, since the kit searches what is in clear in them (decision 170)."""
    from privacy_kit import engine
    SIZE_LIMIT, decode, unread = engine.SIZE_LIMIT, engine.decode, getattr(engine, "unread", lambda data, text: None)  # v1.0.0 has no such cause
    for name, path in paths_of(manifest, folder):
        if path.stat().st_size > SIZE_LIMIT:
            yield name, None, "size"
            continue
        try:
            data = path.read_bytes()
        except OSError:
            yield name, None, "unreadable"
            continue
        text = decode(data)
        yield name, text, "binary" if text is None else unread(data, text)


def searched(engine, name, text):
    """A file's hits, path and content, as (place, line, type, form), or None when a search passed its limit or failed."""
    from privacy_kit.findings import Lines
    found = []
    for place, item in (("path", name), ("content", text)):
        hits, failed = engine.search(item, place, name)
        if failed:
            return None
        lines = Lines(item)  # the one place that finds a line (P5's reviewer, R-01)
        found += [(place, lines.number(hit.start), hit.type, form(hit, item)) for hit in hits]
    return found


def unread(seen):
    """Why a file searched in both branches goes to review, or None: only its search in the branch the kit ships failing; a
    failure in the word's branch alone keeps it read, its alarm counted (P5's reviewer, R-08; P8)."""
    return "search" if seen.get("without") is None else None


TEST_FOLDERS = {"test", "tests", "testing", "__tests__", "spec", "specs"}
DOC_FOLDERS = {"doc", "docs", "documentation", "example", "examples", "sample", "samples", "demo", "demos"}
TEST_FILE = re.compile(r"test_.*|.*_tests?\..*|conftest\.py|.*\.(?:test|spec)\..*")
CLASSES = ("tests", "docs and examples", "the rest")


def path_class(name):
    """A corpus file's class of path, fixed before P8's run (decision 100, (3)): tests, then docs and examples, then the rest,
    by the path's folders and its file's name, the case ignored."""
    *folders, file = name.lower().split("/")
    if TEST_FOLDERS & set(folders) or TEST_FILE.fullmatch(file):
        return "tests"
    if DOC_FOLDERS & set(folders) or file.endswith((".md", ".rst", ".ipynb")):
        return "docs and examples"
    return "the rest"


def review_line(label, read, review):
    clear = "".join(f", {what} {review[why]}" for why, what in (("pdf", "a PDF"), ("pointer", "a Git LFS pointer")) if review[why])  # each searched in what is in clear
    return (f"{label}: files read: {read}; in review: {sum(review.values())} (over 1 MiB {review['size']}, binary {review['binary']}, "
            f"unreadable {review['unreadable']}, by its search {review['search']}{clear})")


def checked(manifest, folder):
    if by_the_reserve(folder):
        raise Refused("the folder is by the blind reserve: refused")
    return check(manifest, folder) == 0


def measure(manifest, folder):
    """The corpus measure of decision 56: an alarm is a file read with a bare finding, in its path or its content."""
    from privacy_kit import personal
    from privacy_kit.engine import Engine
    if not checked(manifest, folder):
        return 1
    read, review, files, findings = 0, Counter(), Counter(), Counter()
    with Engine(list(personal.rules(False))) as without, Engine(list(personal.rules(True))) as with_word:
        for name, text, why in files_of(manifest, folder):
            seen = {} if text is None else {"without": searched(without, name, text), "with": searched(with_word, name, text)}
            why = why or unread(seen)
            review.update([why] if why else [])
            read += not why
            if seen.get("without") is None:
                continue
            for key, kept in (("alarm", [h for h in seen["without"] if h[3] == "bare"]),
                              ("word", [h for h in seen["with"] or [] if h[3] == "bare"]),
                              ("glued", [h for h in seen["without"] if h[3] == "glued"]),
                              *((shown, [h for h in seen["without"] if f"{h[2]}, {h[3]}" == shown or h[2] == shown])
                                for shown in KINDS_SHOWN)):
                files[key] += bool(kept)
                findings[key] += len({(place, line) for place, line, _, _ in kept})
    if not read:
        raise Refused("no file read: the measure has no base")
    rate = lambda key: f"{files[key] * 1000 / read:.3f} per 1,000"
    stop = files["glued"] * 1000 > read
    print("\n".join([
        review_line("measure", read, review),
        f"alarms: {plural(files['alarm'], 'file')} of {read} read, {rate('alarm')}; findings: {findings['alarm']}",
        f"the branch with the word would give: {plural(files['word'], 'file')}",
        f"the forms with 55 glued: {plural(files['glued'], 'file')}, {rate('glued')} files read"
        + (": stop, the owner's question (decision 56)" if stop else ""),
        *[f"{shown}: {plural(files[shown], 'file')}, {plural(findings[shown], 'finding')}" for shown in KINDS_SHOWN],
        f"the branch: {'with' if files['alarm'] * 1000 > read else 'without'} the word"]))
    return 1 if stop else 0


def secrets(manifest, folder):
    """The secrets' rules on the corpus, as a baseline: each type's files and findings, with no limit and no verdict
    (the expectation of P5, its note of 16:18: the measure had run, so no limit is decided from a number seen)."""
    from privacy_kit import rules
    from privacy_kit.engine import Engine
    if not checked(manifest, folder):
        return 1
    read, review, files, findings, by_class = 0, Counter(), Counter(), Counter(), Counter()
    with Engine(list(rules.SECRETS)) as engine:
        for name, text, why in files_of(manifest, folder):
            found = None if text is None else searched(engine, name, text)
            why = why or ("search" if found is None else None)
            review.update([why] if why else [])
            read += not why
            if found is None:
                continue
            for rule in rules.SECRETS:
                kept = {(place, line) for place, line, kind, _ in found if kind == rule.type}
                files[rule.type] += bool(kept)
                findings[rule.type] += len(kept)
                by_class[rule.type, path_class(name)] += bool(kept)
    print("\n".join([review_line("secrets", read, review)]
                    + [f"{rule.type}: {plural(files[rule.type], 'file')}, {plural(findings[rule.type], 'finding')}; files by class: "
                       + ", ".join(f"{c} {by_class[rule.type, c]}" for c in CLASSES) for rule in rules.SECRETS]))
    return 0


CHILD = ("import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); from tools import corpus; sys.path.insert(0, sys.argv[2]); "
         "sys.exit(corpus.answers(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])))")


def answers(src, manifest, folder):
    """What the kit of this `src/` says of each file, one line of JSON a file, for the parent alone: why it goes to review, or null; and each finding's place, line,
    type and form, or null where no search ended. Never a value nor a path."""
    import privacy_kit
    from privacy_kit import personal, rules
    from privacy_kit.engine import Engine
    if Path(privacy_kit.__file__).resolve().parent.parent != src.resolve():
        return 3
    with Engine([*rules.SECRETS, *personal.rules(False)]) as engine:
        for name, text, why in files_of(manifest, folder):
            found = None if text is None else searched(engine, name, text)
            print(json.dumps([why or ("search" if found is None else None), found]))
    return 0


def versions(manifest, folder, before):
    """Both kits over each file, in one run (decision 172): this kit's counts, in the words of `measure` and of `secrets`; and beside each type the other's files, how many
    files gain an alarm that the other did not give at that line, by class of path, and how many lose one."""
    if not checked(manifest, folder):
        return 1
    names = [name for name, _ in paths_of(manifest, folder)]
    children = [subprocess.Popen([sys.executable, "-B", "-c", CHILD, str(ROOT), str(src), str(manifest), str(folder)], stdout=subprocess.PIPE, text=True) for src in (ROOT / "src", before)]
    now, other = ([json.loads(line) for line in child.communicate()[0].splitlines()] for child in children)
    if not len(names) == len(now) == len(other) > 0:
        raise Refused("a version did not answer for every file")
    from privacy_kit import personal, rules
    reviews = [Counter(why for why, _ in side if why) for side in (now, other)]
    read = [len(names) - sum(review.values()) for review in reviews]
    kept = lambda found, kind: {(place, line) for place, line, one, form in found or [] if kind in (one, f"{one}, {form}")}
    counted = lambda side, kind: (sum(bool(kept(found, kind)) for _, found in side), sum(len(kept(found, kind)) for _, found in side))
    lines = [review_line("secrets", read[0], reviews[0]), review_line("the other kit", read[1], reviews[1])]
    bare = [{(place, line) for place, line, _, form in found or [] if form == "bare"} for _, found in now]
    lines.append(f"alarms: {plural(sum(map(bool, bare)), 'file')} of {read[0]} read, {sum(map(bool, bare)) * 1000 / read[0]:.3f} per 1,000; findings: {sum(map(len, bare))}")
    lines += [f"{shown}: {plural(counted(now, shown)[0], 'file')}, {plural(counted(now, shown)[1], 'finding')}" for shown in KINDS_SHOWN]
    secret, types = [rule.type for rule in rules.SECRETS], [rule.type for rule in (*rules.SECRETS, *personal.rules(False))]
    for kind in secret:
        by = Counter(path_class(name) for name, (_, found) in zip(names, now) if kept(found, kind))
        lines.append(f"{kind}: {plural(counted(now, kind)[0], 'file')}, {plural(counted(now, kind)[1], 'finding')}; files by class: " + ", ".join(f"{c} {by[c]}" for c in CLASSES))
    for kind in sorted({"cpf", "phone", *types} - {"bare_11_digits"}):  # that rule's hits are a CPF's and a phone's
        gain = Counter(path_class(name) for name, (_, one), (_, two) in zip(names, now, other) if kept(one, kind) - kept(two, kind))
        lost = sum(bool(kept(two, kind) - kept(one, kind)) for (_, one), (_, two) in zip(now, other))
        lines.append(f"against the other kit, {kind}: {plural(counted(now, kind)[0], 'file')}, there {counted(other, kind)[0]}; with an alarm more {sum(gain.values())} ("
                     + ", ".join(f"{c} {gain[c]}" for c in CLASSES) + f"), with one less {lost}")
    new = [(gained, gained & kept(one, "email, escaped")) for (_, one), (_, two) in zip(now, other) if (gained := kept(one, "email") - kept(two, "email"))]
    lines.append(f"of the {len(new)} with an e-mail more, its at sign written with an escape ({', '.join(ESCAPES)}): in each new one {sum(all_ == some for all_, some in new)}, in some of them {sum(bool(some) and all_ != some for all_, some in new)}, in none {sum(not some for _, some in new)}")
    print("\n".join(lines))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="corpus")
    parser.add_argument("action", choices=("choose", "download", "check", "measure", "secrets", "versions"))
    parser.add_argument("--before", type=Path, help="with versions, the `src/` of the kit to set beside this one")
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
        if args.action == "versions":
            if args.before is None:
                raise Refused("versions asks for --before, another kit's src/")
            return versions(args.manifest, folder, args.before)
        if args.action in ("measure", "secrets"):
            return (measure if args.action == "measure" else secrets)(args.manifest, folder)
        return download(args.api, args.record, folder, args.manifest) if args.action == "download" else check(args.manifest, folder)
    except Refused as reason:
        print(reason)
        return 1


if __name__ == "__main__":
    if sys.argv[1:2] in (["measure"], ["secrets"], ["versions"]):
        import measured  # beside this script
        print(measured.line(ROOT), flush=True)  # the kit that the measures are of, first (P11's expectation, E)
        for folder in sys.argv[sys.argv.index("--before") + 1:][:1] if "--before" in sys.argv else []:
            print(str(measured.line(Path(folder).parent)).replace("the kit:", "the other kit:"), flush=True)  # and the one beside it
    sys.exit(main())
