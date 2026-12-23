"""The known false alarm of the bare 11 digits' rule (decision 81; P10's expectation, D): an id of 11 digits, such as a CI run's,
read as a phone or as a CPF by the kit's own detector, in the branch it ships, with no context word. Its rate is measured on a
seeded sample of 11-digit ids, the first digit not 0, each read by the kit's detector alone, so that the rate is the kit's and
no copy of its area codes or check digits; the sample's size and its seed are printed with it. Prints one line, after the kit's own (P11's
expectation, E).
Usage: python tools/false_alarms.py [--seed N] [--sample N]   (exit 1 on an empty sample)"""
import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from privacy_kit.personal import BareEleven  # noqa: E402
from tools import measured  # noqa: E402

SEED, SAMPLE = 2026, 100_000
DETECTOR = BareEleven()  # the branch the kit ships, as its own default


def sample(seed, n):
    """n ids of 11 digits, the first not 0, from the seed alone."""
    draw = random.Random(seed)
    return [str(draw.randrange(10**10, 10**11)) for _ in range(n)]


def reads_as(text):
    """The types the kit's bare 11 digits' rule reads the text as: phone, cpf, both or none."""
    return {hit.type for hit in DETECTOR(text, "content", "ids.txt")}


def rate(seed, n):
    """(the ids read as a phone or a CPF, the ids read); an empty sample has no rate."""
    if n <= 0:
        raise ValueError("an empty sample has no rate")
    return sum(1 for text in sample(seed, n) if reads_as(text) & {"phone", "cpf"}), n


def main(argv=None):
    parser = argparse.ArgumentParser(description="the bare 11 digits' known false alarm, its rate on a seeded sample")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--sample", type=int, default=SAMPLE)
    args = parser.parse_args(argv)
    try:
        hits, n = rate(args.seed, args.sample)
    except ValueError as error:
        print(f"false_alarms: {error}", file=sys.stderr)
        return 1
    print(f"bare-id: {100 * hits / n:.1f}% of {n:,} 11-digit ids, seed {args.seed} (the kit's bare 11 digits' rule, read as a "
          f"phone or a CPF)")
    return 0


if __name__ == "__main__":
    print(measured.line(ROOT), flush=True)
    sys.exit(main())
