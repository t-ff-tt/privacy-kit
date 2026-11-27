"""What the next commit holds, read from the index, never from the working folder (PLAN.md, 2.6).

The paths come as Git's raw bytes (`-z`), relative to the repository's root, decoded with
`surrogateescape`; the contents come by each entry's blob id, never by path. From P7, the history too: the commits a set of
objects reaches, each commit's (path, blob) pairs against its first parent, the objects' bytes, every ref, and what a remote's
refs name now; each read by one Git command over every object, never one command per object.
"""
import os
import re
import subprocess

SUBMODULE, LINK = "160000", "120000"


class NotARepository(Exception):
    pass


class GitError(Exception):
    """A Git command that failed: its subcommand, never its output, which may hold a path (PLAN.md, 3)."""


class GitMissing(Exception):
    """No `git` to run."""


def run(args, data=None):
    try:
        return subprocess.run(["git", *args], input=data, capture_output=True)
    except FileNotFoundError:
        raise GitMissing from None


def git(root, *args, data=None):
    done = run(["-C", root, *args], data)
    if done.returncode:
        raise GitError(args[0])
    return done.stdout


def toplevel():
    done = run(["rev-parse", "--show-toplevel"])
    if done.returncode:
        raise NotARepository
    return os.fsdecode(done.stdout.rstrip(b"\n"))


def staged(root):
    """Each added, copied, modified or retyped entry, a rename read whole: (path, mode, blob id)."""
    raw = git(root, "diff", "--cached", "--raw", "-z", "--no-abbrev", "--no-renames", "--ignore-submodules=none", "--diff-filter=ACMT").split(b"\0")
    entries = []
    for meta, path in zip(raw[0::2], raw[1::2]):
        _, mode, _, oid, _ = meta.decode().split(" ")
        entries.append((os.fsdecode(path), mode, oid))
    return entries


def sizes(root, oids):
    """Each blob's size, or None when it is not a blob of this repository."""
    lines = git(root, "cat-file", "--batch-check", data="".join(f"{oid}\n" for oid in oids).encode()).splitlines()
    return [int(parts[2]) if len(parts) == 3 and parts[1] == b"blob" else None for parts in map(bytes.split, lines)]


def blobs(root, oids):
    """The blobs' bytes, by their ids."""
    out, at, found = git(root, "cat-file", "--batch", data="".join(f"{oid}\n" for oid in oids).encode()), 0, {}
    for oid in oids:
        end = out.index(b"\n", at)
        size = int(out[at:end].split()[2])
        found[oid] = out[end + 1:end + 1 + size]
        at = end + 2 + size
    return found


def blob(root, oid):
    return git(root, "cat-file", "blob", oid)


def indexed(root, path):
    """A file's bytes as the index holds it, or None when the index has no such file; a Git that fails otherwise raises."""
    done = run(["-C", root, "rev-parse", "--verify", "-q", f":{path}"])
    if done.returncode not in (0, 1):
        raise GitError("rev-parse")
    return blob(root, done.stdout.strip().decode()) if done.returncode == 0 else None


def identity(root, who):
    """The author's or the committer's identity as Git records it (`git var`), its date dropped."""
    return git(root, "var", f"GIT_{who.upper()}_IDENT").decode("utf-8", "surrogateescape").rstrip("\n")


def parsed_trailers(root, message):
    """The message's trailers, as Git reads a commit's message (`git log` reads past a line of three hyphens, so
    `--no-divider`; decision 66, its note): one `Key: value` a line, split at the line feed alone, as Git splits them."""
    out = git(root, "interpret-trailers", "--parse", "--no-divider", data=message.encode("utf-8", "surrogateescape")).decode(
        "utf-8", "surrogateescape")
    return out.split("\n")[:-1] if out.endswith("\n") else out.split("\n") if out else []


# P7: the history's reading, for the push and the whole-repository modes (PLAN.md, 2.6; the expectation of P7, A)

OBJECT = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


def zero(oid):
    """Git's all-zeros object: a ref that does not exist on that side."""
    return set(oid) == {"0"}


def shallow(root):
    return git(root, "rev-parse", "--is-shallow-repository").strip() == b"true"


def kinds(root, oids):
    """Each object's type; a missing one is a Git error, since the push names it (cat-file)."""
    if not oids:
        return {}
    found = {}
    for oid, parts in zip(oids, map(bytes.split, git(root, "cat-file", "--batch-check", data=lines(oids)).splitlines())):
        if len(parts) != 3:
            raise GitError("cat-file")
        found[oid] = parts[1].decode()
    return found


def present(root, oids):
    """The objects among these that this repository has; the others are left out, never an error (decision 76)."""
    checked = git(root, "cat-file", "--batch-check", data=lines(oids)).splitlines() if oids else []
    return [oid for oid, parts in zip(oids, map(bytes.split, checked)) if len(parts) == 3]


def lines(items):
    return "".join(f"{item}\n" for item in items).encode()


def commits(root, include, exclude):
    """The commits the objects of `include` reach and those of `exclude` do not, parents before children."""
    if not include:
        return []
    data = lines(include) + lines(f"^{oid}" for oid in exclude)
    return git(root, "rev-list", "--reverse", "--topo-order", "--stdin", data=data).decode().split()


def count(root, include, exclude):
    if not include:
        return 0
    return int(git(root, "rev-list", "--count", "--stdin", data=lines(include) + lines(f"^{oid}" for oid in exclude)))


def pairs(root, walked):
    """Each commit's entries against its first parent, a root commit's against nothing: (commit, path, mode, blob), in the
    commits' order; the entries it adds, copies, modifies or retypes, a rename read whole under its new name, as the commit
    mode's filter (PLAN.md, 2.6)."""
    if not walked:
        return []
    out = git(root, "diff-tree", "--stdin", "-r", "-z", "--raw", "--no-renames", "--root", "--diff-merges=first-parent",
              "--diff-filter=ACMT", data=lines(walked)).split(b"\0")
    found, commit, at = [], None, 0
    while at < len(out):
        token = out[at]
        if token.startswith(b":"):
            _, mode, _, oid, _ = token[1:].decode().split(" ")
            found.append((commit, os.fsdecode(out[at + 1]), mode, oid))
            at += 2
            continue
        if token:
            commit = token.decode()
        at += 1
    return found


def objects(root, oids):
    """Each object's bytes, by `git cat-file --batch`; a missing one is a Git error (cat-file)."""
    if not oids:
        return {}
    out, at, found = git(root, "cat-file", "--batch", data=lines(oids)), 0, {}
    for oid in oids:
        end = out.index(b"\n", at)
        head = out[at:end].split()
        if len(head) != 3:
            raise GitError("cat-file")
        size = int(head[2])
        found[oid] = out[end + 1:end + 1 + size]
        at = end + 2 + size
    return found


def headers(data):
    """An object's headers, each by its first line (a continuation line skipped), and its message's bytes."""
    head, _, message = data.partition(b"\n\n")
    found = {}
    for line in head.split(b"\n"):
        if line and not line.startswith(b" "):
            key, _, value = line.partition(b" ")
            found.setdefault(key.decode("utf-8", "surrogateescape"), value.decode("utf-8", "surrogateescape"))
    return found, message


def refs(root):
    """Every ref, (its object, the object's type, its full name), and a detached HEAD's commit, with no name."""
    found = []
    for line in git(root, "for-each-ref", "--format=%(objectname) %(objecttype) %(refname)").decode(
            "utf-8", "surrogateescape").splitlines():
        oid, kind, name = line.split(" ", 2)
        found.append((oid, kind, name))
    if run(["-C", root, "symbolic-ref", "-q", "HEAD"]).returncode == 1:  # detached
        done = run(["-C", root, "rev-parse", "--verify", "-q", "HEAD"])
        if done.returncode == 0:
            found.append((done.stdout.decode().strip(), "commit", None))
    return found


def remote_objects(root, remote):
    """The objects the remote's refs name now, by `git ls-remote` (decision 76); a failure is a Git error (ls-remote)."""
    return [line.split(b"\t")[0].decode() for line in git(root, "ls-remote", "--", remote).splitlines() if b"\t" in line]
