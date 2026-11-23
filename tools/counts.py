"""The counts' script (P1; PLAN.md, 2.12): what the planted and the clean sets hold.

For a seed, it prints the seed; the sha256 of evaluation/frozen.sha256 and whether the
freeze holds; the planted cases by rule, place and kind of file, with the sha256 of all
their bytes; and the clean traps by name and place, with the same. Only counts and
digests, never a value. From P4 on it gains the kit's hits, and in P8 gitleaks's. Exits 1
when the freeze does not hold.
Usage: python tools/counts.py [--seed N]
"""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evaluation import clean, planted  # noqa: E402
from freeze import LIST, problems  # noqa: E402


def digest(fields):
    """The sha256 of every field's bytes, each one after its length, so that no two sets share one by a shift."""
    total = hashlib.sha256()
    for field in fields:
        value = field.reveal() if field is not None else b""
        value = value if isinstance(value, bytes) else value.encode()
        total.update(len(value).to_bytes(8, "big") + value)
    return total.hexdigest()


def fields(case):
    found = [f[key] for f in case["files"] for key in ("path", "data")]
    found += [case[key] for key in ("message", "author", "committer", "terms")]
    return found + (list(case["tag"].values()) if case["tag"] else [None]) + case["values"]


def where(case):
    """The place of a case's finding, and the kind of its file: its name's part after the first dot."""
    findings = case["expected"]["without_word"].get("findings", [])
    place = findings[0]["place"] if findings else "content"
    return place, case["files"][0]["path"].reveal().rsplit("/", 1)[-1].split(".", 1)[1] if place == "content" else "-"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="counts")
    parser.add_argument("--seed", type=int, default=planted.SEED)
    args = parser.parse_args(argv)
    found = problems(ROOT)
    built = [planted.build(case_id, args.seed) for case_id in planted.cases()]
    made = clean.files(args.seed)
    by_case = Counter("planted {} {} {}".format(case["rule"], *where(case)) for case in built)
    by_trap = Counter(f"clean {trap['trap']} {trap['place']}" for f in made for trap in f["traps"])
    frozen = hashlib.sha256((ROOT / LIST).read_bytes()).hexdigest() if (ROOT / LIST).is_file() else "none"
    print("\n".join([
        f"seed: {args.seed}",
        f"the freeze: {LIST}, sha256 {frozen}; " + ("it holds" if found == [] else "it does not hold"),
        f"planted: {len(built)} cases, {sum(case['near_miss'] for case in built)} near misses; "
        f"their bytes' sha256 {digest(field for case in built for field in fields(case))}",
        *[f"{name}: {count}" for name, count in sorted(by_case.items())],
        f"clean: {len(made)} files, {sum(by_trap.values())} traps; "
        f"their bytes' sha256 {digest(field for f in made for field in [f['path'], f['data']] + [t['value'] for t in f['traps']])}",
        *[f"{name}: {count}" for name, count in sorted(by_trap.items())]]))
    return 0 if found == [] else 1


if __name__ == "__main__":
    sys.exit(main())
