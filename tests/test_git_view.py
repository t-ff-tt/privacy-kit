"""One way to run Git, and the view it reads (decision 79; the expectation of P7, its note "The fixes", A): the guards that
every process of Git's in the kit goes through `gitindex.run`, that the local reading commands' environment is an allowlist,
that the trailers are read outside any repository with no configuration, and that Git's output is cut at the line feed alone,
by one function. The guards read the kit's own source by its syntax tree, so that a kit whose functions all return None
fails them (the None-check). The levers themselves, a case each, are in tests/test_push.py, tests/test_history.py and
tests/test_identities.py.
"""
import ast
import os
import subprocess
from pathlib import Path

from privacy_kit import gitindex

SRC = Path(__file__).resolve().parent.parent / "src" / "privacy_kit"
SYSTEM = {"PATH": os.environ["PATH"], "HOME": "/nowhere/home", "TMPDIR": "/nowhere/tmp", "USER": "someone", "LOGNAME": "someone",
          "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "LC_CTYPE": "C.UTF-8"}
COMMIT = {"GIT_INDEX_FILE": "/nowhere/index", "GIT_AUTHOR_NAME": "Kit Test", "GIT_AUTHOR_EMAIL": "kit@example.com",
          "GIT_AUTHOR_DATE": "1700000000 +0000", "GIT_COMMITTER_NAME": "Kit Test", "GIT_COMMITTER_EMAIL": "kit@example.com",
          "GIT_COMMITTER_DATE": "1700000001 +0000"}
LOCATING = {"GIT_DIR": "/nowhere/.git", "GIT_WORK_TREE": "/nowhere", "GIT_COMMON_DIR": "/nowhere/.git",  # decision 79, its note
            "GIT_CEILING_DIRECTORIES": "/", "GIT_DISCOVERY_ACROSS_FILESYSTEM": "1", "GIT_OBJECT_DIRECTORY": "/nowhere/objects",  # of 21:04
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/elsewhere/objects", "GIT_CONFIG_GLOBAL": "/nowhere/gitconfig",
            "GIT_CONFIG_SYSTEM": "/nowhere/system", "GIT_CONFIG_NOSYSTEM": "1", "XDG_CONFIG_HOME": "/nowhere/config"}
REACHING = {"GIT_SSH": "/nowhere/ssh", "GIT_SSH_COMMAND": "ssh -i key", "GIT_SSH_VARIANT": "simple", "GIT_ASKPASS": "/nowhere/ask",  # and how to reach
            "GIT_TERMINAL_PROMPT": "0", "GIT_SSL_CAINFO": "/nowhere/ca", "GIT_SSL_NO_VERIFY": "1", "GIT_HTTP_PROXY_AUTHMETHOD": "basic",  # them, when a
            "GIT_PROXY_COMMAND": "/nowhere/proxy", "GIT_PROXY_SSL_CERT": "/nowhere/cert", "GIT_ALLOW_PROTOCOL": "ssh",  # partial clone left them at
            "GIT_PROTOCOL_FROM_USER": "0", "SSH_AUTH_SOCK": "/nowhere/agent", "SSH_ASKPASS": "/nowhere/ask", "https_proxy": "http://proxy.example",  # its
            "NO_PROXY": "example.org", "A_HELPERS_OWN": "x"}  # remote (P13a, B): Git's by name, and whatever is not Git's
LEVERS = {"GIT_CONFIG_PARAMETERS": "'core.usereplacerefs'='true'", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "trailer.separators",
          "GIT_CONFIG_VALUE_0": "#", "GIT_GRAFT_FILE": "/nowhere/grafts", "GIT_REPLACE_REF_BASE": "refs/elsewhere/",
          "GIT_NAMESPACE": "elsewhere", "GIT_NO_REPLACE_OBJECTS": "0", "GIT_SHALLOW_FILE": "/nowhere/shallow", "GIT_SOMETHING_ELSE": "x"}


def sites(test):
    """Each (module, function) of the kit's source, the installer's apart, whose body holds a node that `test` accepts."""
    found = set()
    for path in sorted(SRC.glob("*.py")):
        if path.name == "install.py":  # the installer is apart (decision 79)
            continue
        for function in [n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            if any(test(node) for node in ast.walk(function)):
                found.add((path.stem, function.name))
    return found


def uses_a_process(node):
    return (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
            and (node.value.id == "subprocess" or (node.value.id == "os" and node.attr.startswith(("system", "popen", "exec", "spawn")))))


def cuts_lines(node):
    """A call that cuts text into lines: `splitlines`, or a split at a line feed."""
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
        return False
    if node.func.attr == "splitlines":
        return True
    return node.func.attr == "split" and any(isinstance(a, ast.Constant) and a.value in ("\n", b"\n") for a in node.args)


def test_git_runs_through_one_function_alone():  # VW15
    assert sites(uses_a_process) == {("gitindex", "run")}


def test_the_reading_commands_environment_is_an_allowlist():  # VW16: the commit's variables in the commit and message modes alone
    parent = {**SYSTEM, **LOCATING, **REACHING, **COMMIT, **LEVERS}  # what locates enters; what changes what is read stays out (21:04)
    kept = {**SYSTEM, **LOCATING, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1"}
    assert (gitindex.environment(parent, commit=True), gitindex.environment(parent, commit=False)) == ({**kept, **COMMIT}, kept)


def test_the_trailers_are_read_outside_any_repository_with_no_configuration():  # VW17
    env, folder = gitindex.outside({**SYSTEM, **LOCATING, **REACHING, **COMMIT, **LEVERS})
    inside = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=folder, env=env, capture_output=True).returncode
    assert ({k: v for k, v in env.items() if k.startswith("GIT_")}, {k: v for k, v in env.items() if not k.startswith("GIT_")},
            inside, os.listdir(folder)) == (
        {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(Path(folder).parent)},
        SYSTEM, 128, [])


def test_git_s_output_is_cut_at_the_line_feed_by_one_function():  # VW18
    within = {site for site in sites(cuts_lines) if site[0] in ("gitindex", "cli")}
    splitting = sites(lambda node: isinstance(node, ast.Attribute) and node.attr == "splitlines")
    assert (within, splitting) == ({("gitindex", "lines_of"), ("gitindex", "headers")}, set())
