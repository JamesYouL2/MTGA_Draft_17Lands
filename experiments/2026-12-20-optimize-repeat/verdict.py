"""The verdict from the two reports (PROTOCOL.md, Choosing), and how many swaps
each arm made.

    python verdict.py --drafters drafters.json --suggested suggested.json \
        --graded graded/*.json.gz > verdict.md

An arm passes if it passes both reports. Of the passing arms, three presses
wins unless until no swap gains PREFER more on drafters' decks (mean of C and
C+). Exits 1 if a report is missing, which means a check failed.
"""

import argparse
import gzip
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "Experiments")]
from arms import BASE, CANDIDATES  # noqa: E402
from presses import MOST_PRESSES  # noqa: E402

PARTS = ("drafters", "suggested")
PREFER = 0.02


def gain(report, arm):
    """Mean of C and C+ over sets, arm minus one press."""
    m = report[arm]["measures"]
    by = m["mean of sets"] if "mean of sets" in m else next(iter(m.values()))
    return (by["C"][0] + by["C+"][0]) / 2


def choose(reports):
    """(rows, the arm to port or None): rows are (arm, {part: passes}, passes)."""
    rows = []
    for arm in CANDIDATES:
        by = {p: bool(reports[p][arm]["passes"]) for p in PARTS}
        rows.append((arm, by, all(by.values())))
    passing = [arm for arm, _, ok in rows if ok]
    if len(passing) == 2:
        simple, wider = passing
        better = gain(reports["drafters"], wider) - gain(reports["drafters"], simple)
        return rows, wider if better >= PREFER - 1e-9 else simple
    return rows, passing[0] if passing else None


def swaps(paths):
    """{part: {arm: [swaps a deck, ...]}}: cards an arm's deck has beyond the
    unpressed deck, which is the number of swaps unless a swap was undone."""
    out = {p: defaultdict(list) for p in PARTS}
    for path in paths:
        part = next(p for p in PARTS if f"-{p}-" in os.path.basename(path))
        with gzip.open(path, "rt", encoding="utf-8") as f:
            units = json.load(f)["units"]
        for decks in units.values():
            start = decks["no press"]["cards"]
            for arm, d in decks.items():
                out[part][arm].append(sum(max(0, k - start.get(n, 0)) for n, k in d["cards"].items()))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for p in PARTS:
        ap.add_argument(f"--{p}", required=True)
    ap.add_argument("--graded", nargs="+", required=True)
    args = ap.parse_args(argv)
    reports = {}
    for p in PARTS:
        path = getattr(args, p)
        if not os.path.exists(path):
            print(f"No {p} report ({path}): a check failed, so there is no verdict.")
            return 1
        with open(path, encoding="utf-8") as f:
            reports[p] = json.load(f)
    rows, port = choose(reports)
    print("# Verdict\n")
    print(f"Against {BASE}, the button as it is.\n")
    print("| arm | drafters' decks | app's first suggestion | passes | drafters' decks, mean of C and C+ |")
    print("|---|---|---|---|---|")
    for arm, by, ok in rows:
        print(f"| {arm} | " + " | ".join("yes" if by[p] else "**no**" for p in PARTS)
              + f" | {'**yes**' if ok else 'no'} | {gain(reports['drafters'], arm):+.3f} |")
    print()
    print(f"**Port: {port}.**" if port else "**No arm passes: one swap a press stays.**")

    print("\n## Swaps a deck (descriptive)\n")
    print("| deck | arm | mean | no swap | 1 | 2 | 3 | 4+ | at the cap |\n|---|---|---|---|---|---|---|---|---|")
    for part, arms in swaps(args.graded).items():
        for arm, made in arms.items():
            n = len(made)
            share = [sum(x == k for x in made) / n for k in (0, 1, 2, 3)] + [sum(x >= 4 for x in made) / n]
            cap = sum(x >= MOST_PRESSES for x in made)
            print(f"| {part} | {arm} | {sum(made) / n:.2f} | " + " | ".join(f"{s:.1%}" for s in share) + f" | {cap} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
