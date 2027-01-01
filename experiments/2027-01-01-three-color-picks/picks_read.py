"""What a set's own game results say of the drafts: ../2027-01-01-three-colors/three_read.py on this experiment's arms, so colors are paid for.

    python picks_read.py --src APP --set KTK --prep prep/KTK --lanes lanes/KTK.json --graded graded/KTK-*.json.gz --out read/KTK.json

It adds each arm's decks by how many spells are outside their top two colors, the same of the players' own decks, and the lanes fit in use."""

import argparse
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("splash_drafts_read", os.path.join(HERE, "..", "2027-01-01-splash-drafts", "drafts_read.py"))
drafts_read = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drafts_read)
# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
PAIRS = (("gihwr-only", "shipped"), ("builds", "shipped"), ("modeled", "builds"), ("cheap", "modeled"), ("modeled", "shipped"), ("cheap", "shipped"))
for module in drafts_read.MODULES:
    module.PAIRS = PAIRS
counted = drafts_read.three_read.set_read.simulated


def split(off):
    return {"decks": len(off), "splash": int(sum(1 <= x <= 3 for x in off)), "more": int(sum(x > 3 for x in off))}


def with_players(D, *args):
    drafts_read.OFF["players"] = split(D.facts[:, D.names.index("off2_spells")])
    return counted(D, *args)


drafts_read.three_read.set_read.simulated = with_players


def main():
    ap = argparse.ArgumentParser()
    for k in ("--lanes", "--out"):
        ap.add_argument(k, required=True)
    a, rest = ap.parse_known_args()
    import sys

    sys.argv = [sys.argv[0], *rest, "--out", a.out]
    drafts_read.main()
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    with open(a.lanes, encoding="utf-8") as f:
        out["lanes"] = json.load(f)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
