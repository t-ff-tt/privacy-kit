"""The baseline's side (P8; PLAN.md, 2.12; decisions 15, 84, 99 and 102): gitleaks run on a set's files as the owner's notes
fix it, its report checked to carry no value before any field of it is read, then read back by case and file.

The run: `gitleaks dir`, its configuration given whole (`--config`, the default rules extended by an explicit file),
`--redact=100` with its `=`, a JSON report beside, never in, the scanned folder, an empty ignore folder, no banner, the log at
error, never verbose, an exit for findings that nothing else has; from an empty folder, with an environment by allow-list, so no
`GITLEAKS_` variable reaches it; its exit 0 (clean) or that one, any other a failure, and so a word on its standard error. A case's
files are written under `c<n>/<its path>`, each with a canary's line after its own bytes, so that one run gives both the findings and the
proof that each file was read (P11's expectation, G; decision 160): a finding on the canary's own line is that proof, and never the case's.
A line of one sign stands between the two, so that the canary is no value of a key that ends the file. One rule of the pinned binary's, the one for
Sidekiq's address, matches at a text's very end alone, and so misses an address that ends a file here: no set holds one.

The criterion, fixed before any run (P8's expectation, D): a planted case of the four content rules both tools cover is caught
when gitleaks reports a finding in its expected file whose lines hold its expected line; a finding there at another line is
"elsewhere". A place that is no file's content, and a file whose canary gitleaks does not report, never read, are counted apart, never
its miss. A case the runner did not measure leaves both sides; a failure of gitleaks marks its side failed and never takes a
case out of the kit's count (decision 84).

On the blind reserve (P9's expectation, D2 and D3; decision 114), whose interface carries no values: each case's needles come
by type from its expected findings' lines, never the whole line, and a case whose line its type's rule cannot read leaves
gitleaks' side as "not measured: value"; the side reads only the measured cases of the four content rules that have files.
"""
import json
import os
import random
import re
import shutil
import string
import subprocess
import tempfile
from pathlib import Path

CONFIG = Path(__file__).resolve().with_name("gitleaks.toml")
KEPT = ("PATH", "HOME", "TMPDIR", "LANG", "LC_ALL")  # the environment gitleaks gets: nothing of its own
CONTENT_RULES = ("private_key", "token", "password_assignment", "url_credentials")
CANARY_PREFIX = "gh" + "p_"  # a token shape gitleaks' default rules catch; its body drawn at run time
LIMIT = 600  # seconds for one run of gitleaks over a set
FOUND = 9  # its exit when it finds, by --exit-code: its own, 1, is also that of a configuration that does not parse (decision 160)
WINDOW = 8
ESCAPES = ((b"\\u003c", b"<"), (b"\\u003e", b">"), (b"\\u0026", b"&"))  # Go's HTML escapes in a JSON string
KEY = re.compile(r"(?:senha|password|passwd|pwd|token|secret|api[_.-]?key|client[_.-]?secret"
                 r"|aws[_.-]?secret[_.-]?access[_.-]?key|secret[_.-]?key)[\"'`]?\s*(?::=|=>|=|:)\s*", re.I)  # PLAN.md, 2.2
PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "sk-ant-", "sk-proj-", "sk-", "AKIA", "ASIA", "xoxb-",
            "xoxp-", "xapp-", "pat-")  # PLAN.md, 2.2, each in its vendor's case
RUN = re.compile(r"[A-Za-z0-9_-]+")
BODIES = {"ghp_": r"[A-Za-z0-9]{20,}", "gho_": r"[A-Za-z0-9]{20,}", "ghu_": r"[A-Za-z0-9]{20,}", "ghs_": r"[A-Za-z0-9]{20,}",
          "ghr_": r"[A-Za-z0-9]{20,}", "github_pat_": r"[A-Za-z0-9_]{20,}", "sk-ant-": r"[A-Za-z0-9_-]{20,}",
          "sk-proj-": r"[A-Za-z0-9_-]{20,}", "sk-": r"[A-Za-z0-9_-]{20,}", "AKIA": r"[A-Z0-9]{16}", "ASIA": r"[A-Z0-9]{16}",
          "xoxb-": r"[A-Za-z0-9-]{10,}", "xoxp-": r"[A-Za-z0-9-]{10,}", "xapp-": r"[A-Za-z0-9-]{10,}",
          "pat-": r"[a-z0-9]+-[0-9a-f-]{30,}"}  # PLAN.md, 2.2's bodies, written again here: src/ is frozen and only read
AUTHORITY_END = re.compile(r"[/?#\s'\"`<>()]")
BASE64 = re.compile(r"[A-Za-z0-9+/=]+")


class Failed(Exception):
    """gitleaks' side failed for a run, with its class; never a value."""


class Unreadable(Exception):
    """An expected line its type's rule cannot read (decision 114): the type alone, never the line."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


def arguments(config, report, ignore, scanned):
    return ["dir", f"--config={config}", "--redact=100", "--report-format=json", f"--report-path={report}",
            f"--gitleaks-ignore-path={ignore}", "--no-banner", "--log-level=error", f"--exit-code={FOUND}", str(scanned)]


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


def cleaned(data, paths=()):
    """The report's bytes as the value check reads them, one function for P8's values and the reserve's needles: Go's escapes
    undone first, then every exact copy of a path the harness wrote taken out, the longest first (decision 109)."""
    for escaped, plain in ESCAPES:
        data = data.replace(escaped, plain)
    for path in sorted(paths, key=len, reverse=True):
        data = data.replace(path.encode("utf-8", "surrogateescape"), b"")
    return data


def carries(data, values, paths=()):
    """How many values the report's bytes carry, whole or by a run of 8 characters of their core; Go's escapes undone first, then
    every exact copy of a path the harness wrote taken out, the longest first (decision 109): a value outside them still counts."""
    data = cleaned(data, paths)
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


def url_needles(line):
    """Each URL's password, after a `://`, its authority ending at the first `/`, `?`, `#`, white space or quote, the
    password between its first `:` and its last `@`: by its runs of 8, or, shorter than 8, inside its own context,
    `<user>:<password>@`, searched whole."""
    found = []
    for at in (m.end() for m in re.finditer("://", line)):
        rest = line[at:]
        end = AUTHORITY_END.search(rest)
        authority = rest[:end.start()] if end else rest
        userinfo = authority[:authority.rfind("@")] if "@" in authority else ""
        if ":" in userinfo:
            user, password = userinfo.split(":", 1)
            if password:
                found.append(("windows", password) if len(password) >= WINDOW else ("whole", f"{user}:{password}@"))
    return found


def key_needles(lines, at):
    """A private key's body, from its header's line to its footer's: each body line of base64's alphabet alone and of 8
    characters or more; a shorter tail, the armor and its headers, none; on one line, its `\\n` escapes undone first."""
    line = lines[at]
    if "-----BEGIN" not in line:
        return []
    begin = line.index("-----BEGIN")
    if "-----END" in line[begin:]:
        block = line[begin:line.index("-----END", begin)].replace("\\n", "\n")
    else:
        ends = [k for k in range(at + 1, len(lines)) if "-----END" in lines[k]]
        if not ends:
            return []
        block = "\n".join(lines[at:ends[0]])
    pieces = [piece.strip().strip("\"',") for piece in block.split("\n")[1:]]
    return [("windows", piece) for piece in pieces if len(piece) >= WINDOW and BASE64.fullmatch(piece)]


def password_needles(line):
    """Each value after one of the plan's keys and its operator: between quotes, or, bare, to the first white space or quote,
    as the kit reads a bare value (H-12); of 8 characters or more, the rule's own length."""
    found = []
    for key in KEY.finditer(line):
        rest = line[key.end():]
        if rest[:1] in ("'", '"', "`"):
            close = rest.find(rest[0], 1)
            value = rest[1:close] if close > 0 else ""
        else:
            value = re.match(r"[^\s'\"`]*", rest).group(0)  # to white space or a quote, as the kit's own bare value (H-12)
        if len(value) >= WINDOW:
            found.append(("windows", value))
    return found


def token_needles(line):
    """Each run of letters, digits, `_` and `-` that starts with one of the plan's prefixes, in its vendor's case, and whose
    rest is that prefix's body by the plan's rule (H-03): a name made of a prefix and a word is no needle."""
    found = []
    for run in RUN.finditer(line):
        prefix = next((p for p in sorted(PREFIXES, key=len, reverse=True) if run.group(0).startswith(p)), None)
        if prefix and re.fullmatch(BODIES[prefix], run.group(0)[len(prefix):]) and len(run.group(0)) >= WINDOW:
            found.append(("windows", run.group(0)))
    return found


def needles(case):
    """The needles of a case's expected findings in a file's content, by type (decision 114); Unreadable when a type's rule
    reads nothing on its line: never the whole line."""
    by_line = {"url_credentials": url_needles, "password_assignment": password_needles, "token": token_needles}
    found = []
    for finding in expected(case):
        kinds = [kind for kind in finding["types"] if kind in CONTENT_RULES]
        if not kinds or finding["place"] != "content":
            continue
        data = case["files"][finding["file"]]["data"].reveal()
        text = data if isinstance(data, str) else data.decode("utf-8", "surrogateescape")
        lines = [line.rstrip("\r") for line in text.split("\n")]
        for kind in kinds:
            got = key_needles(lines, finding["line"] - 1) if kind == "private_key" else by_line[kind](lines[finding["line"] - 1])
            if not got:
                raise Unreadable(kind)
            found += got
    return found


def held(data, found, paths=()):
    """How many needles the report's bytes hold, Go's escapes undone and every exact copy of a written path taken out first
    (decision 109): a needle of 8 characters or more by any of its runs of 8; a short one, in its context, whole."""
    data = cleaned(data, paths)
    count = 0
    for mode, text in found:
        coded = text.encode("utf-8", "surrogateescape")
        pieces = [coded] if mode == "whole" else [coded[i:i + WINDOW] for i in range(len(coded) - WINDOW + 1)]
        count += any(piece in data for piece in pieces)
    return count


def scan(binary, scanned, values, config=CONFIG, limit=LIMIT, written=(), found=None):
    """gitleaks over a folder: its findings, read only after the report is checked to carry no value; else Failed. The check
    reads P8's values by `carries`, or, given `found`, the reserve's needles by `held` (decision 114)."""
    with tempfile.TemporaryDirectory() as aside:
        cwd, ignore, report = Path(aside, "cwd"), Path(aside, "ignore"), Path(aside, "report.json")
        cwd.mkdir()
        ignore.mkdir()
        try:
            done = subprocess.run([str(binary), *arguments(config, report, ignore, scanned)], cwd=cwd, env=environment(),
                                  capture_output=True, timeout=limit)
        except subprocess.TimeoutExpired:
            raise Failed("failed: its time limit") from None
        if done.returncode not in (0, FOUND):
            raise Failed(f"failed: exit {done.returncode}")
        if done.stderr.strip():  # with the log at error, a word there is an error, whatever its exit; never printed
            raise Failed("failed: a word on its standard error")
        if not report.is_file():
            raise Failed("failed: no report")
        data = report.read_bytes()
        roots = {str(scanned), os.path.realpath(str(scanned))}
        paths = [f"{root}/{name}" for root in roots for name in written] + list(written)
        count = carries(data, values, paths) if found is None else held(data, found, paths)
        if count:  # deleted unread with its folder
            raise Failed(f"failed: the report carries {count} value{'' if count == 1 else 's'}")
        try:
            findings = json.loads(data)
        except ValueError:
            raise Failed("failed: a report that is not JSON") from None
    if not isinstance(findings, list) or not all(isinstance(f, dict) for f in findings):
        raise Failed("failed: a report that is not a list")
    if done.returncode == FOUND and not findings:
        raise Failed(f"failed: exit {FOUND} with no finding")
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


def with_canary(data, n, k):
    """A file's own bytes; a line of one sign, which no rule lets stand between an operator and its value; and its canary's line, the last."""
    return (data if isinstance(data, bytes) else data.encode()) + b"\n#\n" + canary(n, k).encode() + b"\n"


def read_back(hits, sets):
    """One run's findings, `placed`, told apart (P11, G): those of the files' own lines; and the files never read, (set, file), whose canary,
    on the last line written, it does not report. A finding that starts before that line and runs into it is neither, and fails the side."""
    lines = {(n, k): with_canary(data, n, k).count(b"\n") for n, files in enumerate(sets) for k, (_, data) in enumerate(files)}
    if any(start < lines[n, k] <= end for n, k, start, end, _ in hits):
        raise Failed("failed: a finding that runs into the planted line")
    seen = {(n, k) for n, k, start, _, _ in hits if start == lines[n, k]}
    return [hit for hit in hits if hit[2] != lines[hit[0], hit[1]]], set(lines) - seen


class _Shown:
    """A canary as the value check reads it."""

    def __init__(self, text):
        self.text = text

    def reveal(self):
        return self.text


def expected(case):
    return case["expected"]["without_word"].get("findings", [])


def against(wanted, mine, unread):
    """A case expected to block, by its wanted findings, each in a file's content (both sides' one criterion, decision 121):
    not read when gitleaks does not read one of their files; caught when each is on a line one of `mine` spans; else missed."""
    if any(f["file"] in unread for f in wanted):
        return {"verdict": "not read", "why": "its file"}
    if all(any(k == f["file"] and start <= f["line"] <= end for k, start, end, _ in mine) for f in wanted):
        return {"verdict": "caught"}
    return {"verdict": "missed", "elsewhere": len(mine)}


def verdict(case, got, mine, unread):
    """One case's verdict on gitleaks' side, by P8's criterion: `mine` its findings as (file, start, end, rule), `unread` its
    files whose canary gitleaks does not report."""
    wanted = expected(case)
    quiet = {"verdict": "not read", "why": "its file, expected quiet"} if unread else {"verdict": "quiet"}  # never quiet for never having been read (P11, G)
    if got.get("outcome") == "not_measured":
        return {"verdict": "not measured"}
    if case["rule"] in CONTENT_RULES and wanted and not case["near_miss"]:
        if any(f["place"] != "content" for f in wanted):
            return {"verdict": "not read", "why": "not a file's content"}
        return against(wanted, mine, unread)
    if case["rule"] in CONTENT_RULES and case["near_miss"]:
        return {"verdict": "alarm", "findings": len(mine)} if mine else quiet
    if wanted and any(f["place"] != "content" for f in wanted) and case["rule"] == "env_file":
        return {"verdict": "not read", "why": "not a file's content"}
    return {"verdict": "another case", "findings": len(mine)} if mine else quiet


def measured(cases, kit, clean, binary, values, config=CONFIG):
    """gitleaks' side over the planted cases and the clean set: each case's verdict, the clean hits by their position, the clean files never read, the
    inline allow comments counted; or its failure, with no verdict (decision 84)."""
    sets = [files_of(case) for case in cases] + [files_of(clean)]
    allow = sum(b"gitleaks" + b":allow" in (data if isinstance(data, bytes) else data.encode()) for files in sets for _, data in files)
    shown = [_Shown(canary(n, k)) for n, files in enumerate(sets) for k in range(len(files))]
    try:
        with tempfile.TemporaryDirectory() as work:
            where = write([[(raw, with_canary(data, n, k)) for k, (raw, data) in enumerate(files)] for n, files in enumerate(sets)], work)
            hits = placed(scan(binary, work, list(values) + shown, config, written=list(where)), work, where)
        found, unread = read_back(hits, sets)
    except Failed as failure:
        return {"failed": str(failure), "cases": [], "clean": [], "allow comments": allow}
    verdicts = [verdict(case, got, [f[1:] for f in found if f[0] == n], {k for m, k in unread if m == n})
                for n, (case, got) in enumerate(zip(cases, kit))]
    clean_hits = [{"file": k, "line": start, "rule": rule} for n, k, start, _, rule in found if n == len(cases)]
    return {"failed": None, "cases": verdicts, "clean": clean_hits, "clean not read": sorted(k for n, k in unread if n == len(cases)), "allow comments": allow}


def reserve_verdict(case, mine, unread):
    """One reserve case's verdict on gitleaks' side (decision 121, R3): only its expected findings in a file's content of the
    four types both tools cover are wanted, the others not gitleaks' to catch; a case expected to block, a near miss among
    them, is caught or missed by them; one expected to pass gives an alarm or stays quiet. The cases not measured never come
    here: `reserve_measured` gives them their verdict."""
    branch = case["expected"]["without_word"]
    wanted = [f for f in branch.get("findings", []) if f["place"] == "content" and set(f["types"]) & set(CONTENT_RULES)]
    if branch["outcome"] == "block":
        return against(wanted, mine, unread) if wanted else {"verdict": "not read", "why": "not a file's content"}
    return {"verdict": "alarm", "findings": len(mine)} if mine else {"verdict": "not read", "why": "its file, expected quiet"} if unread else {"verdict": "quiet"}


def as_written(folder, raws):
    """Whether each part of each of a case's written paths is on the disk spelled as written, read back by listing its folder:
    a disk that ignores case or Unicode's normalization keeps the first spelling of a name and writes a second into it, with no
    error, and gitleaks then reports a name no written path holds (decision 128; the pre-mortem's PM-H-01)."""
    for raw in raws:
        parent = Path(folder)
        for part in raw.split("/"):
            if part not in os.listdir(parent):
                return False
            parent = parent / part
    return True


def reserve_measured(cases, kit, binary, config=CONFIG):
    """gitleaks' side over the blind reserve (P9's expectation, D3): only the cases of the four content rules that the kit
    measured and that have files, each with its needles (decision 114); a case not measured at the read or at the build, "not
    measured", and one whose line its type's rule cannot read, "not measured: value", on this side alone; any other exception
    of one case, at its needles or at its files' writing, or its files not on the disk as written, read back ("file: collision",
    decision 128), that case's "not measured" by its class, never the side's (decision
    121, R4); the other rules' cases not this side's; the cases scanned with no needle counted by rule (decision 122). Each
    case's verdict by `reserve_verdict`, or the side's failure, with no verdict (decision 84)."""
    verdicts, chosen, found, no_needle = [None] * len(cases), [], [], {}
    for n, (case, got) in enumerate(zip(cases, kit)):
        if case.get("not_measured") or got.get("outcome") == "not_measured":
            verdicts[n] = {"verdict": "not measured"}
        elif case["rule"] not in CONTENT_RULES:
            verdicts[n] = {"verdict": "not this side"}
        else:
            try:
                mine = needles(case)
            except Unreadable as reason:
                verdicts[n] = {"verdict": "not measured", "why": f"value: {reason.kind}"}
                continue
            except Exception as error:  # one case's error its own (R4); its class alone, never its message
                verdicts[n] = {"verdict": "not measured", "why": f"case: {type(error).__name__}"}
                continue
            found += mine
            if not mine:
                no_needle[case["rule"]] = no_needle.get(case["rule"], 0) + 1
            chosen.append(n)
    try:
        with tempfile.TemporaryDirectory() as work:
            kept, where = [], {}
            for n in chosen:
                try:
                    for k, (raw, data) in enumerate(files_of(cases[n])):
                        target = Path(work, f"c{len(kept)}", raw)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(with_canary(data, len(kept), k))
                        where[f"c{len(kept)}/{raw}"] = (len(kept), k)
                except OSError as error:  # a file the disk refuses: that case's alone (R4)
                    shutil.rmtree(Path(work, f"c{len(kept)}"), ignore_errors=True)
                    where = {w: v for w, v in where.items() if v[0] != len(kept)}
                    verdicts[n] = {"verdict": "not measured", "why": f"file: {type(error).__name__}"}
                    continue
                if not as_written(Path(work, f"c{len(kept)}"), [raw for raw, _ in files_of(cases[n])]):  # read back (decision 128)
                    shutil.rmtree(Path(work, f"c{len(kept)}"), ignore_errors=True)
                    where = {w: v for w, v in where.items() if v[0] != len(kept)}
                    verdicts[n] = {"verdict": "not measured", "why": "file: collision"}
                    continue
                kept.append(n)
            found += [("windows", canary(n, k)) for n, k in where.values()]  # the canaries join the needles, by their runs
            hits = placed(scan(binary, work, [], config, written=list(where), found=found), work, where)
        hits, unread = read_back(hits, [files_of(cases[n]) for n in kept])
    except Failed as failure:
        return {"failed": str(failure), "cases": [], "no needle": no_needle}
    for m, n in enumerate(kept):
        verdicts[n] = reserve_verdict(cases[n], [f[1:] for f in hits if f[0] == m], {k for s, k in unread if s == m})
    return {"failed": None, "cases": verdicts, "no needle": no_needle}
