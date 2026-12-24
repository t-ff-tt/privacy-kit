"""What the next commit holds, read from the index, never from the working folder (PLAN.md, 2.6).

The paths come as Git's raw bytes (`-z`), relative to the repository's root, decoded with
`surrogateescape`; the contents come by each entry's blob id, never by path. From P7, the history too: the commits a set of
objects reaches, each commit's (path, blob) pairs against its first parent, the objects' bytes, every ref, and what a remote's
refs name now; each read by one Git command over every object, never one command per object.

From decision 79, `run` is the one way the kit runs Git, and the local reading commands read the objects as they are: their
environment is an allowlist, the system's own variables and, of Git's, only what Git gives a hook about the commit being made,
with the replacements off; the trailers are read outside any repository with no configuration at all; `ls-remote` alone keeps
the environment it inherits, for the credentials; and Git's output is cut at the line feed alone, by `lines_of`.
"""
import atexit
import os
import re
import shutil
import subprocess
import tempfile

SUBMODULE, LINK = "160000", "120000"
SYSTEM = ("PATH", "HOME", "TMPDIR", "USER", "LOGNAME", "LANG", "LC_ALL", "LC_CTYPE")
LOCATE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
          "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM",
          "XDG_CONFIG_HOME")  # where the repository, its objects and its configuration are (decision 79, its note of 21:04)
COMMIT = ("GIT_INDEX_FILE", "GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_AUTHOR_DATE", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL",
          "GIT_COMMITTER_DATE")  # what Git gives a hook about the commit being made: `git commit -a`, `--author`
FOLDER: list[str] = []  # the trailers' folder, in no repository, made once a process
KEPT = [False]  # whether COMMIT is kept: the commit and message modes', set by the kit's entry (decision 79, its note of 20:02)


class NotARepository(Exception):
    pass


class GitError(Exception):
    """A Git command that failed: its subcommand, never its output, which may hold a path (PLAN.md, 3)."""


class GitMissing(Exception):
    """No `git` to run."""


class Rewritten(Exception):
    """A push's destination that Git's configuration would rewrite for `ls-remote` (decision 79)."""


def environment(parent, commit=False):
    """The local reading commands' environment (decision 79): an allowlist of the parent's, with the replacements off, so that
    neither the repository's replace refs nor a push's own `git -c`, nor a grafts file named by the environment, bends what
    Git shows away from the objects a push sends; the commit's own variables only in the modes of a commit being made
    (`commit`), so that an inherited index never gives the history modes another index's lists."""
    kept = SYSTEM + LOCATE + (COMMIT if commit else ())  # what locates enters; what changes what is read stays out
    return {**{key: parent[key] for key in kept if key in parent}, "GIT_NO_REPLACE_OBJECTS": "1"}


def outside(parent):
    """The trailers' environment and folder (decision 79; decision 69, its note): the system's own variables, the global and
    the system's configuration off, and a folder of its own in no repository, so that no configuration, a push's own
    `git -c` included, hides or renames a trailer."""
    if not FOLDER:
        FOLDER.append(tempfile.mkdtemp(prefix="privacy-kit-"))
        atexit.register(shutil.rmtree, FOLDER[0], True)
    env = {key: parent[key] for key in SYSTEM if key in parent}
    return {**env, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CEILING_DIRECTORIES": os.path.dirname(FOLDER[0])}, FOLDER[0]


def run(args, data=None, inherit=False, trailers=False):
    """Git, the one way the kit runs it (decision 79): a local reading command in its allowlisted environment; the trailers
    outside any repository; `inherit`, for `ls-remote` alone, the environment as it is."""
    env, folder = outside(os.environ) if trailers else (dict(os.environ) if inherit else environment(os.environ, KEPT[0]), None)
    try:
        return subprocess.run(["git", *args], input=data, capture_output=True, env=env, cwd=folder)
    except FileNotFoundError:
        raise GitMissing from None


def git(root, *args, data=None, inherit=False):
    done = run(["-C", root, *args], data, inherit)
    if done.returncode:
        raise GitError(args[0])
    return done.stdout


def lines_of(out):
    """Git's output cut at the line feed alone (decision 79), never at the other line ends a ref's name may hold; the empty
    piece after the last line feed left out."""
    pieces = out.split(b"\n")
    return pieces[:-1] if pieces[-1] == b"" else pieces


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
    lines = lines_of(git(root, "cat-file", "--batch-check", data="".join(f"{oid}\n" for oid in oids).encode()))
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
    """The author's or the committer's identity as Git records it (`git var`), its date dropped: in the environment Git has,
    whole, a commit's own `git -c` included, since Git gives a pre-commit hook the author and not the committer (decision 79,
    its note of 21:04)."""
    return git(root, "var", f"GIT_{who.upper()}_IDENT", inherit=True).decode("utf-8", "surrogateescape").rstrip("\n")


def parsed_trailers(root, message):
    """The message's trailers, as Git reads a commit's message (`git log` reads past a line of three hyphens, so
    `--no-divider`; decision 66, its note): one `Key: value` a line, split at the line feed alone, as Git splits them."""
    done = run(["interpret-trailers", "--parse", "--no-divider"], message.encode("utf-8", "surrogateescape"), trailers=True)
    if done.returncode:
        raise GitError("interpret-trailers")
    return [line.decode("utf-8", "surrogateescape") for line in lines_of(done.stdout)]


# P7: the history's reading, for the push and the whole-repository modes (PLAN.md, 2.6; the expectation of P7, A)

OBJECT = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


def zero(oid):
    """Git's all-zeros object: a ref that does not exist on that side."""
    return set(oid) == {"0"}


def shallow(root):
    return git(root, "rev-parse", "--is-shallow-repository").strip() == b"true"


def grafted(root):
    """Whether the repository holds a grafts file, which bends Git's walk away from the history a push sends (decision 79)."""
    path = git(root, "rev-parse", "--git-path", "info/grafts").rstrip(b"\n")
    return os.path.exists(os.path.join(root, os.fsdecode(path)))


def kinds(root, oids):
    """Each object's type; a missing one is a Git error, since the push names it (cat-file)."""
    if not oids:
        return {}
    found = {}
    for oid, parts in zip(oids, map(bytes.split, lines_of(git(root, "cat-file", "--batch-check", data=lines(oids))))):
        if len(parts) != 3:
            raise GitError("cat-file")
        found[oid] = parts[1].decode()
    return found


def present(root, oids):
    """The objects among these that this repository has; the others are left out, never an error (decision 76)."""
    checked = lines_of(git(root, "cat-file", "--batch-check", data=lines(oids))) if oids else []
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
              "--ignore-submodules=none", "--diff-filter=ACMT", data=lines(walked)).split(b"\0")  # every gitlink (decision 79)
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
    found: dict[str, str] = {}
    for line in head.split(b"\n"):
        if line and not line.startswith(b" "):
            key, _, value = line.partition(b" ")
            found.setdefault(key.decode("utf-8", "surrogateescape"), value.decode("utf-8", "surrogateescape"))
    return found, message


def refs(root):
    """Every ref, (its object, the object's type, its full name), and a detached HEAD's commit, with no name."""
    found = []
    for line in lines_of(git(root, "for-each-ref", "--format=%(objectname) %(objecttype) %(refname)")):
        oid, kind, name = line.decode("utf-8", "surrogateescape").split(" ", 2)
        found.append((oid, kind, name))
    if run(["-C", root, "symbolic-ref", "-q", "HEAD"]).returncode == 1:  # detached
        done = run(["-C", root, "rev-parse", "--verify", "-q", "HEAD"])
        if done.returncode == 0:
            found.append((done.stdout.decode().strip(), "commit", None))
    return found


def remote_objects(root, destination):
    """The objects the push's destination's refs name now, by `git ls-remote` (decisions 76 and 79), with the environment it
    inherits, for the credentials: the destination as Git gives it to the hook, after its own rewriting, which `ls-remote`
    must not rewrite again (`--get-url`), or Rewritten; a failure is a Git error that names `ls-remote` alone, never the
    destination."""
    if git(root, "ls-remote", "--get-url", "--", destination, inherit=True).rstrip(b"\n") != os.fsencode(destination):
        raise Rewritten
    return [line.split(b"\t")[0].decode() for line in lines_of(git(root, "ls-remote", "--", destination, inherit=True))
            if b"\t" in line]
