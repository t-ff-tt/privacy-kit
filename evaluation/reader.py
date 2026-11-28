"""The blind reserve's reader (P1b; PLAN.md, 4.1; the interface in docs/method/briefs/reserve.md, lines 52 to 84).

load() runs a generator of the reserve's interface in a child process, whose output is never printed,
checks each case against that interface and turns it into the planted set's form: every value in a
masked value, every file named by its index. outcome() picks the context word's branch; same()
compares two outcomes by their pairs of place, file, line and type (PLAN.md, 4.4, its note for P9);
build() makes a case's repository by Git's plumbing, with no filter, so that no exclude and no attribute applies, and reads
back what Git recorded, refused otherwise by its field (decision 82); commit() makes its commit and its tag the same way, from
either set, with none of the caller's Git configuration. An identity is split by its shape alone, the last " <" and the final
">", judging no character: Git's read-back decides (decision 85, (2)). Nothing here reads the blind reserve until P9.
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
            try:
                built = plain(reserve.build(case_id))
            except Exception as error:  # one case's build: its id and its class, never its message (decision 84, its note)
                handle.write(json.dumps({"id": case_id, "error": type(error).__name__}) + "\\n")
                continue
            handle.write(json.dumps({"id": case_id, "case": built}) + "\\n")
    except BaseException as error:
        handle.write(json.dumps({"error": type(error).__name__}) + "\\n")
        sys.exit(1)
"""


class ReaderError(Exception):
    """The generator could not be read: how it failed, never its message."""


class Invalid(Exception):
    """A case that breaks the interface, with the field, never the value."""


class NotFaithful(Exception):
    """Git recorded a case otherwise than it came: the field, never the value (decision 82)."""


class BuildError(Exception):
    """A case's build failed: its step, never the value (decision 84)."""


def unbytes(item):
    return base64.b64decode(item["__bytes__"]) if set(item) == {"__bytes__"} else item


def load(folder, wrapper=()):
    """The generator's seed and its cases, checked and in the planted set's form; a case that breaks the interface, its id
    included, or whose build raised, is {"id", "not_measured": its class}, and the read goes on (decision 84, (2)). A generator
    that does not run, or writes nothing, stops the read."""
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
        if not lines or "seed" not in json.loads(lines[0]):
            raise ReaderError("the generator wrote nothing")
        seed, cases, seen = json.loads(lines[0])["seed"], [], set()
        for line in lines[1:]:
            item = json.loads(line, object_hook=unbytes)
            case_id = item["id"] if isinstance(item.get("id"), str) else None
            if case_id is None or case_id in seen:
                cases.append({"id": case_id, "not_measured": "interface: id"})
                continue
            seen.add(case_id)
            if "error" in item:
                cases.append({"id": case_id, "not_measured": f"generator: {item['error']}"})
                continue
            try:
                validate(case_id, item["case"])
            except Invalid as error:
                cases.append({"id": case_id, "not_measured": f"interface: {str(error).split(': ', 1)[-1]}"})
                continue
            cases.append(normalize(item["case"]))
    return seed, cases


def safe(path):
    """A path that stays inside the repository and out of its .git folder."""
    parts = path.split("/")
    return "" not in parts and ".." not in parts and all(part.casefold() != ".git" for part in parts)


def split(text):
    """An identity's name and e-mail, by its shape alone: the last " <" and the final ">" (decision 85, (2)); or None."""
    at = text.rfind(" <") if isinstance(text, str) else -1
    return (text[:at], text[at + 2:-1]) if at >= 1 and text.endswith(">") else None


def identity(text):
    return split(text) is not None


def finding_holds(finding, paths):
    if not (isinstance(finding, dict) and set(finding) == {"types", "place", "path", "line"}):
        return False
    types, place, path, line = (finding[key] for key in ("types", "place", "path", "line"))
    return (isinstance(types, list) and len(types) > 0 and all(isinstance(kind, str) and kind in TYPES for kind in types)
            and types == sorted(set(types)) and isinstance(place, str) and place in LINED | UNLINED
            and (path in paths if place in FILED else path is None)
            and (type(line) is int and line >= 1 if place in LINED else line is None))


def validate(case_id, raw):
    """The brief's interface, key by key; Invalid names the field that breaks it."""
    def check(holds, where):
        if not holds:
            raise Invalid(f"{case_id}: {where}")
    check(isinstance(raw, dict) and set(raw) == KEYS, "its keys are not the interface's")
    check(raw["id"] == case_id, "its id is not its own")
    check(isinstance(raw["rule"], str) and raw["rule"] in RULES, "rule")  # its type before a set holds it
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
    """One Git command in a case's repository, none of the caller's configuration, Git's own recomposition of names off: its
    standard output."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE, **(who or {}))
    return subprocess.run(["git", "-C", str(folder), "-c", "core.autocrlf=false", "-c", "core.precomposeunicode=false", *args],
                          env=env, input=text, capture_output=True, check=True).stdout


def encoded(text, field):
    """A case's text as bytes, by one rule, the paths': UTF-8, a byte that was not UTF-8 kept as it came; else the build's
    error of that field."""
    try:
        return text.encode("utf-8", "surrogateescape")
    except UnicodeEncodeError:
        raise BuildError(field) from None


def person(text, role, field=None):
    """An identity as Git's environment gives it, split by its shape; a text that cannot reach Git is the build's error."""
    parts = split(text)
    if parts is None or any("\0" in part for part in parts):
        raise BuildError(field or role.lower())
    for part in parts:
        encoded(part, field or role.lower())
    name, email = parts
    return {f"GIT_{role}_NAME": name, f"GIT_{role}_EMAIL": email}


def undated(ident):
    """An identity Git gives with its date and zone, cut by their position after its last ">"."""
    text = ident.decode("utf-8", "surrogateescape").rstrip("\n")
    return text[:text.rindex(">") + 1] if ">" in text else text


def compare(wanted, got):
    """The first field where what Git recorded differs from the case, as NotFaithful: its name, never a value (decision 82)."""
    if sorted(wanted["paths"]) != sorted(got["paths"]):
        raise NotFaithful("paths")
    for n, path in enumerate(wanted["paths"]):
        if wanted["files"][path] != got["files"].get(path):
            raise NotFaithful(f"bytes of file {n}")
    for field in ("author", "committer", "message", "tag name", "tagger", "tag message"):
        if field in wanted and wanted[field] != got.get(field):
            raise NotFaithful(field)


def build(case, folder):
    """A case's repository at folder, by Git's plumbing with no filter (decision 82): each file's blob by hash-object, the
    index by update-index, so that no exclude and no attribute applies; its index and its identities read back and compared
    with the case. Gives the identities' environment and the wanted record; any failure is BuildError, by its step."""
    folder = Path(folder)
    files = [(entry["path"].reveal(), entry["data"].reveal()) for entry in case["files"]]
    for n, (path, _) in enumerate(files):
        if not safe(path):
            raise Invalid(f"{case.get('id', '?')}: files[{n}].path")
    if IDENTITIES not in {path for path, _ in files}:
        files.append((IDENTITIES, (DEFAULT_IDENTITY + "\n").encode()))
    raws = [encoded(path, "path") for path, _ in files]
    named = {key: DEFAULT_IDENTITY if case[key] is None else case[key].reveal() for key in ("author", "committer")}
    who = {**person(named["author"], "AUTHOR", "author"), **person(named["committer"], "COMMITTER", "committer")}
    step = "init"
    try:
        folder.mkdir(parents=True)
        git(folder, "init", "-q", "--template=", "-b", "main")
        for raw, (_, data) in zip(raws, files):
            step = "file"
            blob = git(folder, "hash-object", "-w", "--no-filters", "--stdin", text=data).strip()
            step = "index"
            git(folder, "update-index", "--add", "--cacheinfo", b"100644," + blob + b"," + raw)
        step = "read-back"
        got = {"paths": [], "files": {}}
        for entry in filter(None, git(folder, "ls-files", "-s", "-z").split(b"\0")):
            meta, raw = entry.split(b"\t", 1)
            path = raw.decode("utf-8", "surrogateescape")
            got["paths"].append(path)
            got["files"][path] = git(folder, "cat-file", "blob", meta.split()[1].decode())
        got["author"] = undated(git(folder, "var", "GIT_AUTHOR_IDENT", who=who))
        got["committer"] = undated(git(folder, "var", "GIT_COMMITTER_IDENT", who=who))
    except (NotFaithful, BuildError, Invalid):
        raise
    except Exception:
        raise BuildError(step) from None
    wanted = {"paths": [path for path, _ in files], "files": dict(files), **named}
    compare(wanted, got)
    return who, wanted


def headers(data):
    """A commit's or a tag's object: its header lines by their key, and its message's bytes."""
    head, _, message = data.partition(b"\n\n")
    return {line.split(b" ", 1)[0].decode(): line.split(b" ", 1)[1] for line in head.split(b"\n") if b" " in line}, message


def commit(case, folder):
    """The case's commit, and its tag, in a new repository at folder, by build(), then `git commit-tree` and the tag with Git's
    verbatim cleanup; the objects read back and compared with the case (decision 82); the terms file's path beside it, or
    None."""
    folder = Path(folder)
    who, wanted = build(case, folder)
    message = encoded(DEFAULT_MESSAGE if case["message"] is None else case["message"].reveal(), "message")
    tag = None if case["tag"] is None else {key: value.reveal() for key, value in case["tag"].items()}
    tagger = None if tag is None else person(tag["tagger"], "COMMITTER", "tagger")
    tag_message = None if tag is None else encoded(tag["message"], "tag message")
    step = "commit"
    try:
        tree = git(folder, "write-tree").strip().decode()
        made = git(folder, "commit-tree", tree, "-F", "-", who=who, text=message).strip().decode()
        git(folder, "update-ref", "refs/heads/main", made)
        if tag is not None:
            step = "tag"
            git(folder, "tag", "-a", tag["name"], "--cleanup=verbatim", "-F", "-", who=tagger, text=tag_message)
        step = "read-back"
        fields, got_message = headers(git(folder, "cat-file", "commit", "HEAD"))
        got = {**wanted, "author": undated(fields["author"]), "committer": undated(fields["committer"]), "message": got_message}
        if tag is not None:
            names = [line.decode("utf-8", "surrogateescape") for line in
                     git(folder, "for-each-ref", "--format=%(refname)", "refs/tags").split(b"\n") if line]
            fields, got_tag_message = headers(git(folder, "cat-file", "tag", names[0]) if names else b"")
            got.update({"tag name": names[0][len("refs/tags/"):] if len(names) == 1 and fields.get("tag", b"").decode(
                "utf-8", "surrogateescape") == names[0][len("refs/tags/"):] else None,
                "tagger": undated(fields.get("tagger", b"")), "tag message": got_tag_message})
    except (NotFaithful, BuildError, Invalid):
        raise
    except Exception:
        raise BuildError(step) from None
    expected = {**wanted, "message": message}
    if tag is not None:
        expected.update({"tag name": tag["name"], "tagger": tag["tagger"], "tag message": tag_message})
    compare(expected, got)
    if case["terms"] is None:
        return None
    terms = folder.with_name(folder.name + ".terms")
    terms.write_bytes(encoded(case["terms"].reveal(), "terms"))
    return terms
