"""What a color pair's own strength is worth to players' decks beyond what the deck score already counts.

    python pair_level.py --src APP --set NEO --prep prep/NEO --out levels/NEO.json

A pair's strength is how much better its cards do in it than overall, on average over games in hand: the average that pair_fit.fit()
takes off each card. Players' wins are fit on their deck's score, its mean fit, the strength of its pair, its colors and lands, and
who played it. Strength and fit come from the half the deck's games are NOT in.
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for folder in ("2026-12-28-set-facts", "2026-12-29-pair-value"):
    sys.path.insert(0, os.path.join(HERE, "..", folder))
import games_fit  # noqa: E402
import pair_fit  # noqa: E402

REST = ("n_colors", "off2_spells", "duals", "lands")


def levels(cards):
    """{pair: points its cards do better in it than overall}. A pair with too few games has none."""
    out = {}
    for pair in pair_fit.PAIRS:
        rows = [(pair_fit.stat(c, pair), pair_fit.stat(c, "All Decks")[0]) for c in cards if "Land" not in (c.get("types") or [])]
        rows = [(rate - overall, n) for (rate, n), overall in rows if rate and overall and n]
        seen = sum(n for _, n in rows)
        if seen >= pair_fit.LEAST:
            out[pair] = sum(d * n for d, n in rows) / seen
    return out


def read(D, ratings):
    """(points of win rate, SEs) of a point of deck score, of mean fit and of the pair's strength."""
    fact = lambda n: D.facts[:, D.names.index(n)]  # noqa: E731
    column = np.array([pair_fit.PAIRS.index(k) if (k := pair_fit.in_order(c)) else len(pair_fit.PAIRS) for c in D.colors])
    fit, strength = np.zeros(len(column)), np.zeros(len(column))
    for h in (1, 2):
        cards = ratings[3 - h]
        full = {}
        for c in cards:
            for n in (c["name"].split(" // ")[0], c["name"]):
                full.setdefault(n, c)
        look, fits, by = [full.get(n) for n in D.card_names], pair_fit.fit(cards), levels(cards)
        table = pair_fit.table({n: fits.get(c["name"], {}) for n, c in zip(D.card_names, look) if c}, D.card_names)
        spell = np.array([bool(c) and "Land" not in c["types"] for c in look])
        at = np.flatnonzero(D.half == h)
        strength[at] = np.array([by.get(p, 0.0) for p in pair_fit.PAIRS] + [0.0])[column[at]]
        for i in range(0, len(at), 20000):
            ix = at[i : i + 20000]
            deck = D.cards[ix] * spell
            fit[ix] = (deck * table.T[column[ix]]).sum(1) / np.maximum(1, deck.sum(1))
    ok = (column < len(pair_fit.PAIRS)) & (fact("n_colors") <= 3)
    X = np.column_stack([fact("score"), fit, strength] + [fact(n) for n in REST])
    b, var = np.zeros(3), np.zeros(3)
    for h in (1, 2):
        slopes, V, p = D.fit(h, X, np.full(X.shape[1], 1e-3), only=ok)
        points = 100 * p * (1 - p)
        b += points * slopes[:3] / 2
        var += (points / 2) ** 2 * np.diag(V)[:3]
    return b.tolist(), np.sqrt(var).tolist()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--src", "--set", "--prep", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    sys.path.insert(0, os.path.abspath(a.src))
    import features

    ratings = {}
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(a.prep, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            ratings[h] = list(json.load(f)["card_ratings"].values())
    b, se = read(games_fit.Decks(os.path.join(a.prep, "decks.npz")), ratings)
    sd = features.App(os.path.join(a.prep, "ratings_a.json.gz")).metrics.get_metrics("All Decks", "gihwr")[1]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"set": a.set, "b": b, "se": se, "sd": float(sd)}, f)
    print(a.set, " ".join(f"{k} {x:+.2f} ({s:.2f})" for k, x, s in zip(("score", "fit", "strength"), b, se)))


if __name__ == "__main__":
    main()
