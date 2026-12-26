"""What the next commit holds, read from the index, never from the working folder (PLAN.md, 2.6).

The paths come as Git's raw bytes (`-z`), relative to the repository's root, decoded with
`surrogateescape`; the contents come by each entry's blob id, never by path. From P7, the history too: the commits a set of
objects reaches, each commit's (path, blob) pairs against its first parent, the objects' bytes, every ref, and what a remote's
refs name now; each read by one Git command over every object, but for a content too big to be read with the others, which is asked
for by itself (`blob`), only when a whole-file exception names its path or its own sha256 is said.

From decision 79, `run` is the one way the kit runs Git, and the local reading commands read the objects as they are: of
Git's own variables their environment holds an allowlist, what Git gives a hook about the commit being made among it,
with the replacements off; the trailers are read outside any repository with no configuration at all, but a message's own
comment character (P13a, E); `ls-remote` keeps the environment it inherits, for the credentials; and Git's output is cut at
the line feed alone, by `lines_of`.
"""
import atexit
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time

SUBMODULE, LINK = "160000", "120000"
SYSTEM = ("PATH", "HOME", "TMPDIR", "USER", "LOGNAME", "LANG", "LC_ALL", "LC_CTYPE")
LOCATE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
          "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM",
          "XDG_CONFIG_HOME")  # where the repository, its objects and its configuration are (decision 79, its note of 21:04)
COMMIT = ("GIT_INDEX_FILE", "GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_AUTHOR_DATE", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL",
          "GIT_COMMITTER_DATE")  # what Git gives a hook about the commit being made: `git commit -a`, `--author`
FOLDER: list[str] = []  # the trailers' folder, in no repository, made once a process
KEPT = [False]  # whether COMMIT is kept: the commit and message modes', set by the kit's entry (decision 79, its note of 20:02)
QUIET, WHOLE = 2, 60  # seconds that a remote is waited for: before the wait is said, and in all (P13a, A)
PROC, PGREP = "/proc", "/usr/bin/pgrep"  # who started whom: Linux's own table, with no program to run, and macOS's program, which a sandbox lets run, and not `ps`


class NotARepository(Exception):
    """Git gives no working tree here, whatever the reason: `git status` says it, and the kit does not guess."""


class Conflicted(Exception):
    """A file of the kit's that the index holds in conflict, with no version of its own to read: its name (decision 174)."""


class GitError(Exception):
    """A Git command that failed: its subcommand, never its output, which may hold a path (PLAN.md, 3)."""


class GitMissing(Exception):
    """No `git` to run."""


class Rewritten(Exception):
    """A push's destination that Git's configuration would rewrite for `ls-remote` (decision 79)."""


class Silent(Exception):
    """A remote that did not answer within WHOLE seconds (P13a, A)."""


def environment(parent, commit=False):
    """The local reading commands' environment (decision 79): an allowlist of the parent's, with the replacements off, so that
    neither the repository's replace refs nor a push's own `git -c`, nor a grafts file named by the environment, bends what
    Git shows away from the objects a push sends; the commit's own variables only in the modes of a commit being made
    (`commit`), so that an inherited index never gives the history modes another index's lists. No reading opens a connection
    (`GIT_NO_LAZY_FETCH`, of Git 2.45): what a partial clone lacks is brought by `checked` and `git` (P13a, B)."""
    kept = SYSTEM + LOCATE + (COMMIT if commit else ())  # what locates enters; what changes what is read stays out
    return {**{key: parent[key] for key in kept if key in parent}, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1"}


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


def run(args, data=None, inherit=False, trailers=False, waiting=None, thrown=False):
    """Git, the one way the kit runs it (decision 79): a local reading command in its allowlisted environment; the trailers
    outside any repository; `inherit`, the environment as it is. With `waiting`, for a remote asked (P13a, A): called once the
    remote has kept quiet for QUIET seconds; past WHOLE of them, Git and all it runs, an ssh among it, are ended, and Silent is
    raised. They stay in the terminal's own group, or an ssh could no longer ask for a password there. `thrown`, an answer nobody reads."""
    env, folder = outside(os.environ) if trailers else (dict(os.environ) if inherit else environment(os.environ, KEPT[0]), None)
    try:
        if waiting is None:
            return subprocess.run(["git", *args], input=data, stdout=subprocess.DEVNULL if thrown else subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=folder)
        child = subprocess.Popen(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=folder)
    except FileNotFoundError:
        raise GitMissing from None
    with child:
        try:
            for seconds, then in ((QUIET, waiting), (WHOLE - QUIET, None)):
                try:
                    out, _ = child.communicate(timeout=seconds)
                    return subprocess.CompletedProcess(args, child.returncode, out)
                except subprocess.TimeoutExpired:
                    if then:
                        then()
            raise Silent
        finally:
            if child.returncode is None:  # it leaves with no answer, whatever the reason: the `with` would wait for the remote with no limit
                tree = [child.pid]
                for one in tree:  # and all that each one started, since no Git but 2.54 ends its ssh with it
                    below = started(one)
                    if below is None:
                        try:
                            below = subprocess.run([PGREP, "-P", str(one)], capture_output=True).stdout.split()
                        except OSError:  # neither: Git alone is ended, and the wait with it
                            below = []
                    tree += map(int, below)
                end(tree)


def end(tree):
    """These processes, ended: asked to, so that what waits for a password gives the terminal its echo back, and made to half a second later."""
    for sign, after in ((signal.SIGTERM, 0.5), (signal.SIGKILL, 0)):
        for pid in tree:
            try:
                os.kill(pid, sign)
            except OSError:  # it has ended already
                pass
        time.sleep(after)


def started(pid):
    """The processes that this one started, by /proc, or None where there is none."""
    try:
        numbers = [name for name in os.listdir(PROC) if name.isdigit()]
    except OSError:
        return None
    found = []
    for number in numbers:
        try:
            with open(os.path.join(PROC, number, "stat"), "rb") as handle:
                parent = handle.read().rpartition(b")")[2].split()[1]  # after its state, and that after its name, which may hold anything
        except OSError:  # it has ended already
            continue
        found += [int(number)] if int(parent) == pid else []
    return found


def git(root, *args, data=None, inherit=False):
    done = run(["-C", root, *args], data, inherit)
    if done.returncode and not inherit and partial(root):  # it may be a tree or a file left at the remote: Git fetches it in the environment as it is, that answer thrown away
        run(["-C", root, *args], data, inherit=True)
        done = run(["-C", root, *args], data)
    if done.returncode:
        raise GitError(args[0])
    return done.stdout


def lines_of(out):
    """Git's output cut at the line feed alone (decision 79), never at the other line ends a ref's name may hold; the empty
    piece after the last line feed left out."""
    pieces = out.split(b"\n")
    return pieces[:-1] if pieces[-1] == b"" else pieces


def toplevel(inherit=False):
    done = run(["rev-parse", "--show-toplevel"], inherit=inherit)
    if done.returncode:
        raise NotARepository
    return os.fsdecode(done.stdout.rstrip(b"\n"))


def staged(root):
    """Each added, copied, modified or retyped entry, a rename read whole: (path, mode, blob id); and each one in conflict, whose id is all
    zeros, so that it goes to review and never unsaid."""
    raw = git(root, "diff", "--cached", "--raw", "-z", "--no-abbrev", "--no-renames", "--ignore-submodules=none", "--diff-filter=ACMTU").split(b"\0")
    entries = []
    for meta, path in zip(raw[0::2], raw[1::2]):
        _, mode, _, oid, _ = meta.decode().split(" ")
        entries.append((os.fsdecode(path), mode, oid))
    return entries


def sizes(root, oids):
    """Each blob's size, or None when it is not a blob of this repository; one that a partial clone's remote did not give is a
    Git error, said once, and not each content's own (P13a, B)."""
    found = checked(root, oids)
    if any(line.endswith(b" missing") for line in found) and partial(root):
        raise GitError("pack-objects")
    return [int(parts[2]) if len(parts) == 3 and parts[1] == b"blob" else None for parts in map(bytes.split, found)]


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
    """A file's bytes as the index holds it, or None when the index has no such file; one in conflict there is Conflicted, never missing
    (decision 174); a Git that fails otherwise raises."""
    done = run(["-C", root, "rev-parse", "--verify", "-q", f":{path}"])
    if done.returncode not in (0, 1):
        raise GitError("rev-parse")
    if done.returncode and git(root, "ls-files", "--unmerged", "--", path):
        raise Conflicted(path)
    return blob(root, done.stdout.strip().decode()) if done.returncode == 0 else None


def identity(root, who):
    """The author's or the committer's identity as Git records it (`git var`), its date dropped: in the environment Git has,
    whole, a commit's own `git -c` included, since Git gives a pre-commit hook the author and not the committer (decision 79,
    its note of 21:04)."""
    return git(root, "var", f"GIT_{who.upper()}_IDENT", inherit=True).decode("utf-8", "surrogateescape").rstrip("\n")


SIGNS = "#;@!$%^&|:"  # what Git picks the comment character from, for `auto`: the first that starts no line of the message


def comments(root, message):
    """The comment characters of the message being made, each as the settings that `git -c` takes: the repository's own, both
    names of the one option in the order Git reads them, a commit's own `git -c` included; for `auto`, each sign that Git picks
    from and that starts a line now, since Git keeps its choice nowhere. None set, none (P13a, E)."""
    done = run(["-C", root, "config", "-z", "--get-regexp", r"^core\.comment(char|string)$"], inherit=True)
    if done.returncode not in (0, 1):
        raise GitError("config")
    found = [os.fsdecode(item).replace("\n", "=", 1) for item in done.stdout.split(b"\0") if item]
    if found and found[-1].lower().endswith("=auto"):
        return [["-c", f"core.commentChar={sign}"] for sign in SIGNS if f"\n{sign}" in message]
    return [[part for setting in found for part in ("-c", setting)]] if found else []


def parsed_trailers(root, message, comment=()):
    """The message's trailers, as Git reads a commit's message (`git log` reads past a line of three hyphens, so
    `--no-divider`; decision 66, its note): one `Key: value` a line, split at the line feed alone, as Git splits them; with no
    configuration but `comment`, one of `comments`."""
    done = run([*comment, "interpret-trailers", "--parse", "--no-divider"], message.encode("utf-8", "surrogateescape"), trailers=True)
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


def partial(root):
    """Whether this clone left objects at a remote (`git clone --filter`)."""
    return run(["-C", root, "config", "--get-regexp", r"^(extensions\.partialclone|remote\..*\.promisor)$"]).returncode == 0


def checked(root, oids):
    """Git's line on each object, by `git cat-file --batch-check`. What a partial clone lacks of them is brought first, in one
    connection, by the fetch that `git pack-objects` makes of what it is given to pack, in the environment as it is, as
    `ls-remote`; its output is thrown away (P13a, B). That asks a remote for the whole list: when two remotes hold a part each,
    what is still missing is asked for one by one, each remote in turn."""
    found = lines_of(git(root, "cat-file", "--batch-check", data=lines(oids)))
    lacking = [oid for oid, line in zip(oids, found) if line.endswith(b" missing")]
    if lacking and partial(root):
        for command in (["pack-objects", "-q", "--stdout", "--window=0"], ["cat-file", "--batch-check"]):
            run(["-C", root, *command], lines(lacking), inherit=True, thrown=True)
            found = lines_of(git(root, "cat-file", "--batch-check", data=lines(oids)))
            lacking = [oid for oid, line in zip(oids, found) if line.endswith(b" missing")]
            if not lacking:
                break
    return found


def present(root, oids):
    """The objects among these that this repository has, or that its partial clone's remote gives; the others are left out, never
    an error (decision 76)."""
    return [oid for oid, parts in zip(oids, map(bytes.split, checked(root, oids) if oids else [])) if len(parts) == 3]


def here(root, oids):
    """The objects among these that this clone holds now, with nothing fetched. A Git before 2.45, which cannot be told not to
    fetch, is not asked in a partial clone, where it would open a connection for each: none is known to be here (P13a, B)."""
    option = ["--no-lazy-fetch"] if oids and partial(root) else []
    found = lines_of(run([*option, "-C", root, "cat-file", "--batch-check"], lines(oids)).stdout) if oids else []
    return [oid for oid, parts in zip(oids, map(bytes.split, found)) if len(parts) == 3]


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


def tracked(root, remote):
    """A remote's branches as this clone last saw them, {their names: their objects}, by its remote-tracking refs: never what a
    push leaves out (decision 76), only whether a `git fetch` would have shortened its reading (P13a, C)."""
    prefix, found = f"refs/remotes/{remote}/", {}
    for line in lines_of(git(root, "for-each-ref", "--format=%(objectname) %(refname)", prefix)):
        oid, _, name = os.fsdecode(line).partition(" ")
        found[name[len(prefix):]] = oid
    return found


def remote_objects(root, destination, waiting):
    """What the push's destination's refs name now, each (the object, the ref), by `git ls-remote` (decisions 76, 79 and 169), with
    the environment it inherits, for the credentials: the destination as Git gives it to the hook, after its own rewriting, which
    `ls-remote` must not rewrite again (`--get-url`), or Rewritten; a failure is a Git error that names `ls-remote` alone, never
    the destination. `waiting` is `run`'s."""
    if git(root, "ls-remote", "--get-url", "--", destination, inherit=True).rstrip(b"\n") != os.fsencode(destination):
        raise Rewritten
    done = run(["-C", root, "ls-remote", "--", destination], inherit=True, waiting=waiting)
    if done.returncode:
        raise GitError("ls-remote")
    pairs = [line.decode("utf-8", "surrogateescape").partition("\t") for line in lines_of(done.stdout)]
    return [(oid, name) for oid, _, name in pairs if OBJECT.fullmatch(oid)]
