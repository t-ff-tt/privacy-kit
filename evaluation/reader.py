"""The blind reserve's reader (P1b; PLAN.md, 4.1; the interface in docs/method/briefs/reserve.md, lines 52 to 84).

load() runs a generator of the reserve's interface in a child process, whose output is never printed,
checks each case against that interface and turns it into the planted set's form: every value in a
masked value, every file named by its index. outcome() picks the context word's branch; same()
compares two outcomes by their pairs of place, file, line and type (PLAN.md, 4.4, its note for P9);
commit() makes a case's commit and tag, from either set, with Git's verbatim cleanup and none of the
caller's Git configuration. Nothing here reads the blind reserve until P9.
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from evaluation.masked import MaskedValue

LIMIT = 600
KEYS = {"id", "rule", "near_miss", "files", "message", "author", "committer", "tag", "terms", "expected"}
TYPES = {"private_key", "token", "password_assignment", "url_credentials", "env_file", "cpf", "cnpj_numeric",
         "cnpj_alphanumeric", "phone", "email", "home_path", "identity", "private_term"}
RULES = TYPES | {"bare_11_digits", "review"}
LINED, UNLINED, FILED = {"content", "message", "trailer", "tag_message"}, {"path", "author", "committer", "tagger"}, {"content", "path"}
BRANCHES = ("without_word", "with_word")
IDENTITY = re.compile(r"(\S(?:[^<>\n]*\S)?) <([^<>\s]+)>")
DEFAULT_IDENTITY, DEFAULT_MESSAGE = "Kasu Tozi <kasu.tozi@example.org>", "Kasu tozi pake sute\n"
IDENTITIES, DATE = ".privacy-kit/identities", "2026-01-01T00:00:00+00:00"
STUB = """import base64, json, sys
folder, out = sys.argv[1], sys.argv[2]


def plain(value):
    if isinstance(value, bytes):
        return {"__bytes__": base64.b64encode(value).decode()}
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    return [plain(item) for item in value] if isinstance(value, (list, tuple)) else value


with open(out, "w") as handle:
    try:
        sys.path.insert(0, folder)
        import reserve
        handle.write(json.dumps({"seed": reserve.SEED}) + "\\n")
        for case_id in reserve.cases():
            handle.write(json.dumps({"id": case_id, "case": plain(reserve.build(case_id))}) + "\\n")
    except BaseException as error:
        handle.write(json.dumps({"error": type(error).__name__}) + "\\n")
        sys.exit(1)
"""


class ReaderError(Exception):
    """The generator could not be read: how it failed, never its message."""


class Invalid(Exception):
    """A case that breaks the interface, with the field, never the value."""


def unbytes(item):
    return base64.b64decode(item["__bytes__"]) if set(item) == {"__bytes__"} else item


def load(folder, wrapper=()):
    """The generator's seed and its cases, checked and in the planted set's form."""
    with tempfile.TemporaryDirectory() as work:
        out, cwd = Path(work) / "cases.jsonl", Path(work) / "cwd"
        cwd.mkdir()
        command = [*wrapper, sys.executable, "-I", "-B", "-c", STUB, str(Path(folder).resolve()), str(out)]
        try:
            done = subprocess.run(command, cwd=cwd, capture_output=True, timeout=LIMIT)
        except subprocess.TimeoutExpired:
            raise ReaderError(f"the generator ran past its limit of {LIMIT} s")
        lines = out.read_text().splitlines() if out.exists() else []
        if done.returncode:
            kind = json.loads(lines[-1]).get("error") if lines else None
            raise ReaderError(f"the generator failed: {kind or f'it exited {done.returncode}'}")
        seed, cases, seen = json.loads(lines[0])["seed"], [], set()
        for line in lines[1:]:
            item = json.loads(line, object_hook=unbytes)
            if item["id"] in seen:
                raise Invalid("the ids repeat")
            seen.add(item["id"])
            validate(item["id"], item["case"])
            cases.append(normalize(item["case"]))
    return seed, cases


def safe(path):
    """A path that stays inside the repository and out of its .git folder."""
    parts = path.split("/")
    return "" not in parts and ".." not in parts and all(part.casefold() != ".git" for part in parts)


def identity(text):
    return isinstance(text, str) and IDENTITY.fullmatch(text) is not None


def finding_holds(finding, paths):
    if not (isinstance(finding, dict) and set(finding) == {"types", "place", "path", "line"}):
        return False
    types, place, path, line = (finding[key] for key in ("types", "place", "path", "line"))
    return (isinstance(types, list) and len(types) > 0 and all(isinstance(kind, str) and kind in TYPES for kind in types)
            and types == sorted(set(types)) and place in LINED | UNLINED
            and (path in paths if place in FILED else path is None)
            and (type(line) is int and line >= 1 if place in LINED else line is None))


def validate(case_id, raw):
    """The brief's interface, key by key; Invalid names the field that breaks it."""
    def check(holds, where):
        if not holds:
            raise Invalid(f"{case_id}: {where}")
    check(isinstance(raw, dict) and set(raw) == KEYS, "its keys are not the interface's")
    check(raw["id"] == case_id, "its id is not its own")
    check(raw["rule"] in RULES, "rule")
    check(isinstance(raw["near_miss"], bool), "near_miss")
    check(isinstance(raw["files"], list), "files")
    for n, entry in enumerate(raw["files"]):
        check(isinstance(entry, dict) and set(entry) == {"path", "data"} and isinstance(entry["path"], str)
              and isinstance(entry["data"], bytes), f"files[{n}]")
        check(safe(entry["path"]), f"files[{n}].path")
    paths = [entry["path"] for entry in raw["files"]]
    check(len({path.casefold() for path in paths}) == len(paths), "files: a path repeats")
    check(raw["message"] is None or isinstance(raw["message"], str), "message")
    for key in ("author", "committer"):
        check(raw[key] is None or identity(raw[key]), key)
    tag = raw["tag"]
    check(tag is None or isinstance(tag, dict) and set(tag) == {"name", "tagger", "message"}
          and all(isinstance(value, str) for value in tag.values()) and identity(tag["tagger"]), "tag")
    terms = raw["terms"]
    check(terms is None or isinstance(terms, str) and any(
        line.strip() and not line.strip().startswith("#") for line in terms.split("\n")), "terms")
    expected = raw["expected"]
    check(isinstance(expected, dict) and set(expected) == set(BRANCHES), "expected")
    for branch in BRANCHES:
        found, where = expected[branch], f"expected.{branch}"
        check(isinstance(found, dict) and found.get("outcome") in ("pass", "review", "block"), where)
        if found["outcome"] == "pass":
            check(set(found) == {"outcome"}, where)
        elif found["outcome"] == "review":
            check(set(found) == {"outcome", "paths"} and isinstance(found["paths"], list) and len(found["paths"]) > 0
                  and all(path in paths for path in found["paths"]), where)
        else:
            check(set(found) == {"outcome", "findings"} and isinstance(found["findings"], list)
                  and len(found["findings"]) > 0, where)
            for n, finding in enumerate(found["findings"]):
                check(finding_holds(finding, paths), f"{where}.findings[{n}]")


def normalize(raw):
    """The planted set's form: every value masked, every file named by its index."""
    index = {entry["path"]: n for n, entry in enumerate(raw["files"])}

    def form(found):
        if found["outcome"] == "review":
            return {"outcome": "review", "files": [index[path] for path in found["paths"]]}
        if found["outcome"] == "pass":
            return {"outcome": "pass"}
        return {"outcome": "block", "findings": [{"types": finding["types"], "place": finding["place"], "file": None if
                                                  finding["path"] is None else index[finding["path"]], "line": finding["line"]}
                                                 for finding in found["findings"]]}
    tag = raw["tag"]
    return {"id": raw["id"], "rule": raw["rule"], "near_miss": raw["near_miss"],
            "files": [{"path": MaskedValue("path", entry["path"]), "data": MaskedValue("data", entry["data"])}
                      for entry in raw["files"]],
            **{key: None if raw[key] is None else MaskedValue(key, raw[key]) for key in ("message", "author", "committer", "terms")},
            "tag": None if tag is None else {key: MaskedValue(f"tag_{key}", tag[key]) for key in ("name", "tagger", "message")},
            "expected": {branch: form(raw["expected"][branch]) for branch in BRANCHES}}


def outcome(case, branch):
    """The outcome of the context word's branch that P5 decides."""
    if branch not in BRANCHES:
        raise ValueError(f"no branch {branch!r}")
    return case["expected"][branch]


def pairs(found):
    if found["outcome"] == "block":
        return found["outcome"], frozenset((finding["place"], finding["file"], finding["line"], kind)
                                           for finding in found["findings"] for kind in finding["types"])
    return found["outcome"], frozenset(found.get("files", ()))


def same(expected, actual):
    """The same outcome and the same pairs, however the hits of one line are grouped (doubt 14)."""
    return pairs(expected) == pairs(actual)


def git(folder, *args, who=None, text=None):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE, **(who or {}))
    subprocess.run(["git", "-C", str(folder), "-c", "core.autocrlf=false", *args], env=env, input=text,
                   capture_output=True, check=True)


def person(text, role):
    name, email = IDENTITY.fullmatch(text).groups()
    return {f"GIT_{role}_NAME": name, f"GIT_{role}_EMAIL": email}


def commit(case, folder):
    """The case's commit, and its tag, in a new repository at folder; the terms file's path beside it, or None."""
    folder = Path(folder)
    files = [(entry["path"].reveal(), entry["data"].reveal()) for entry in case["files"]]
    for n, (path, _) in enumerate(files):
        if not safe(path):
            raise Invalid(f"{case['id']}: files[{n}].path")
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "--template=", "-b", "main")
    if IDENTITIES not in {path for path, _ in files}:
        files.append((IDENTITIES, (DEFAULT_IDENTITY + "\n").encode()))
    for path, data in files:
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(data)
    named = {key: DEFAULT_IDENTITY if case[key] is None else case[key].reveal() for key in ("author", "committer")}
    who = {**person(named["author"], "AUTHOR"), **person(named["committer"], "COMMITTER")}
    message = DEFAULT_MESSAGE if case["message"] is None else case["message"].reveal()
    git(folder, "add", "--all")
    git(folder, "commit", "-q", "--cleanup=verbatim", "-F", "-", who=who, text=message.encode())
    if case["tag"] is not None:
        tag = {key: value.reveal() for key, value in case["tag"].items()}
        git(folder, "tag", "-a", tag["name"], "--cleanup=verbatim", "-F", "-", who=person(tag["tagger"], "COMMITTER"),
            text=tag["message"].encode())
    if case["terms"] is None:
        return None
    terms = folder.with_name(folder.name + ".terms")
    terms.write_bytes(case["terms"].reveal().encode())
    return terms
