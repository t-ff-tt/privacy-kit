"""What the next commit holds, read from the index, never from the working folder (PLAN.md, 2.6).

The paths come as Git's raw bytes (`-z`), relative to the repository's root, decoded with
`surrogateescape`; the contents come by each entry's blob id, never by path.
"""
import os
import subprocess

SUBMODULE, LINK = "160000", "120000"


class NotARepository(Exception):
    pass


def git(root, *args, data=None):
    return subprocess.run(["git", "-C", root, *args], input=data, capture_output=True, check=True).stdout


def toplevel():
    done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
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
    """A file's bytes as the index holds it, or None when the index has no such file."""
    done = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f":{path}"], capture_output=True)
    return blob(root, done.stdout.strip().decode()) if done.returncode == 0 else None
