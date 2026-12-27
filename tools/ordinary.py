"""The ordinary lines (P14's expectation, question 8): lines that people write every day with no secret in them, in many kinds of file, written by an agent that never saw the code, `evaluation/ordinary.json`, and how many of them each of two
versions of the kit stops for nothing. A line is kept in pieces, joined here at run time, since the kit's own hooks read that file too. Each stopped line has its class in `evaluation/ordinary-classes.json`, given by hand after the
run, by the item of docs/false-alarms.md that says it, or "said by no page"; a stopped line with none is a problem. A line that does hold a secret's value is a slip of its writer's, and its refusal is right: by the class RIGHT it is counted apart, never as one stopped for nothing (the owner's
rule, written before the run). Prints counts, classes and the lines' positions, after the two kits' own lines.
Usage: python tools/ordinary.py --before SRC [--unclassed]   (exit 1 on a stopped line with no class, or a class for a line that neither stops; --unclassed prints the counts before the classes are given)"""
import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SET, CLASSES = "evaluation/ordinary.json", "evaluation/ordinary-classes.json"
RIGHT = "a secret's value in the line"
CHILD = ("import json, sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import privacy_kit; from privacy_kit import personal, rules; from privacy_kit.engine import Engine; "
         "assert Path(privacy_kit.__file__).resolve().parent.parent == Path(sys.argv[1]).resolve()\n"
         "with Engine([*rules.SECRETS, *personal.rules(False)]) as engine:\n"
         "    print(json.dumps([sorted({hit.type for place, text in (('path', name), ('content', line)) for hit in engine.search(text, place, name)[0]}) for name, line in json.load(sys.stdin)]))")


def lines(root):
    """The set: each line's file, its kind and its text, the pieces joined."""
    return [(one["file"], one["kind"], "".join(one["line"]) + "\n") for one in json.loads((Path(root) / SET).read_text(encoding="utf-8"))]


def stopped(src, listed):
    """The types of what the kit of this `src/` finds in each line, by a process of its own."""
    done = subprocess.run([sys.executable, "-B", "-c", CHILD, str(src)], input=json.dumps([(name, text) for name, _, text in listed]), capture_output=True, text=True)
    if done.returncode:
        raise ValueError("a version did not answer")
    return json.loads(done.stdout)


def report(listed, now, before, classes=None):
    """The counts of both versions, by kind and by class, and the problems of the classes given."""
    here, there = ([n for n, types in enumerate(side, 1) if types] for side in (now, before))
    said = [f"the ordinary lines: {len(listed)}, in {len({kind for _, kind, _ in listed})} kinds; stopped: {len(here)} here, {len(there)} by the other kit",
            f"stopped here alone: {sorted(set(here) - set(there)) or 'none'}; there alone: {sorted(set(there) - set(here)) or 'none'}"]
    count = lambda numbers: Counter(listed[n - 1][1] for n in numbers)
    said += [f"  {kind}: {total} lines; here {count(here)[kind]}, there {count(there)[kind]}" for kind, total in sorted(Counter(kind for _, kind, _ in listed).items())]
    if classes is None:
        return said + [f"  line {n}: here {now[n - 1] or 'passes'}, there {before[n - 1] or 'passes'}" for n in sorted({*here, *there})], []
    given = {int(n): name for n, name in classes.items()}
    right = {n for n, name in given.items() if name == RIGHT}
    said.append(f"stopped for nothing: {len(set(here) - right)} here, {len(set(there) - right)} by the other kit; apart, {RIGHT}: {len(right & set(here))} here, {len(right & set(there))} by the other kit")
    by = [(name, sum(given.get(n) == name for n in here), sum(given.get(n) == name for n in there)) for name in sorted(set(given.values()) - {RIGHT})]
    said += [f"class, {name}: here {a}, there {b}" for name, a, b in sorted(by, key=lambda row: (-row[1], -row[2], row[0]))]
    return said, [f"line {n}: no class" for n in sorted({*here, *there} - set(given))] + [f"line {n}: a class, and neither stops it" for n in sorted(set(given) - {*here, *there})]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ordinary")
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--unclassed", action="store_true")
    args = parser.parse_args(argv)
    listed = lines(ROOT)
    classes = None if args.unclassed else json.loads((ROOT / CLASSES).read_text(encoding="utf-8"))
    said, problems = report(listed, stopped(ROOT / "src", listed), stopped(args.before, listed), classes)
    print("\n".join([f"the set's sha256: {hashlib.sha256((ROOT / SET).read_bytes()).hexdigest()}", *said, *problems]))
    return 1 if problems else 0


if __name__ == "__main__":
    import measured  # beside this script
    print(measured.line(ROOT))
    if "--before" in sys.argv[:-1]:
        print(str(measured.line(Path(sys.argv[sys.argv.index("--before") + 1]).parent)).replace("the kit:", "the other kit:"))
    sys.exit(main())
