"""The counts' script (P1; PLAN.md, 2.12): what the planted and the clean sets hold.

For a seed, it prints the seed; the sha256 of evaluation/frozen.sha256 and whether the
freeze holds; the planted cases by rule, place and kind of file, with the sha256 of all
their bytes; and the clean traps by name and place, with the same. Only counts and
digests, never a value. With --kit (P4), the kit's outcome on both sets, by the runner: each planted
case of the kit's rules in a content or a path against its expected result, the other cases with no
finding of those types, and each clean hit by its position, in each branch of the context word (P5); from P6, by the runner
of the places that are not a file, P9's, the message, the trailers, the author, the committer and the terms too, and from
P7 the tag's, its tagger and its message, by the push mode; in P8, gitleaks's.
Exits 1 when the freeze does not hold, or, with --kit, on a case not as expected or a clean hit in either branch.
Usage: python tools/counts.py [--seed N] [--kit]
"""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evaluation import clean, planted, reader  # noqa: E402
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


KIT = ("private_key", "token", "password_assignment", "url_credentials", "env_file",  # the kit's rules, from P4
       "cpf", "bare_11_digits", "cnpj_numeric", "cnpj_alphanumeric", "phone", "email", "home_path",  # and from P5
       "identity", "private_term")  # and from P6
TYPES = {kind for kind in KIT if kind != "bare_11_digits"}  # the types of their findings: the 11 bare digits' are cpf and phone
PLACES = {"content", "path", "message", "trailer", "author", "committer",  # the places the kit reads from P6
          "tagger", "tag_message"}  # and the tag's, by the push mode, from P7
BRANCHES = ("without_word", "with_word")


def plural(count, word):
    return f"{count} {word}{'' if count == 1 else 's'}"


def unmeasured(got):
    """Why a case's outcome was not measured, or None: one rule for the planted cases, the other cases and the clean set
    (decision 89): an outcome decided without the kit, with its why; measured, only the runner's own three, read from it (AF2's
    item 13); any other outcome, or none, named."""
    from evaluation.runner import MEASURED
    outcome = got.get("outcome")
    if outcome == "not_measured":
        return got["why"]
    if outcome is None:
        return "no outcome"
    return None if outcome in MEASURED else outcome


def kit_report(built, outcomes, made, clean_outcome, branch="without_word"):
    """The kit's outcomes in one branch of the context word against both sets, as lines of counts and positions, never
    a value; and 1 on a planted case not as expected, a finding of the kit's types in another case, or a clean hit or review."""
    lines, checked, kept, others, crossed, others_unmeasured = [], Counter(), Counter(), 0, 0, 0
    total, apart, classes = Counter(), Counter(), {}
    for case, got in zip(built, outcomes):
        expected = case["expected"][branch]
        found = case["expected"]["without_word"].get("findings", [])  # a case's place, which a pass in the word's branch hides
        places = {finding["place"] for finding in found}
        if case["rule"] in KIT and places and places <= PLACES:
            where = f"{case['rule']} {min(places)}"
            total[where] += 1
            why = unmeasured(got)
            if got.get("outcome") == "not_measured":  # decided without the kit: counted apart, never a pass or a miss (decision 84)
                apart[where] += 1
                lines.append(f"kit, not measured, {branch}: {case['id']}: {why}")
                continue
            checked[where] += 1
            if reader.same(expected, got):
                kept[where] += 1
            else:
                lines.append(f"kit, not as expected, {branch}: {case['id']}" + (f": {why}" if why else ""))
                if why:
                    classes.setdefault(where, Counter())[why] += 1
        else:
            others += 1
            why = unmeasured(got)
            if why:  # never a case with no finding of the kit's types (decision 89)
                others_unmeasured += 1
                lines.append(f"kit, another case not measured, {branch}: {case['id']}: {why}")
            elif any(kind in TYPES for finding in got.get("findings", []) for kind in finding["types"]):
                crossed += 1
                lines.append(f"kit, a finding of the kit's types in another case, {branch}: {case['id']}")
    lines += [f"kit, planted {where}, {branch}: {kept[where]} of {checked[where]} as expected"
              + (f"; of {total[where]} cases, not measured: {apart[where]}" if apart[where] else "")
              + "".join(f"; {kind}: {n}" for kind, n in sorted(classes.get(where, {}).items())) for where in sorted(total)]
    lines.append(f"kit, {branch}: the planted set's other cases: {others}; with a finding of the kit's types: {crossed}")
    clean_why = unmeasured(clean_outcome)
    hits = [] if clean_why else clean_outcome.get("findings", [])
    for hit in hits:
        traps = [trap["trap"] for trap in made[hit["file"]]["traps"] if (trap["place"], trap["line"]) == (hit["place"], hit["line"])]
        lines.append(f"kit, a clean hit, {branch}: file {hit['file']}, line {hit['line']}: {', '.join(hit['types'])}; "
                     + (f"on the trap {', '.join(traps)}" if traps else "on no trap"))
    lines += [f"kit, a clean file in review, {branch}: file {index}" for index in clean_outcome.get("files", [])]
    lines.append(f"kit, {branch}: the clean set: {plural(len(made), 'file')}; "  # its 0 only when it was measured (decision 89)
                 + (f"not measured: {clean_why}" if clean_why else f"hits: {len(hits)}"))
    bad = (sum(checked.values()) - sum(kept.values()) + sum(apart.values()) + crossed + others_unmeasured + len(hits)
           + len(clean_outcome.get("files", [])) + bool(clean_why))
    return lines, 1 if bad else 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="counts")
    parser.add_argument("--seed", type=int, default=planted.SEED)
    parser.add_argument("--kit", action="store_true", help="also run the kit over both sets, by the runner")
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
    code = 0
    if args.kit:
        from evaluation.runner import run_places
        clean_case = {"files": [{"path": f["path"], "data": f["data"]} for f in made], "message": None, "author": None,
                      "committer": None, "tag": None, "terms": None}
        for branch in BRANCHES:
            outcomes = run_places(built + [clean_case], word_required=branch == "with_word")
            lines, failed = kit_report(built, outcomes[:-1], made, outcomes[-1], branch)
            print("\n".join(lines))
            code = code or failed
    return 0 if found == [] and code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
