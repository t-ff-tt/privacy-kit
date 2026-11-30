"""Decision 110: no prose record of docs/ gets a clock time typed; a time enters only inside a script's output, the outbox's
header stamped by `bring.py`'s own `date`. The rule's own pattern, not one form: a clock time with or without "at", with its
seconds, with an `h` between its hours and minutes, with am or pm, and the ISO form of the transcripts and the APIs, a `T`
after a digit or at a word's edge and a closing `Z` counting as edges; `bring.py`'s stamp, a fixed phrase, left out. Read over
the lines added since a base to docs/'s Markdown, the working tree's and a new untracked file's included, and to each
`notes-outputs.txt`'s typed header (its line that starts "*Brought"), the outputs left out. Prints each hit's file, line and
form, never its text. The CI's script and every acceptance run it (decision 79): a mutant's copy holds no `.git`.
Usage: python tools/clock_times.py [--base COMMIT] [--root DIR]   (exit 1 on a hit)"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "b22f465"  # P8's tables, the base of the session notes' check that this test replaces (decision 110)
EDGE = r"(?:(?<![\w.:])|(?<=\dT)|(?<=\WT)|(?<=^T))"  # no word, dot or colon before; or a T after a digit or at a word's edge
FORMS = {"HH:MM": re.compile(EDGE + r"([01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?=Z(?!\w)|[^\w:]|$)"),
         "HHhMM": re.compile(r"(?<!\w)([01]?\d|2[0-3])h[0-5]\d(?!\w)"),
         "am/pm": re.compile(r"(?<!\w)(1[0-2]|0?[1-9])(?::[0-5]\d)?\s?(?:am|pm|a\.m\.|p\.m\.)(?!\w)", re.I)}
STAMP = re.compile(r"The clock at this bring, by bring\.py's `date`: [^.]*\.")  # a script's output (decision 110)
HEADER = "*Brought"  # an output's typed header, the one line of an output that is prose


def forms(line):
    """The names of the clock time's forms a line holds, its stamp taken out first."""
    line = STAMP.sub("", line)
    return [name for name, pattern in FORMS.items() if pattern.search(line)]


def added(root, base):
    """(file, line number, text) of each line added since the base to docs/'s Markdown, and to an output's typed header."""
    git = lambda *args: subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout
    found, name, n = [], None, 0
    for line in git("diff", "-U0", base, "--", "docs/*.md", "docs/**/*.md", "docs/**/notes-outputs.txt").splitlines():
        if line.startswith("+++ "):
            name = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            n = int(re.search(r"\+(\d+)", line).group(1))
        elif line.startswith("+") and name:
            text = line[1:]
            if name.endswith(".md") or text.startswith(HEADER):
                found.append((name, n, text))
            n += 1
    for name in git("ls-files", "--others", "--exclude-standard", "--", "docs").split("\n"):
        if name.endswith(".md"):
            found += [(name, i, t) for i, t in enumerate((Path(root) / name).read_text(encoding="utf-8").splitlines(), 1)]
    return found


def offenders(root=ROOT, base=BASE):
    """Each (file, line, forms) of a line added since the base that holds a clock time."""
    return [(name, n, forms(text)) for name, n, text in added(root, base) if forms(text)]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="clock_times")
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    found = offenders(args.root, args.base)
    print("\n".join(f"{name}:{n}: a clock time typed ({', '.join(which)})" for name, n, which in found)
          or f"clock_times: no clock time typed in a line added since {args.base}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
