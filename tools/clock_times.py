"""Decision 110: no prose record of docs/ gets a clock time typed; a time enters only inside a script's output, the outbox's
header stamped by `bring.py`'s own `date`. The rule's own pattern, not one form: a clock time with or without "at", with its
seconds, followed by a colon (decision 123), with an `h` between its hours and minutes, and `min` or `m` after them (decision
123), with am or pm, and the ISO form of the transcripts and the APIs, a `T` after a digit or at a word's edge and a closing
`Z` counting as edges; `bring.py`'s stamp, its fixed phrase and `date`'s own shape, left out. Read over the lines added since a
base to docs/'s Markdown, a new untracked file's included, and, of each `notes-outputs.txt` and red record, the typed header
and the sections' titles (decision 124), the outputs' bodies left out; the paths by Git's machine output and each path's own
diff with fixed options, so that a name with a space or a letter outside ASCII, an added line that starts with `+`, and the
user's diff settings change nothing (decision 121). Prints each hit's file, line and form, never its text. The CI's script
and every acceptance run it (decision 79): a mutant's copy holds no `.git`.
What the pattern leaves out (decision 123): a letter glued after the minutes, a time right after a label's colon, after a dot
or an underscore, the compact ISO form with no colons, the hours alone with an `h`, "p.m" with no last dot, the hour 24. What
it takes that is no time, failing closed: a ratio or a duration written with a colon and two digits after it (pytest's
bracketed length among them), which a record writes otherwise (in seconds; "1 to 30"). A line edited after the base counts as
added whole, so an old time on it is read again (decision 110's limit).
Usage: python tools/clock_times.py [--base COMMIT] [--root DIR]   (exit 1 on a hit or a base the clone lacks)"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "b22f4658c103ecd047f650b7907947b40ad9c3ae"  # P8's tables, b22f465, the base of the session notes' check (decision 110)
EDGE = r"(?:(?<![\w.:])|(?<=\dT)|(?<=\WT)|(?<=^T))"  # no word, dot or colon before; or a T after a digit or at a word's edge
FORMS = {"HH:MM": re.compile(EDGE + r"([01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?=Z(?!\w)|:(?!\w)|[^\w:]|$)"),
         "HHhMM": re.compile(r"(?<!\w)([01]?\d|2[0-3])h[0-5]\d(?:min|m)?(?!\w)"),
         "am/pm": re.compile(r"(?<!\w)(1[0-2]|0?[1-9])(?::[0-5]\d)?\s?(?:am|pm|a\.m\.|p\.m\.)(?!\w)", re.I)}
STAMP = re.compile(r"The clock at this bring, by bring\.py's `date`: [A-Z][a-z]{2} [A-Z][a-z]{2} +\d{1,2} \d{2}:\d{2}:\d{2} "
                   r"[+-]\d{2} \d{4}\.")  # a script's output (decision 110), by date's own shape
TYPED = re.compile(r"\*Brought |## \d+\. ")  # an output's typed lines: its header and its sections' titles (decision 124)
OUTPUT = re.compile(r"notes-outputs\.txt|red[\w-]*\.txt")


class BaseMissing(Exception):
    """The base is not in this clone's history."""


def forms(line):
    """The names of the clock time's forms a line holds, its stamp taken out first."""
    line = STAMP.sub("", line)
    return [name for name, pattern in FORMS.items() if pattern.search(line)]


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout


def kept(path, text):
    """Whether an added line of this path is prose this check reads: a Markdown line, or an output's typed line."""
    name = path.rsplit("/", 1)[-1]
    return name.lower().endswith(".md") or bool(OUTPUT.fullmatch(name) and TYPED.match(text))


def added(root, base):
    """(file, line number, text) of each line added since the base to docs/'s prose, by each path's own diff."""
    try:
        git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    except subprocess.CalledProcessError:
        raise BaseMissing(base) from None
    decode = lambda raw: raw.decode("utf-8", "surrogateescape")
    found = []
    for path in filter(None, decode(git(root, "diff", "--name-only", "-z", "--no-color", "--no-renames", base, "--", "docs")).split("\0")):
        diff = decode(git(root, "diff", "-U0", "--no-color", "--no-ext-diff", "--no-renames", base, "--", path))
        started, n = False, 0
        for line in diff.split("\n"):
            if line.startswith("@@"):
                started, n = True, int(re.search(r"\+(\d+)", line).group(1))
            elif started and line.startswith("+"):
                if kept(path, line[1:]):
                    found.append((path, n, line[1:]))
                n += 1
    for path in filter(None, decode(git(root, "ls-files", "-z", "--others", "--exclude-standard", "--", "docs")).split("\0")):
        lines = (Path(root) / path).read_bytes().decode("utf-8", "surrogateescape").splitlines()
        found += [(path, i, text) for i, text in enumerate(lines, 1) if kept(path, text)]
    return found


def offenders(root=ROOT, base=BASE):
    """Each (file, line, forms) of a line added since the base that holds a clock time."""
    return [(name, n, forms(text)) for name, n, text in added(root, base) if forms(text)]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="clock_times")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    try:
        found = offenders(args.root, args.base)
    except BaseMissing:
        print("clock_times: the base is not in this clone's history")
        return 1
    print("\n".join(f"{name}:{n}: a clock time typed ({', '.join(which)})" for name, n, which in found)
          or f"clock_times: no clock time typed in a line added since {args.base[:7]}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
