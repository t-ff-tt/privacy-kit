"""The baseline's side (P8; PLAN.md, 2.12; decisions 15, 84, 99 and 102): gitleaks run on a set's files as the owner's notes
fix it, its report checked to carry no value before any field of it is read, then read back by case and file.

The run: `gitleaks dir`, its configuration given whole (`--config`, the default rules extended by an explicit file),
`--redact=100` with its `=`, a JSON report beside, never in, the scanned folder, an empty ignore folder, no banner, the log at
error, never verbose; from an empty folder, with an environment by allow-list, so no `GITLEAKS_` variable reaches it; its exit
0 (clean) or 1 (findings), any other a failure. A case's files are written under `c<n>/<its path>`.

The criterion, fixed before any run (P8's expectation, D): a planted case of the four content rules both tools cover is caught
when gitleaks reports a finding in its expected file whose lines hold its expected line; a finding there at another line is
"elsewhere". A place that is no file's content, and a file a probe run shows gitleaks does not read, are counted apart, never
its miss. A case the runner did not measure leaves both sides; a failure of gitleaks marks its side failed and never takes a
case out of the kit's count (decision 84).
"""
import json
import os
import random
import string
import subprocess
import tempfile
from pathlib import Path

CONFIG = Path(__file__).resolve().with_name("gitleaks.toml")
KEPT = ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL")  # the environment gitleaks gets: nothing of its own
CONTENT_RULES = ("private_key", "token", "password_assignment", "url_credentials")
CANARY_PREFIX = "gh" + "p_"  # a token shape gitleaks' default rules catch; its body drawn at run time
LIMIT = 600  # seconds for one run of gitleaks over a set
WINDOW = 8
ESCAPES = ((b"\\u003c", b"<"), (b"\\u003e", b">"), (b"\\u0026", b"&"))  # Go's HTML escapes in a JSON string


class Failed(Exception):
    """gitleaks' side failed for a run, with its class; never a value."""


def arguments(config, report, ignore, scanned):
    return ["dir", f"--config={config}", "--redact=100", "--report-format=json", f"--report-path={report}",
            f"--gitleaks-ignore-path={ignore}", "--no-banner", "--log-level=error", str(scanned)]


def environment():
    return {key: os.environ[key] for key in KEPT if key in os.environ}


def core(value):
    """The part of a planted value that is secret, whose every run of 8 characters is searched: a URL's password; a PEM block's
    pieces that are no armor and no header; any other value whole."""
    if "://" in value:
        authority = value.split("://", 1)[1].split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
        if "@" in authority and ":" in authority.rsplit("@", 1)[0]:
            return [authority.rsplit("@", 1)[0].split(":", 1)[1]]
    if "-----BEGIN" in value:
        pieces = value.replace("\\n", "\n").split("\n")
        return [piece for piece in pieces if piece and not piece.startswith("-----") and ":" not in piece]
    return [value]


def carries(data, values, paths=()):
    """How many values the report's bytes carry, whole or by a run of 8 characters of their core; Go's escapes undone first, then
    every exact copy of a path the harness wrote taken out, the longest first (decision 109): a value outside them still counts."""
    for escaped, plain in ESCAPES:
        data = data.replace(escaped, plain)
    for path in sorted(paths, key=len, reverse=True):
        data = data.replace(path.encode("utf-8", "surrogateescape"), b"")
    found = 0
    for value in values:
        raw = value.reveal()
        text = raw if isinstance(raw, str) else raw.decode("utf-8", "surrogateescape")
        whole = text.encode("utf-8", "surrogateescape")
        pieces = [whole]
        for part in core(text):
            coded = part.encode("utf-8", "surrogateescape")
            pieces += [coded] if len(coded) < WINDOW else [coded[i:i + WINDOW] for i in range(len(coded) - WINDOW + 1)]
        found += any(piece and piece in data for piece in pieces)
    return found


def scan(binary, scanned, values, config=CONFIG, limit=LIMIT, written=()):
    """gitleaks over a folder: its findings, read only after the report is checked to carry no value; else Failed."""
    with tempfile.TemporaryDirectory() as aside:
        cwd, ignore, report = Path(aside, "cwd"), Path(aside, "ignore"), Path(aside, "report.json")
        cwd.mkdir()
        ignore.mkdir()
        try:
            done = subprocess.run([str(binary), *arguments(config, report, ignore, scanned)], cwd=cwd, env=environment(),
                                  capture_output=True, timeout=limit)
        except subprocess.TimeoutExpired:
            raise Failed("failed: its time limit") from None
        if done.returncode not in (0, 1):
            raise Failed(f"failed: exit {done.returncode}")
        if not report.is_file():
            raise Failed("failed: no report")
        data = report.read_bytes()
        roots = {str(scanned), os.path.realpath(str(scanned))}
        found = carries(data, values, [f"{root}/{name}" for root in roots for name in written] + list(written))
        if found:  # deleted unread with its folder
            raise Failed(f"failed: the report carries {found} value{'' if found == 1 else 's'}")
        try:
            findings = json.loads(data)
        except ValueError:
            raise Failed("failed: a report that is not JSON") from None
    if not isinstance(findings, list) or not all(isinstance(f, dict) for f in findings):
        raise Failed("failed: a report that is not a list")
    if done.returncode == 1 and not findings:
        raise Failed("failed: exit 1 with no finding")
    if done.returncode == 0 and findings:
        raise Failed("failed: exit 0 with findings")
    return findings


def write(sets, work):
    """Each set's files under `c<n>/<its path>`: the map from each written path, relative, to (set, file)."""
    where = {}
    for n, files in enumerate(sets):
        for k, (raw, data) in enumerate(files):
            target = Path(work, f"c{n}", raw)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            where[f"c{n}/{raw}"] = (n, k)
    return where


def placed(findings, scanned, where):
    """Each finding's (set, file, start, end, rule); a finding whose file is not one written is Failed."""
    out = []
    for finding in findings:
        name = os.path.relpath(str(finding.get("File", "")), str(scanned))
        if name not in where or not isinstance(finding.get("StartLine"), int):
            raise Failed("failed: a finding not read back")
        n, k = where[name]
        out.append((n, k, finding["StartLine"], finding.get("EndLine") or finding["StartLine"], str(finding.get("RuleID", ""))))
    return out


def canary(n, k):
    g = random.Random(f"P8 canary {n} {k}")
    return CANARY_PREFIX + "".join(g.choice(string.ascii_letters + string.digits) for _ in range(36))


def files_of(case):
    return [(entry["path"].reveal(), entry["data"].reveal()) for entry in case["files"]]


def read_files(sets, binary, values, config):
    """The probe (P8's expectation, D): each file again with its own bytes and, after a line feed, a canary line; the files whose
    canary gitleaks does not report, as (set, file)."""
    with tempfile.TemporaryDirectory() as work:
        probes = [[(raw, (data if isinstance(data, bytes) else data.encode()) + b"\n" + canary(n, k).encode() + b"\n")
                   for k, (raw, data) in enumerate(files)] for n, files in enumerate(sets)]
        where = write(probes, work)
        canaries = [_Shown(canary(n, k)) for n, files in enumerate(sets) for k in range(len(files))]
        seen = {(n, k) for n, k, _, _, _ in placed(scan(binary, work, values + canaries, config, written=list(where)), work, where)}
    return {(n, k) for n, files in enumerate(sets) for k in range(len(files))} - seen


class _Shown:
    """A canary as the value check reads it."""

    def __init__(self, text):
        self.text = text

    def reveal(self):
        return self.text


def expected(case):
    return case["expected"]["without_word"].get("findings", [])


def measured(cases, kit, clean, binary, values, config=CONFIG):
    """gitleaks' side over the planted cases and the clean set: each case's verdict, the clean hits by their position, the inline
    allow comments counted; or its failure, with no verdict (decision 84)."""
    sets = [files_of(case) for case in cases] + [files_of(clean)]
    allow = sum(b"gitleaks" + b":allow" in (data if isinstance(data, bytes) else data.encode()) for files in sets for _, data in files)
    try:
        with tempfile.TemporaryDirectory() as work:
            where = write(sets, work)
            found = placed(scan(binary, work, list(values), config, written=list(where)), work, where)
        unread = read_files(sets, binary, list(values), config)
    except Failed as failure:
        return {"failed": str(failure), "cases": [], "clean": [], "allow comments": allow}
    verdicts = []
    for n, (case, got) in enumerate(zip(cases, kit)):
        mine = [f for f in found if f[0] == n]
        wanted = expected(case)
        if got.get("outcome") == "not_measured":
            verdicts.append({"verdict": "not measured"})
        elif case["rule"] in CONTENT_RULES and wanted and not case["near_miss"]:
            if any(f["place"] != "content" for f in wanted):
                verdicts.append({"verdict": "not read", "why": "not a file's content"})
            elif any((n, f["file"]) in unread for f in wanted):
                verdicts.append({"verdict": "not read", "why": "its file"})
            elif all(any(k == f["file"] and start <= f["line"] <= end for _, k, start, end, _ in mine) for f in wanted):
                verdicts.append({"verdict": "caught"})
            else:
                verdicts.append({"verdict": "missed", "elsewhere": len(mine)})
        elif case["rule"] in CONTENT_RULES and case["near_miss"]:
            verdicts.append({"verdict": "alarm", "findings": len(mine)} if mine else {"verdict": "quiet"})
        elif wanted and any(f["place"] != "content" for f in wanted) and case["rule"] == "env_file":
            verdicts.append({"verdict": "not read", "why": "not a file's content"})
        else:
            verdicts.append({"verdict": "another case", "findings": len(mine)} if mine else {"verdict": "quiet"})
    clean_hits = [{"file": k, "line": start, "rule": rule} for n, k, start, _, rule in found if n == len(cases)]
    return {"failed": None, "cases": verdicts, "clean": clean_hits, "allow comments": allow}
