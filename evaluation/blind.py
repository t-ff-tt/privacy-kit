"""P9's script: the blind reserve's single run (PLAN.md, 4.1; decision 84; P9's expectation, D4), run by evaluation/launch.py
under R's profile. Before the read, the measured kit's sha256 (tools/counts.py's `measured_by`) and the harness's are checked
against the ones given, and either differing ends the script before the read (exit 3). Then the reserve read once, by the
reader; one run of the runner's places, in two phases, chained, over the sentinels, the reserve's cases and the sentinels
again, in the branch the kit ships (the reader's `without_word`); every case scored by `same()`, by rule and by kind; the
contract of PLAN.md, 4.4, by counts; gitleaks on the reserve's secrets, under a guard that turns any exception into its side's
failure; and one write at the end, into the folder given, of counts and class names alone. A stop is only decision 84, (4)'s:
the generator not running, the harness not reaching its end, or a sentinel not as known (exit 2), with its class and whether
it is counted as the run's try (from the run's start on). Its standard output is one line; nothing the generator produces,
no value, no path and no message is ever printed or written.
Usage: python -I -B evaluation/blind.py --reserve FOLDER --gitleaks BINARY --out FOLDER --kit-sha SHA256 --harness-sha SHA256"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "tools")]
from evaluation import gitleaks, planted, reader  # noqa: E402
from evaluation.masked import MaskedValue  # noqa: E402
from evaluation.runner import MEASURED, run_places  # noqa: E402
from privacy_kit.engine import SIZE_LIMIT, decode  # noqa: E402
from counts import measured_by  # noqa: E402  tools/counts.py, which imports tools/freeze.py as `freeze`

HARNESS = ("evaluation/reader.py", "evaluation/runner.py", "evaluation/generator_child.py", "evaluation/gitleaks.py",
           "evaluation/gitleaks.toml", "evaluation/masked.py", "evaluation/blind.py", "evaluation/launch.py",
           "evaluation/reserve-sandbox.sb")  # the preparation's item P13: what runs the reserve, beside the measured kit
BRANCH = "without_word"  # the kit as it ships, the runner's word_required None (P19)


def harness_sha256(root=ROOT):
    """One sha256 over the sorted lines `<name>\t<sha256>` of the harness's files (decision 84, (4))."""
    lines = [f"{name}\t{hashlib.sha256((Path(root) / name).read_bytes()).hexdigest()}" for name in HARNESS]
    return hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()


def sentinels():
    """The two fabricated cases run before and after the reserve, with their known outcomes: the planted set's first token
    case that must block in a file's content, built at run time, and a clean file."""
    token = next(case for case in (planted.build(i) for i in planted.cases()) if case["rule"] == "token"
                 and not case["near_miss"] and case["expected"][BRANCH]["outcome"] == "block"
                 and all(f["place"] == "content" for f in case["expected"][BRANCH]["findings"]))
    clean = {"id": "sentinel-clean", "files": [{"path": MaskedValue("path", "notes.md"),
                                                "data": MaskedValue("data", b"A plain line of notes.\n")}],
             "message": None, "author": None, "committer": None, "tag": None, "terms": None}
    return [(token, token["expected"][BRANCH]), (clean, {"outcome": "pass"})]


def kind(case):
    expected = case["expected"][BRANCH]["outcome"]
    return "near miss" if case["near_miss"] else {"block": "must block", "pass": "must pass", "review": "review"}[expected]


def divergence(expected, got):
    """A measured outcome's class against the expected one: the runner's named outcomes by their names (decision 84, (3))."""
    if got.get("outcome") not in MEASURED:
        return got.get("outcome") or "no outcome"
    return f"{expected['outcome']} -> {got['outcome']}"


def score(cases, outcomes):
    """Each case by its rule and its kind: the total, not measured by its why, measured, as expected by `same()`, and the
    divergences by class; a case not measured at the read, which has no rule, counted apart by its why. And each divergent
    case's id, rule, kind and class, for the owner's reasons."""
    table, read, divergent = {}, Counter(), []
    for case, got in zip(cases, outcomes):
        if case.get("not_measured"):
            read[case["not_measured"]] += 1
            continue
        row = table.setdefault(case["rule"], {}).setdefault(kind(case), {"total": 0, "not measured": Counter(), "measured": 0,
                                                                          "as expected": 0, "divergences": Counter()})
        row["total"] += 1
        if got.get("outcome") == "not_measured":
            row["not measured"][got["why"]] += 1
            continue
        row["measured"] += 1
        expected = case["expected"][BRANCH]
        if reader.same(expected, got):
            row["as expected"] += 1
        else:
            row["divergences"][divergence(expected, got)] += 1
            divergent.append({"id": case["id"], "rule": case["rule"], "kind": kind(case), "class": divergence(expected, got)})
    return table, read, divergent


def contract(cases):
    """PLAN.md, 4.4: the cases expected to block that hold a file the kit sends to review, by its own size limit or its own
    decoding; the brief kept doubt 13's edge out, so 0 is expected."""
    return sum(1 for case in cases if not case.get("not_measured") and case["expected"][BRANCH]["outcome"] == "block"
               and any(len(f["data"].reveal()) > SIZE_LIMIT or decode(f["data"].reveal()) is None for f in case["files"]))


def gitleaks_lines(cases, side):
    """gitleaks' side by each content rule: the must-block cases it read, caught; the kit's as expected on the same rows; both
    together; the near misses' alarms; not read and not measured by their why."""
    if side["failed"]:
        return {"failed": side["failed"]}
    out = {}
    for rule in gitleaks.CONTENT_RULES:
        rows = [n for n, case in enumerate(cases) if not case.get("not_measured") and case["rule"] == rule]
        verdicts = Counter(side["cases"][n]["verdict"] + (f": {side['cases'][n]['why']}" if "why" in side["cases"][n] else "")
                           for n in rows)
        out[rule] = dict(sorted(verdicts.items()))
    return {"failed": None, "by rule": out}


def both_lines(cases, outcomes, side):
    """By each content rule, the must-block cases gitleaks read: the kit as expected, gitleaks caught, and both together."""
    if side["failed"]:
        return {}
    out = {}
    for rule in gitleaks.CONTENT_RULES:
        rows = [n for n, case in enumerate(cases) if not case.get("not_measured") and case["rule"] == rule
                and kind(case) == "must block" and side["cases"][n]["verdict"] in ("caught", "missed")]
        kit = {n for n in rows if reader.same(cases[n]["expected"][BRANCH], outcomes[n])}
        caught = {n for n in rows if side["cases"][n]["verdict"] == "caught"}
        out[rule] = {"read": len(rows), "kit": len(kit), "gitleaks": len(caught), "both": len(kit | caught)}
    return out


def plain(table):
    return {rule: {k: {key: dict(v) if isinstance(v, Counter) else v for key, v in row.items()} for k, row in kinds.items()}
            for rule, kinds in sorted(table.items())}


def stop(out, why, counted):
    (out / "stop.json").write_text(json.dumps({"stop": why, "counted": counted}) + "\n")
    print(f"blind: stop: {why}; counted: {'yes' if counted else 'no'}")
    return 2


def main(argv=None):
    parser = argparse.ArgumentParser(prog="blind")
    for flag in ("--reserve", "--gitleaks", "--out", "--kit-sha", "--harness-sha"):
        parser.add_argument(flag, required=True)
    args = parser.parse_args(argv)
    out = Path(args.out)
    if measured_by(ROOT, args.gitleaks, gitleaks.CONFIG) != args.kit_sha:
        print("blind: not frozen: the kit")
        return 3
    if harness_sha256(ROOT) != args.harness_sha:
        print("blind: not frozen: the harness")
        return 3
    try:
        seed, cases = reader.load(args.reserve)
    except reader.ReaderError:
        return stop(out, "the generator", False)
    marks = sentinels()
    try:
        outcomes = run_places([c for c, _ in marks] + cases + [c for c, _ in marks])
    except Exception as error:  # the harness not reaching its end (decision 84, (4)), its class alone
        return stop(out, f"the harness: {type(error).__name__}", True)
    ends = outcomes[:len(marks)] + outcomes[-len(marks):]
    if not all(reader.same(known, got) for (_, known), got in zip(marks + marks, ends)):
        return stop(out, "a sentinel", True)
    found = outcomes[len(marks):-len(marks)]
    table, read, divergent = score(cases, found)
    try:  # gitleaks' side: any exception its failure, the kit's counts kept (decision 84, (5); P9)
        side = gitleaks.reserve_measured(cases, found, args.gitleaks)
    except Exception as error:
        side = {"failed": f"failed: {type(error).__name__}", "cases": []}
    counts = {"kit": args.kit_sha, "harness": args.harness_sha, "seed": seed, "cases": len(cases), "branch": BRANCH,
              "not measured at the read": dict(read), "score": plain(table), "contract": contract(cases),
              "gitleaks": gitleaks_lines(cases, side), "both": both_lines(cases, found, side)}
    (out / "counts.json").write_text(json.dumps(counts, indent=1, sort_keys=True) + "\n")
    (out / "divergences.json").write_text(json.dumps(divergent, indent=1) + "\n")
    print("blind: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
