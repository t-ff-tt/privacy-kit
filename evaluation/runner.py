"""The runner (P4; PLAN.md, 2.12 and 4.1): one for the planted, the clean and, in P9, the blind sets.

run() writes each case's files under a folder of its own, runs the kit once, as a process, over all of
them, and reads its output back into each case's outcome, in the planted set's form. The output is never
printed nor stored, since a path may hold a value. match() finds a shown path's file: each [<types>] in
it stands for any characters, and the rest must be the file's path as the kit shows it; a shown path that
matches no file of its case, or more than one, stops the run, never guessed: two paths that print alike,
such as a byte that is not UTF-8 and a character of the same code point, are refused so (P2's reviewer, R-09).
"""
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent / "src")
sys.path.insert(0, SRC)
from privacy_kit.findings import show  # noqa: E402

RUN = ("import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit import rules; from privacy_kit.cli import main; "
       "word = {'ships': None, 'with': True, 'without': False}[sys.argv[2]]; "
       "sys.exit(main(['--no-private-terms', 'scan', *sys.argv[3:]], detectors=None if word is None else rules.build(word)))")  # R-09: a flag, always
TYPES = r"[a-z0-9_]+(?:, [a-z0-9_]+)*"
FINDING = re.compile(rf"(?P<shown>.+?)(?::(?P<line>[1-9][0-9]*)|: in the path): (?P<types>{TYPES})")
REVIEW = re.compile(r"(?P<shown>.+?): review: .*")
BRACKET = re.compile(rf"\[{TYPES}\]")
CASE = re.compile(r"c([0-9]+)/(.*)", re.S)


class RunnerError(Exception):
    """The kit's output could not be read back: why, with a case's index, never a path nor a value."""


SHAPES = {"cpf": r"[0-9 .()/+-]+", "cnpj_numeric": r"[0-9 .()/+-]+", "phone": r"[0-9 .()/+-]+",
          "cnpj_alphanumeric": r"[0-9A-Za-z .()/+-]+", "email": r"[^/\s]+(?:@|%40|u0040|&#64;)[^/\s]+",
          "meta_user_id": r"[A-Z]{2}\.(?:ENT\.)?[0-9]+", "env_file": r"[^/]+"}  # a bracket's own types' characters (decision 104); env_file's hit is a file's name alone


def fitting(shown):
    """The pattern a shown path stands for: each bracket fits the characters of its own types, or any characters when one of
    them has no shape of its own (a term, a home path, a secret)."""
    def bracket(text):
        types = text[1:-1].split(", ")
        return "(?:" + "|".join(SHAPES[t] for t in types) + ")" if all(t in SHAPES for t in types) else ".+?"
    parts = BRACKET.split(shown)
    return re.compile(re.escape(parts[0]) + "".join(bracket(b) + re.escape(p) for b, p in zip(BRACKET.findall(shown), parts[1:])),
                      re.S)


def rank(where):
    return 0 if where == "path" else float("inf") if where == "review" else where


def placed(lines, raws, case):
    """Each line's file, by the kit's own order (decision 104): the kit prints a file's lines together, its path's first, its
    content's up by line, its review last, in the order it reads its files, which `raws` follows; a line that does not go on
    from the one before starts a new group. Each group takes a file after the last one placed whose path its shown path fits;
    one placement fitting every group holds, and any other count is refused, never guessed. `lines` are (shown path, place:
    'path', a line's number or 'review'); the result, each line's position in `raws`."""
    groups = []
    for n, (shown, where) in enumerate(lines):
        if groups and groups[-1][0] == shown and rank(where) > rank(lines[groups[-1][1][-1]][1]):
            groups[-1][1].append(n)
        else:
            groups.append((shown, [n]))
    fits = [[k for k, raw in enumerate(raws) if fitting(shown).fullmatch(show(raw))] for shown, _ in groups]
    memo = {}

    def ways(g, after):
        if g == len(groups):
            return 1
        if (g, after) not in memo:
            memo[g, after] = min(2, sum(ways(g + 1, k) for k in fits[g] if k > after))
        return memo[g, after]
    total = ways(0, -1)
    if total != 1:
        raise RunnerError(f"case {case}: its lines fit {total} placements of its files")
    found, after = [None] * len(lines), -1
    for g, (_, members) in enumerate(groups):
        after = next(k for k in fits[g] if k > after and ways(g + 1, k))
        for n in members:
            found[n] = after
    return found


def run(cases, python=sys.executable, word_required=None):
    """Each case, a list of (raw path, bytes): its outcome, in the planted set's form. With word_required None, the kit
    runs as it ships, as P9 runs it; True or False runs that branch of the context word (the expectation of P5)."""
    branch = {None: "ships", True: "with", False: "without"}[word_required]
    with tempfile.TemporaryDirectory() as work:
        paths = []
        for n, files in enumerate(cases):
            for raw, data in files:
                target = Path(work, f"c{n}", raw)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                paths.append(f"c{n}/{raw}")
        done = subprocess.run([python, "-I", "-c", RUN, SRC, branch, *paths], cwd=work, capture_output=True)  # -I: no PYTHON* variable read
    if done.returncode not in (0, 1, 3):
        raise RunnerError(f"the kit exited {done.returncode}")
    findings, reviews, read_lines = [[] for _ in cases], [[] for _ in cases], [[] for _ in cases]
    lines = done.stdout.decode("utf-8", "surrogateescape").split("\n")
    summary = lines[-2] if len(lines) >= 2 else None
    for line in lines[:-2]:
        read = REVIEW.fullmatch(line) or FINDING.fullmatch(line)
        where = CASE.fullmatch(read.group("shown")) if read else None
        if where is None or int(where.group(1)) >= len(cases):
            raise RunnerError("a line of the kit's output was not read")
        place = "review" if read.re is REVIEW else int(read.group("line")) if read.group("line") else "path"
        read_lines[int(where.group(1))].append((where.group(2), place, None if read.re is REVIEW else read.group("types")))
    for n, got in enumerate(read_lines):  # the scan mode reads a case's files in its arguments' order, the case's own
        for (_, place, types), index in zip(got, placed([(shown, place) for shown, place, _ in got], [raw for raw, _ in cases[n]], n)):
            if place == "review":
                reviews[n].append(index)
            else:
                findings[n].append({"types": types.split(", "), "place": "path" if place == "path" else "content",
                                    "file": index, "line": None if place == "path" else place})
    if not coherent(done.returncode, summary, sum(map(len, findings)), sum(map(len, reviews))):
        raise RunnerError(INCOHERENT)  # an exit with no coherent summary is never pass, as in the places' run (AF2's item 16)
    return [{"outcome": "block", "findings": found} if found else {"outcome": "review", "files": reviewed} if reviewed
            else {"outcome": "pass"} for found, reviewed in zip(findings, reviews)]


# P6: the runner of the places that are not a file (the expectation of P6, J), the one P9 uses for the blind reserve;
# from P7, the tag's places too (the expectation of P7, I); from AF, in two phases, by decision 84's rule

PLACES_RUN = ("import sys; sys.path.insert(0, sys.argv[1]); from privacy_kit import rules; from privacy_kit.cli import main; "
              "word = {'ships': None, 'with': True, 'without': False}[sys.argv[2]]; "
              "sys.exit(main(sys.argv[3:], detectors=None if word is None else rules.build(word)))")
IDENTITY_LINE = re.compile(r"(author|committer): (identity)")
MESSAGE_LINE = re.compile(rf"(message|trailer):([1-9][0-9]*): ({TYPES})")
TAG_LINE = re.compile(rf"tag .+?: (?:tagger: identity|(?:message|trailer):(?P<line>[1-9][0-9]*): (?P<types>{TYPES}))")
NAME_LINE = re.compile(rf"(?:ref|tag) .+?: in the name: (?P<types>{TYPES})")
TIME = re.compile(r".*: review: its (?:path's )?search (?:passed [0-9.]+ s|failed).*")  # the engine's own review, read first
OTHER_REVIEW = re.compile(r"(?:message|tag .+?|ref .+?): review: .*")  # a review of no file: a message's, a tag's, a name's
SUMMARY = re.compile(r"kit: (?:clean: .+|blocked: (?P<found>[0-9]+) findings?(?:; (?P<also>[0-9]+) (?:files?|places?) in review)?"
                     r"|review: (?P<reviewed>[0-9]+) (?:files?|places?))")  # summary() and told(), in src/privacy_kit/cli.py
GRACE = 2.0  # seconds a call past its limit waits for its pipe once its group is ended, or its child killed (decision 96)
CASE_LIMIT = 120  # seconds for a case's kit calls together (decision 84): its three calls, each at most 2.3's 10 s plus the
#                   engine child's start limit of 10 s, 60 s, twice
ORDER = ("stopped", "harness time", "incoherent", "unread", "unread path", "time", "block", "review", "pass")  # decision 84
MEASURED = ("block", "review", "pass")  # the kit's answers that are measured; every other outcome is named (AF2's item 13)
INCOHERENT = "the kit's summary does not agree with its exit and its lines"


def kit_flags(terms):
    """The terms flag of a case: its own fake list by --terms, or --no-private-terms; always one of the two, so that no run
    of the runner reads the owner's list (the expectation of P6, RN2)."""
    return ["--no-private-terms"] if terms is None else ["--terms", str(terms)]


def kit(python, folder, env, branch, *args, given=None, limit=None):
    """One kit call, as the hooks run it: its exit code and its output's lines, the summary last; None past its limit, its
    whole process group killed, so that no child of it keeps running."""
    child = subprocess.Popen([python, "-I", "-c", PLACES_RUN, SRC, branch, *args], cwd=folder, env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        out, _ = child.communicate(given, timeout=limit)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):  # the group already ended, its leader alone left, not reaped (macOS; AF2's item 8)
            child.kill()
        try:
            child.communicate(timeout=GRACE)
        except subprocess.TimeoutExpired:  # a process outside the group still holds the pipe: given up (decision 96)
            pass
        return None
    return child.returncode, out.decode("utf-8", "surrogateescape").split("\n")[:-1]


def prepared(n, case, work):
    """Phase 1, a case's build (decision 84, (2)): its repository by `reader.build`, read back; its message's and its terms'
    files; and, for a tag, its commit and its tag by `reader.commit` and the push's lines; or its not measured outcome."""
    from evaluation import reader
    if case.get("not_measured"):
        return {"outcome": "not_measured", "why": case["not_measured"]}
    step = "files"
    try:
        folder = Path(work, f"c{n}")
        who, wanted = reader.build(case, folder)
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", **who)
        step = "order"  # the kit's commit mode reads the index in Git's order, read back here (decision 104)
        listed = subprocess.run(["git", "-C", str(folder), "ls-files", "-z"], env=env, capture_output=True, check=True).stdout
        raws = [entry["path"].reveal() for entry in case["files"]]
        coded = [raw.encode("utf-8", "surrogateescape") for raw in raws]
        listed = listed.split(b"\0")[:-1]  # the case's files and what the reader adds, its identities list when the case has none
        order = [(coded.index(name) if name in coded else None, name.decode("utf-8", "surrogateescape")) for name in listed]
        if sorted(k for k, _ in order if k is not None) != list(range(len(raws))):
            return {"outcome": "not_measured", "why": "build: order"}
        step = "message"
        message = Path(work, f"c{n}.message")
        message.write_bytes(reader.encoded(reader.DEFAULT_MESSAGE if case["message"] is None else case["message"].reveal(), "message"))
        step = "terms"
        terms = None
        if case["terms"] is not None:
            terms = Path(work, f"c{n}.terms")
            terms.write_bytes(reader.encoded(case["terms"].reveal(), "terms"))
        step = "tag"
        tag = None
        if case["tag"] is not None:
            tag_folder = Path(work, f"t{n}")
            reader.commit(case, tag_folder)
            tag_env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
            tag_env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            rev = lambda name: subprocess.run(["git", "-C", str(tag_folder), "rev-parse", name], env=tag_env, capture_output=True,
                                              check=True).stdout.decode().strip()
            commit, name = rev("HEAD"), case["tag"]["name"].reveal()
            given = (f"refs/heads/main {commit} refs/heads/main {commit}\n"
                     f"refs/tags/{name} {rev('refs/tags/' + name)} refs/tags/{name} {'0' * len(commit)}\n").encode(
                         "utf-8", "surrogateescape")
            tag = (tag_folder, tag_env, given)
    except reader.NotFaithful as error:
        return {"outcome": "not_measured", "why": f"recorded otherwise: {error}"}
    except reader.BuildError as error:
        return {"outcome": "not_measured", "why": f"build: {error}"}
    except reader.Invalid as error:
        return {"outcome": "not_measured", "why": f"interface: {error.field}"}
    except Exception:
        return {"outcome": "not_measured", "why": f"build: {step}"}
    return {"folder": folder, "env": env, "message": message, "terms": terms, "tag": tag, "raws": raws, "order": order}


def coherent(code, summary, findings, reviews):
    """Whether a call's summary line agrees with its exit code and with the lines read (decision 84, (3))."""
    told = SUMMARY.fullmatch(summary or "")
    if told is None:
        return False
    if code == 0:
        return summary.startswith("kit: clean: ") and findings == reviews == 0
    if code == 1:
        return told.group("found") is not None and int(told.group("found")) == findings >= 1 and int(told.group("also") or 0) == reviews
    return told.group("reviewed") is not None and findings == 0 and int(told.group("reviewed")) == reviews >= 1


def answered(n, ready, python, branch, limit):
    """Phase 2, the kit on a built case (decision 84, (3)): each call read line by line, a review by its reason first; the
    case's outcome, the first of ORDER that holds."""
    classes, found, reviewed, files_read = set(), [], [], []
    flags = kit_flags(ready["terms"])
    calls = [("commit", ready["folder"], ready["env"], [*flags, "commit"], None),
             ("message", ready["folder"], ready["env"], [*flags, "hook", "commit-msg", "--", str(ready["message"])], None)]
    if ready["tag"] is not None:
        calls.append(("push", ready["tag"][0], ready["tag"][1], [*flags, "hook", "pre-push", "--", "origin", "origin"], ready["tag"][2]))
    deadline = time.monotonic() + limit
    for mode, folder, env, args, given in calls:
        done = kit(python, folder, env, branch, *args, given=given, limit=max(deadline - time.monotonic(), 0.01))
        if done is None:
            classes.add("harness time")
            break
        code, lines = done
        if code not in (0, 1, 3):
            classes.add("stopped")
            continue
        body, summary = (lines[:-1], lines[-1]) if lines else ([], None)
        findings = reviews = 0
        for line in body:
            if TIME.fullmatch(line):
                classes.add("time")
                reviews += 1
            elif mode == "commit" and IDENTITY_LINE.fullmatch(line):
                found.append({"types": ["identity"], "place": IDENTITY_LINE.fullmatch(line).group(1), "file": None, "line": None})
                findings += 1
            elif mode == "commit" and (REVIEW.fullmatch(line) or FINDING.fullmatch(line)):
                read = REVIEW.fullmatch(line) or FINDING.fullmatch(line)
                place = "review" if read.re is REVIEW else int(read.group("line")) if read.group("line") else "path"
                files_read.append((read.group("shown"), place, None if read.re is REVIEW else read.group("types")))
                if read.re is REVIEW:
                    reviews += 1
                else:
                    findings += 1
            elif mode == "message" and MESSAGE_LINE.fullmatch(line):
                read = MESSAGE_LINE.fullmatch(line)
                found.append({"types": read.group(3).split(", "), "place": read.group(1), "file": None, "line": int(read.group(2))})
                findings += 1
            elif mode == "push" and TAG_LINE.fullmatch(line):
                read = TAG_LINE.fullmatch(line)
                found.append({"types": ["identity"], "place": "tagger", "file": None, "line": None} if read.group("types") is None
                             else {"types": read.group("types").split(", "), "place": "tag_message", "file": None,
                                   "line": int(read.group("line"))})
                findings += 1
            elif mode == "push" and NAME_LINE.fullmatch(line):
                found.append({"types": NAME_LINE.fullmatch(line).group("types").split(", "), "place": "name", "file": None, "line": None})
                findings += 1
            elif mode != "commit" and OTHER_REVIEW.fullmatch(line):
                classes.add("review")
                reviews += 1
            else:
                classes.add("unread")
        if not coherent(code, summary, findings, reviews):
            classes.add("incoherent")
    if files_read:  # each line's file by the kit's own order, Git's index (decision 104)
        try:
            positions = placed([(shown, place) for shown, place, _ in files_read], [name for _, name in ready["order"]], n)
        except RunnerError:
            classes.add("unread path")
        else:
            for (_, place, types), position in zip(files_read, positions):
                index = ready["order"][position][0]
                if index is None:  # a line on a file the reader added, not the case's
                    classes.add("unread path")
                elif place == "review":
                    reviewed.append(index)
                else:
                    found.append({"types": types.split(", "), "place": "path" if place == "path" else "content", "file": index,
                                  "line": None if place == "path" else place})
    if found:
        classes.add("block")
    if reviewed:
        classes.add("review")
    first = next(outcome for outcome in ORDER if outcome in classes | {"pass"})
    if first == "block":
        return {"outcome": "block", "findings": found}
    if first == "review":
        return {"outcome": "review", "files": reviewed}
    return {"outcome": first}


def run_places(cases, python=sys.executable, word_required=None):
    """Each case, in the planted set's form: its outcome, by place, in two phases, chained, with no look between them
    (decision 84): first every case built and read back, its tag included, a case decided without the kit not measured; then
    the kit on each built case, as the hooks run it, its commit mode, its message mode and, for a tag, its push mode, with the
    case's own terms list or --no-private-terms, its calls within CASE_LIMIT together; the outputs never printed nor stored."""
    branch = {None: "ships", True: "with", False: "without"}[word_required]
    with tempfile.TemporaryDirectory() as work:
        ready = [prepared(n, case, work) for n, case in enumerate(cases)]
        return [r if "outcome" in r else answered(n, r, python, branch, CASE_LIMIT) for n, r in enumerate(ready)]
