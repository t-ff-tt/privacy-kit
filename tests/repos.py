"""The tests' repositories with an identities list (decision 67, the owner's first precision; the expectation of P6, L): one
place that writes `.privacy-kit/identities` with the tests' own identity, of a reserved domain, and commits it with no hook,
so that the commit and message modes, which read the list from the index, find it, and a case's staged files stay its own."""
import os
import subprocess

NAME, EMAIL = "Kit Test", "kit@example.com"
IDENTITY = f"{NAME} <{EMAIL}>"
ENVIRONMENT = {"GIT_AUTHOR_NAME": NAME, "GIT_AUTHOR_EMAIL": EMAIL, "GIT_COMMITTER_NAME": NAME, "GIT_COMMITTER_EMAIL": EMAIL}
FILE = ".privacy-kit/identities"


def listed(folder, *identities):
    """Writes the identities list (the tests' identity, unless others are given) and commits it, hooks off."""
    path = folder / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in identities or (IDENTITY,)))
    for args in (("add", "--", FILE), ("commit", "-q", "--no-verify", "-m", "the identities list")):
        subprocess.run(["git", "-C", str(folder), "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       env={**os.environ, **ENVIRONMENT}, capture_output=True, check=True)
    return path
