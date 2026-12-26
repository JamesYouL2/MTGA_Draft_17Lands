"""How good are the cards that fill a deck slot still empty after t picks?

    python fill_level.py PREP_DIR   (PREP_DIR/<SET>/<SET>/{drafts,ratings_a}.json.gz)

Drafters' own picks. The deck is the best 23 nonland cards castable in one color
pair. Ratings are SDs from the set's mean win rate, on rating half A. The card
picked at t is left out: if it doesn't fill the slot, a later one does. The pool
is described by what the drafter holds at t, with no hindsight.
"""

import gzip
import itertools
import json
import os
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

PAIRS = [set(q) for q in itertools.combinations("WUBRG", 2)]
TAKEN = range(38)


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def rate(card):
    return card.get("deck_colors", {}).get("All Decks", {}).get("gihwr") or 0


def one(folder):
    cards = {c["name"].split(" // ")[0]: c for c in read(f"{folder}/ratings_a.json.gz")["card_ratings"].values()}
    rates = [rate(c) for c in cards.values() if rate(c)]
    mean, sd = st.fmean(rates), st.pstdev(rates)
    out = {t: [] for t in TAKEN}
    for d in read(f"{folder}/drafts.json.gz")[:1000]:
        if len(d["picks"]) < 39:
            continue
        seq = [(i, (rate(c) - mean) / sd, set(c["colors"])) for i, p in enumerate(d["picks"])
               if (c := cards.get(p[2].split(" // ")[0])) and "Land" not in c["types"] and rate(c)]
        decks = (sorted((x for x in seq if x[2] <= q), key=lambda x: -x[1])[:23] for q in PAIRS)
        deck = max(decks, key=lambda v: sum(x[1] + 3 for x in v))
        for t in TAKEN:
            later = [z for i, z, _ in deck if i > t]
            if later:
                held = max(sum(x[0] < t and x[1] > 0 and x[2] <= q for x in seq) for q in PAIRS)
                out[t].append((st.fmean(later), len(later), held))
    return {t: np.array(v).reshape(-1, 3) for t, v in out.items()}


def main():
    root = sys.argv[1]
    with ProcessPoolExecutor(5) as ex:
        res = list(ex.map(one, [f"{root}/{s}/{s}" for s in sorted(os.listdir(root))]))
    print("| taken | slots empty | rating of what fills them | above-average cards in the best pair | level per card more | r | by set |\n" + "|---" * 7 + "|")
    for t in TAKEN:
        d = np.vstack([r[t] for r in res])
        sets = [np.average(r[t][:, 0], weights=r[t][:, 1]) for r in res if len(r[t])]
        slope = f"{np.polyfit(d[:, 2], d[:, 0], 1, w=np.sqrt(d[:, 1]))[0]:.3f} | {np.corrcoef(d[:, 0], d[:, 2])[0, 1]:.2f}" if t else "- | -"
        print(f"| {t} | {d[:, 1].mean():.1f} | {np.average(d[:, 0], weights=d[:, 1]):+.2f} | {d[:, 2].mean():.2f} | {slope} | {min(sets):+.2f} to {max(sets):+.2f} |")


if __name__ == "__main__":
    main()
