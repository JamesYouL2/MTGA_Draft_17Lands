"""Set by set, from the OTHER 18: how far color and rarity should move a win rate, and how much a pair's own strength should count.

    python make_amounts.py --prep 'prep-{set}/{set}' --levels 'levels/{set}.json' --out amounts.json

kinds: ../2026-12-29-lean-and-rarity/make_correction.py's fit, on what each spell is worth by the luck of the draw once its fit to the
    pair is counted (luck_two.npz). The first correction left fit out.
level: points of card rating for each point of the pair's own strength (pair_level.py): what that strength adds to the win rate of
    players' decks beyond the deck score and fit, over what a point of card rating adds.
Prep is from run 52680888203, whose drafts this experiment doesn't use.
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for folder in ("2026-12-29-lean-and-rarity", "2026-12-29-pair-value"):
    sys.path.insert(0, os.path.join(HERE, "..", folder))
import make_correction  # noqa: E402
import pair_fit  # noqa: E402
from arms_kinds import KINDS, kinds  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
CARD_QUALITY = 12.0  # deck_scorer.WEIGHTS["card_quality"]: deck score points for an SD of card rating


def spells(folder):
    """make_correction's rows: a half's worth of each spell against its GIH WR in the other half."""
    z, rows, cards = np.load(os.path.join(folder, "luck_two.npz")), [], {}
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(folder, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            cards[h] = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
    for h in (1, 2):
        for n, v, var in zip(z[f"names{h}"], z[f"v{h}_0"], np.diag(z[f"C{h}_0"])):
            rate = pair_fit.stat(cards[3 - h][str(n)], "All Decks")[0]
            if rate:
                rows.append((kinds(cards[1][str(n)]), v, rate, 1 / (var + 0.4**2)))
    return tuple(np.array(x, float) for x in zip(*rows))


def level(reads, left_out):
    """The other sets' mean worth of a point of pair strength over their mean worth of a point of card rating."""
    rest = [r for s, r in reads.items() if s != left_out]
    strength = np.mean([r["b"][2] for r in rest])
    rating = np.mean([r["b"][0] * CARD_QUALITY / r["sd"] for r in rest])
    return round(float(strength / rating), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--prep", "--levels", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    rows = {s: spells(a.prep.replace("{set}", s)) for s in SETS}
    reads = {}
    for s in SETS:
        with open(a.levels.replace("{set}", s), encoding="utf-8") as f:
            reads[s] = json.load(f)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"names": KINDS, "kinds": {s: make_correction.points(rows, s) for s in SETS},
                   "level": {s: level(reads, s) for s in SETS}}, f, indent=0)


if __name__ == "__main__":
    main()
