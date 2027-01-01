"""What a set's own game results say of the drafts: ../2027-01-01-three-colors/three_read.py on this experiment's arms, so colors are paid for.

    python drafts_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-*.json.gz --out read/KTK.json

It adds how many of each arm's decks have a splash (1 to 3 spells outside the top two colors), and how many have four or more such spells.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
import splash_read  # noqa: E402

three_read = splash_read.three_read
# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
PAIRS = (("gihwr-only", "shipped"), ("everywhere", "shipped"))
MODULES = (three_read, three_read.one_read, three_read.lean_read, three_read.set_read)
for module in MODULES:
    module.PAIRS = PAIRS
OFF = {}
plain = three_read.set_read.simulated


def counted(D, *args):
    """set_read.simulated, and each arm's decks by spells outside the top two colors."""
    out, j = plain(D, *args), D.names.index("off2_spells")
    for arm, decks in out.items():
        off = [d[0][j] for d in decks if d is not None]
        OFF[arm] = {"decks": len(off), "splash": sum(1 <= x <= 3 for x in off), "more": sum(x > 3 for x in off)}
    return out


three_read.set_read.simulated = counted


def main():
    ap = argparse.ArgumentParser()
    for k in ("--set", "--prep", "--out"):
        ap.add_argument(k, required=True)
    a, _ = ap.parse_known_args()
    splash_read.price_mulligans(os.path.join(a.prep, "mana.json"), a.set)
    three_read.main()
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    out["off"] = OFF
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
