"""The trailers of a message being made, whose comment character is the repository's, and those of a signed tag (the expectation of
P13a, E and F; decisions 69 and 79). In each, what Git takes for the trailers is only what the identity check reads: every rule
still searches the whole text.

No key of this machine's signs anything: a signature is its first and last lines, written here, one of each kind that Git knows,
and once a real one, by an SSH key made in the case's own folder.
"""
import random
import subprocess

import pytest

from evaluation import planted
from gits import SINCE_2_45
from privacy_kit import cli
from repos import ENVIRONMENT, IDENTITY, committed, git, head, made
from test_push import blocked, clean, line, push

LISTED = f"Bia Teste <{planted.email(random.Random('P13a:listed'))}>"  # an address that the e-mail rule stops, but in a listed identity's trailer
OUTSIDE = "Zoe Fora <zoe@localhost>"  # and one that no rule says anything of, so that only the identity check can
BEGINS = ["PGP SIGNATURE", "PGP MESSAGE", "SIGNED MESSAGE", "SSH SIGNATURE"]  # the four that Git knows
CUT = "------------------------ >8 ------------------------"
DIFF = "diff --git a/x.txt b/x.txt\n+++ b/x.txt\n+text\n"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A repository whose identities list holds a co-author, and an empty remote beside it."""
    for key, value in {**ENVIRONMENT, "GIT_CONFIG_GLOBAL": str(tmp_path / "global"), "GIT_CONFIG_NOSYSTEM": "1"}.items():
        monkeypatch.setenv(key, value)
    folder = tmp_path / "r"
    made(folder, identities=(IDENTITY, LISTED))
    git(tmp_path, "init", "-q", "--bare", str(tmp_path / "remote.git"))
    monkeypatch.chdir(folder)
    return folder


def said(capsys, text):
    """The message mode on this text: its exit code and its lines."""
    with open("message.txt", "w") as handle:
        handle.write(text)
    code = cli.main(["--no-private-terms", "hook", "commit-msg", "--", "message.txt"])
    return code, capsys.readouterr().out.splitlines()


PASSES, STOPS = (0, ["kit: clean: the message"]), (1, blocked("trailer:3: identity"))


def both(capsys, ending):
    """What the message mode says of a co-author on the list and of one who is not, the same text after each."""
    return [said(capsys, f"A subject\n\nCo-authored-by: {who}\n{ending}") for who in (LISTED, OUTSIDE)]


# E. The repository's comment character


@pytest.mark.parametrize("settings, sign", [
    ([], "#"), ([("core.commentChar", ";")], ";"), pytest.param([("core.commentString", "//")], "//", marks=SINCE_2_45), ([("core.commentChar", "auto")], ";"),
    pytest.param([("core.commentChar", ";"), ("core.commentString", "%%")], "%%", marks=SINCE_2_45)], ids=["none", "char", "string", "auto", "the last one read"])
def test_a_trailer_above_git_s_own_comments_is_read(repo, capsys, settings, sign):  # CC1
    for key, value in settings:
        git(repo, "config", key, value)
    text = f"\n{sign} Please enter the commit message.\n{sign}\n{sign} On branch main\n"
    verbose = f"\n{sign} {CUT}\n{sign} Do not modify or remove the line above.\n{DIFF}"
    assert (both(capsys, text), both(capsys, verbose)) == ([PASSES, STOPS], [PASSES, STOPS])


def test_a_comment_character_of_the_commit_s_own_or_of_the_global_configuration(repo, capsys, monkeypatch, tmp_path):  # CC2
    (tmp_path / "global").write_text("[core]\n\tcommentChar = \";\"\n")
    everywhere = both(capsys, "\n; On branch main\n")
    (tmp_path / "global").write_text("")
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'core.commentchar'=';'")  # as Git gives a hook a `git -c core.commentChar=; commit`
    assert (everywhere, both(capsys, "\n; On branch main\n")) == ([PASSES, STOPS], [PASSES, STOPS])


def test_a_comment_character_takes_no_trailer_away(repo, capsys):  # CC3, beside VW12: C, which starts the trailer's own key
    git(repo, "config", "core.commentChar", "C")
    assert both(capsys, "") == [PASSES, STOPS]


def test_only_the_comment_character_is_taken_from_the_configuration(repo, capsys):  # CC4, beside VW9 and VW11
    git(repo, "config", "core.commentChar", ";")
    git(repo, "config", "trailer.separators", "#")
    git(repo, "config", "trailer.co-authored-by.key", "Helped-by")
    assert both(capsys, "\n; On branch main\n") == [PASSES, STOPS]


def test_the_push_reads_no_comment_character(repo, capsys, monkeypatch):  # CC5: a commit's message holds none of Git's own comments
    git(repo, "config", "core.commentChar", ";")
    found = committed(repo, {"a.txt": "a\n"}, message=f"A subject\n\nCo-authored-by: {OUTSIDE}\n\n; a line of the text\n")
    assert push(capsys, monkeypatch, line(found)) == (0, clean(2, 2, 0, 1), [])


def test_a_value_below_the_cut_line_is_still_searched(repo, capsys):  # CC6: the cut is for the trailers alone
    git(repo, "config", "core.commentChar", ";")
    value = planted.cpf(random.Random("P13a:CC6"))
    text = f"\n; {CUT}\n{DIFF}+{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}\n"
    assert both(capsys, text) == [(1, blocked("message:9: cpf")), (1, blocked("trailer:3: identity", "message:9: cpf"))]


# F. A signed tag


def signed(repo, name, message, kind=None):
    """An annotated tag of this message, with the lines of a signature of this kind after it."""
    block = f"-----BEGIN {kind}-----\n\nbm90IGEgc2lnbmF0dXJl\n-----END {kind}-----\n" if kind else ""
    git(repo, "tag", "-a", "--cleanup=verbatim", "-F", "-", name, data=(message + block).encode())
    return head(repo, f"refs/tags/{name}")


def tag_push(capsys, monkeypatch, repo, name):
    code, out, _ = push(capsys, monkeypatch, line(head(repo, f"refs/tags/{name}"), ref=f"refs/tags/{name}"))
    return code, out


def whole(capsys):
    """The whole-repository mode's exit code and its lines before the two lists it prints."""
    code = cli.main(["--no-private-terms", "repository"])
    out = capsys.readouterr().out.splitlines()
    return code, [item for item in out if not item.startswith(("kit: exception", "kit: identit"))]


@pytest.mark.parametrize("kind", BEGINS)
def test_a_signed_tag_s_trailers_are_read(repo, capsys, monkeypatch, kind):  # ST1
    signed(repo, "v1", f"A tag\n\nCo-authored-by: {LISTED}\n", kind)
    listed = tag_push(capsys, monkeypatch, repo, "v1"), whole(capsys)
    git(repo, "tag", "-d", "v1")
    signed(repo, "v2", f"A tag\n\nCo-authored-by: {OUTSIDE}\n", kind)
    lines = (1, blocked("tag v2: trailer:3: identity"))
    assert (listed, tag_push(capsys, monkeypatch, repo, "v2"), whole(capsys)) == (((0, clean(1, 1, 1, 1)), (0, clean(1, 1, 1, 2))), lines, lines)


def test_a_tag_that_quotes_a_signature_is_searched_whole(repo, capsys, monkeypatch):  # ST2: no signature, so what comes after the line is the tag's
    value = planted.cpf(random.Random("P13a:ST2"))
    text = f"How to sign\n\n-----BEGIN SSH SIGNATURE-----\n\n{value[:3]}.{value[3:6]}.{value[6:9]}-{value[9:]}\n\nCo-authored-by: {OUTSIDE}\n"
    signed(repo, "v1", text)
    assert tag_push(capsys, monkeypatch, repo, "v1") == (1, blocked("tag v1: message:5: cpf", "tag v1: trailer:7: identity"))


def test_a_commit_that_quotes_a_signature_is_read_as_git_reads_it(repo, capsys, monkeypatch):  # ST5: a commit's own signature is no part of its message
    found = committed(repo, {"a.txt": "a\n"}, message=f"How to sign\n\nCo-authored-by: {OUTSIDE}\n\n-----BEGIN SSH SIGNATURE-----\n")
    assert push(capsys, monkeypatch, line(found)) == (0, clean(2, 2, 0, 1), [])


def test_a_signature_is_cut_where_git_cuts_it(repo, capsys, monkeypatch):  # ST3: at the last line that opens one
    signed(repo, "v1", f"How to sign\n\n-----BEGIN PGP SIGNATURE-----\n\nSigned-off-by: {OUTSIDE}\n", "SSH SIGNATURE")
    assert tag_push(capsys, monkeypatch, repo, "v1") == (1, blocked("tag v1: trailer:5: identity"))


def test_a_tag_signed_by_a_key(repo, capsys, monkeypatch, tmp_path):  # ST4: a real signature, by a key made here
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "", "-f", str(tmp_path / "key")], check=True, stdin=subprocess.DEVNULL)
    git(repo, "-c", "gpg.format=ssh", "-c", f"user.signingKey={tmp_path / 'key'}", "tag", "-s", "-F", "-", "v1", data=f"A tag\n\nCo-authored-by: {OUTSIDE}\n".encode())
    text = git(repo, "cat-file", "tag", "v1").decode()
    assert ("-----BEGIN SSH SIGNATURE-----" in text, tag_push(capsys, monkeypatch, repo, "v1")) == (True, (1, blocked("tag v1: trailer:3: identity")))
