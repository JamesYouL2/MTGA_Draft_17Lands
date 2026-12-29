"""What each spell is worth by the luck of the draw (Tools/BlindSpots/luck.py), in each half of a set's games.

    python luck_fit.py --set NEO --games games.csv.gz --prep prep/NEO --deals 2

Writes PREP/luck.npz: for each half h, the cards read, their worth v and its covariance C, and the same with wins dealt
at random. PREP holds the two rating halves.
"""

import argparse
import csv
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("BlindSpots", "Experiments"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", p))
import luck  # noqa: E402
from ratings import DumpNames, half  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--set", "--games", "--prep"):
        ap.add_argument(k, required=True)
    ap.add_argument("--deals", type=int, default=2)
    a = ap.parse_args(argv)
    csv.field_size_limit(1 << 30)
    with gzip.open(os.path.join(a.prep, "ratings_a.json.gz"), "rt", encoding="utf-8") as f:
        cards = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
    front = DumpNames()
    for n in cards:
        front.setdefault(n.split(" // ")[0], n)
        front.setdefault(n, n)
    with gzip.open(a.games, "rt", encoding="utf-8", newline="") as f:
        dump = [h[5:] for h in next(csv.reader([f.readline()])) if h.startswith("deck_")]
    full = {n: front.get(n) for n in dump}
    spells = {n for n, m in full.items() if m and "Land" not in cards[m]["types"]}
    d = luck.read_games(a.games, spells)
    d["names"] = [full[n] for n in d["names"]]
    ids, at = np.unique(d["draft"], return_inverse=True)
    halves, ok = np.array([half(i) for i in ids])[at], luck.usable(d)
    won, out = d["won"].copy(), {}
    for deal in range(a.deals + 1):
        if deal:
            d["won"] = np.random.default_rng(deal).permutation(won)
        for h in (1, 2):
            names, v, C = luck.values(d, ok & (halves == h))
            out.update({f"names{h}": np.array(names), f"v{h}_{deal}": v, f"C{h}_{deal}": C.astype(np.float32)})
    np.savez_compressed(os.path.join(a.prep, "luck.npz"), deals=a.deals, **out)
    print(f"{a.set}: {int(ok.sum()):,} games, {len(out['names1'])} and {len(out['names2'])} spells read by the luck of the draw")


if __name__ == "__main__":
    main()
