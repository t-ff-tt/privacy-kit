"""The kit that v1.0.0's published numbers were measured on (the expectation of P11, E; decisions 102, (4), and 160): one list of its files, in every
folder of src/privacy_kit/, with the runner and the reader; the record of their sha256, `evaluation/measured.sha256`, taken at the tag of VERSION, in
the form that `shasum -a 256 -c` reads; and what a README of a later version owes to it. Once the version holds no `dev`, its files must be the
recorded ones, but for the version's own line; and an output of a tool that measures must name the record's kit, by the line that
`line` gives and the tool prints. With `dev` in the version, both checks sleep: a step may change the kit before it measures it.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORD, INIT = "evaluation/measured.sha256", "src/privacy_kit/__init__.py"
VERSION = "1.0.0"  # the version whose tag the record was taken at
OTHERS = ("evaluation/runner.py", "evaluation/reader.py")
NUMBER = re.compile(rb'^__version__ = "([^"\n]*)"$', re.M)
SAID = re.compile(r"^the kit: sha256 ([0-9a-f]{64}) ", re.M)


def files(root):
    """The measured files' names, sorted: every module of the kit, whatever its folder, the runner and the reader."""
    kit = Path(root) / "src" / "privacy_kit"
    return sorted([path.relative_to(root).as_posix() for path in kit.rglob("*.py")] + [name for name in OTHERS if (Path(root) / name).is_file()])


def record(root, version=None):
    """What `shasum -a 256` prints for them; with a version given, the kit's own line read as that version's."""
    lines = []
    for name in files(root):
        data = (Path(root) / name).read_bytes()
        if version and name == INIT:
            data = NUMBER.sub(b'__version__ = "' + version.encode() + b'"', data)
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
    return "".join(lines)


def line(root):
    """The line by which an output names its kit, the version's own line read as the record's, so that what a step measures in development stands
    once its version is out; None in a root that holds no kit, a stand-in's."""
    if not all((Path(root) / name).is_file() for name in (INIT, *OTHERS)):
        return None
    return f"the kit: sha256 {hashlib.sha256(record(root, VERSION).encode()).hexdigest()} (src/privacy_kit/, the runner and the reader)"


def version_of(root):
    """The version a root's kit gives itself, or None: with no kit there, or with `dev` in it, both checks sleep."""
    path = Path(root) / INIT
    found = NUMBER.search(path.read_bytes()) if path.is_file() else None
    version = found.group(1).decode() if found else "dev"
    return None if "dev" in version else version


def released(root):
    """The root's version, once it is another than the record's."""
    version = version_of(root)
    return None if version == VERSION else version


def differing(root):
    """How many files differ from the record's, one more and one less among them; the version's own line is none."""
    if version_of(root) is None:
        return 0
    path = Path(root) / RECORD
    kept, now = ({entry.split("  ", 1)[1]: entry for entry in text.splitlines()} for text in (
        path.read_text(encoding="utf-8") if path.is_file() else "", record(root, VERSION)))
    return sum(kept.get(name) != now.get(name) for name in kept.keys() | now.keys())


def unnamed(root, text):
    """Why an output's text cannot stand under this root's version, or None: it names no kit, or another than the record's."""
    if released(root) is None:
        return None
    path = Path(root) / RECORD
    wanted = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    said = SAID.findall(text)
    return None if said and set(said) == {wanted} else "it names another kit than the record's" if said else "it names no kit"
