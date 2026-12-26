"""The tests' repositories with an identities list (decision 67, the owner's first precision; the expectation of P6, L): one
place that writes `.privacy-kit/identities` with the tests' own identity, of a reserved domain, and commits it with no hook,
so that the commit and message modes, which read the list from the index, find it, and a case's staged files stay its own."""
import hashlib
import os
import subprocess

NAME, EMAIL = "Kit Test", "kit@example.com"
IDENTITY = f"{NAME} <{EMAIL}>"
ENVIRONMENT = {"GIT_AUTHOR_NAME": NAME, "GIT_AUTHOR_EMAIL": EMAIL, "GIT_COMMITTER_NAME": NAME, "GIT_COMMITTER_EMAIL": EMAIL}
FILE = ".privacy-kit/identities"


def git(folder, *args, data=None, env=None):
    """Git in a test's repository, with no hook and no signing, as the tests' identity unless `env` says otherwise; its
    standard output's bytes (P7)."""
    return subprocess.run(["git", "-C", str(folder), "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false",
                           "-c", "core.hooksPath=/dev/null", *args], input=data, env={**os.environ, **ENVIRONMENT, **(env or {})},
                          capture_output=True, check=True).stdout


def write(folder, files):
    """Each file of `files` ({path: text or bytes, or None to remove it}) written and staged."""
    for path, data in files.items():
        if data is None:
            git(folder, "rm", "-q", "--", path)
            continue
        target = folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data if isinstance(data, bytes) else data.encode())
        git(folder, "add", "--", path)


def made(folder, files=None, identities=(IDENTITY,)):
    """A new repository at `folder`, whose first commit holds the identities list and these files; that commit's id (P7)."""
    folder.mkdir(parents=True, exist_ok=True)
    git(folder, "-c", "init.defaultBranch=main", "init", "-q")
    write(folder, {FILE: "".join(f"{line}\n" for line in identities), **(files or {})})
    git(folder, "commit", "-q", "-m", "the first commit")
    return head(folder)


def committed(folder, files, message="A commit\n", env=None):
    """These files written and staged, then committed with this message; the commit's id (P7)."""
    write(folder, files)
    git(folder, "commit", "-q", "--allow-empty", "--cleanup=verbatim", "-F", "-", data=message.encode(), env=env)
    return head(folder)


def head(folder, rev="HEAD"):
    return git(folder, "rev-parse", rev).decode().strip()


def listed(folder, *identities):
    """Writes the identities list (the tests' identity, unless others are given) and commits it, hooks off."""
    path = folder / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in identities or (IDENTITY,)))
    for args in (("add", "--", FILE), ("commit", "-q", "--no-verify", "-m", "the identities list")):
        subprocess.run(["git", "-C", str(folder), "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       env={**os.environ, **ENVIRONMENT}, capture_output=True, check=True)
    return path


def takes(shown, data):
    """The line that says what a file in review asks of its whole-file exception, after the summary (P13b)."""
    return f"kit: {shown}: its whole-file exception's sha256: {hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()}"
