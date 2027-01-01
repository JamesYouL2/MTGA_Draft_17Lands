"""How much better must splash cards be than the cards they replace to pay for the splash? (PROTOCOL.md, "The exchange rate")

    python break_even.py read/ --datasets datasets/ --json out/break_even.json

For every splash deck: points of game win rate = worth x (GIH WR the splash adds, summed over its cards) - cost. One worth, and a cost for
each number of splash cards and of fixing cards. Break-even is cost / worth. The ranges come from drawing whole sets again, 2,000 times.
DATASETS/SET.json.gz are the site's card ratings: they turn SDs into points of GIH WR.
"""

import argparse
import glob
import gzip
import json
import os
import statistics

import numpy as np

FIXING = ((0, 1, "0 or 1"), (2, 2, "2"), (3, 99, "3 or more"))
SIZES = (1, 2, 3)
GRADERS = ("luck", "luck at 0.7", "names", "facts")
CHARGE = {"splash": 1.5, "splash_spells": 0.4, "missing_fixing": 2.5}   # deck_scorer.WEIGHTS
PER_SD = 12 / 23            # deck score points for a card one SD better, in a deck of 23 spells
LEAST, DRAWS = 200, 2000


def spread(path):
    """SD of GIH WR over a set's cards, as src.set_metrics has it."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        cards = json.load(f)["card_ratings"].values()
    return statistics.pstdev(r for c in cards if (r := float(((c.get("deck_colors") or {}).get("All Decks") or {}).get("gihwr") or 0)))


def cell(size, fixers):
    return SIZES.index(size) * len(FIXING) + next(i for i, (lo, hi, _) in enumerate(FIXING) if lo <= fixers <= hi)


def label(c):
    return SIZES[c // len(FIXING)], FIXING[c % len(FIXING)][2]


def charged(size, fixers):
    """What the deck score wants for this splash: points, and SDs of card quality summed over the splash cards."""
    points = CHARGE["splash"] + CHARGE["splash_spells"] * size + CHARGE["missing_fixing"] * max(0, 2 - fixers)
    return points, points / PER_SD


def sums(x, y, c, n):
    """X'X and X'y for y = worth * x - cost[c]."""
    X = np.zeros((len(x), n + 1))
    X[:, 0], X[np.arange(len(x)), 1 + c] = x, -1.0
    return X.T @ X, X.T @ y


def solve(A, b):
    return np.linalg.pinv(A, hermitian=True) @ b


def fit(x, y, c, sets, n, seed=0):
    """(worth, [cost of each cell]), and the same for each redraw of the sets."""
    parts = [sums(x[at], y[at], c[at], n) for s in np.unique(sets) for at in [sets == s]]
    A, b = np.array([p[0] for p in parts]), np.array([p[1] for p in parts])
    pick = np.random.default_rng(seed).multinomial(len(parts), np.full(len(parts), 1 / len(parts)), DRAWS)
    again = np.array([solve(np.tensordot(w, A, 1), w @ b) for w in pick])
    return solve(A.sum(0), b.sum(0)), again


def between(values):
    lo, hi = np.percentile(values, [2.5, 97.5])
    return float(lo), float(hi)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--datasets", required=True)
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    rows = []
    for path in sorted(glob.glob(os.path.join(a.folder, "**", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        if r["smoke"]:
            raise SystemExit("a smoke run has no reading")
        sd = spread(os.path.join(a.datasets, f"{r['set']}.json.gz"))
        rows += [(r["set"], sd, x) for x in r["splashes"]]
    sets, sd = np.array([s for s, _, _ in rows]), np.array([s for _, s, _ in rows])
    gain = np.array([r["gain"] for _, _, r in rows]) * sd
    c, n = np.array([cell(r["size"], r["fixers"]) for _, _, r in rows]), len(SIZES) * len(FIXING)
    y = {g: np.array([r[g] for _, _, r in rows]) for g in ("luck", "names", "facts")}
    y["luck at 0.7"] = y["luck"] - 0.3 * np.array([r["stranded"] for _, _, r in rows])
    usual, out = float(np.mean([s for s in {k: v for k, v in zip(sets, sd)}.values()])), {}
    print(f"{len(rows):,} splash decks. One SD is {usual:.1f} points of GIH WR.\n")
    for g in GRADERS:
        b, again = fit(gain, y[g], c, sets, n)
        lo, hi = between(again[:, 0])
        print(f"**{g}**: a point of GIH WR on one card is worth {b[0]:.3f} points of game win rate ({lo:.3f} to {hi:.3f})\n")
        print("| splash cards | fixers | decks | cost | needed in all, GIH WR | needed a card | the app asks, a card |\n|---|---|---|---|---|---|---|")
        for k in range(n):
            size, fix = label(k)
            at = c == k
            if at.sum() < LEAST:
                print(f"| {size} | {fix} | {at.sum():,} | too few | | | |")
                continue
            need = b[1 + k] / b[0]
            low, high = between(again[:, 1 + k] / again[:, 0])
            asks = np.mean([charged(size, r["fixers"])[1] * s for (_, s, r), t in zip(rows, at) if t]) / size
            print(f"| {size} | {fix} | {at.sum():,} | {b[1 + k]:.2f} | **{need:+.1f}** ({low:+.1f} to {high:+.1f}) | {need / size:+.1f} | {asks:.1f} |")
            out[f"{g}, {size}, {fix}"] = {"cost": float(b[1 + k]), "need": float(need), "range": [low, high], "app": float(asks * size)}
        out[g] = {"worth": float(b[0]), "range": [lo, hi]}
        print()
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
