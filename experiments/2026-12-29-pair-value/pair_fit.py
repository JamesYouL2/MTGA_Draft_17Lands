"""How much better or worse a card does in a color pair than overall, less what the pair does for every card.

    python pair_fit.py --set NEO --games games.csv.gz --prep prep/NEO --deals 4

fit(): {(card, pair): points of GIH WR}. A pair's rate less the overall rate, less the pair's own average of that over
copies seen, pulled to 0 by few games as the app pulls pair rates (n / (n + 1000)). So a strong pair lifts no card.

As a script it adds to PREP/luck_pair.npz each spell's worth by the luck of the draw with one more number fit beside
them: what a point of fit() in the deck's own colors is worth a copy. A half's games use the OTHER half's fit(), the one
the advisor drafts with.
"""

import argparse
import csv
import gzip
import json
import os
import sys
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("BlindSpots", "Experiments"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", p))

PAIRS = ["".join(p) for p in combinations("WUBRG", 2)]
GAMES = 1000.0  # src.card_utils.PAIR_RATE_GAMES
LEAST = 200     # games in hand, over a pair's cards, for the pair to have an average


def stat(card, colors):
    """(GIH WR, copies seen) of a card in decks of these colors."""
    s = (card.get("deck_colors") or {}).get(colors) or {}
    n = s.get("samples")
    return float(s.get("gihwr") or 0), float((s.get("gih") if n is None else n) or 0)


def fit(cards):
    """{name: {pair: points}} for the spells with a rate of their own."""
    spells = [c for c in cards if "Land" not in (c.get("types") or [])]
    out = {}
    for pair in PAIRS:
        rows = [(c["name"], stat(c, pair), stat(c, "All Decks")[0]) for c in spells]
        rows = [(name, rate - overall, n) for name, (rate, n), overall in rows if rate and overall and n]
        seen = sum(n for *_, n in rows)
        if seen < LEAST:
            continue
        level = sum(d * n for _, d, n in rows) / seen
        for name, d, n in rows:
            out.setdefault(name, {})[pair] = n / (n + GAMES) * (d - level)
    return out


def in_order(colors):
    """A pair as the ratings write it ("UB"), or "" if these aren't two colors."""
    key = "".join(c for c in "WUBRG" if c in colors)
    return key if len(key) == 2 else ""


def table(fits, names):
    """(card, pair) points; the last column is for a deck of no known pair."""
    t = np.zeros((len(names), len(PAIRS) + 1))
    for i, n in enumerate(names):
        for pair, x in fits.get(n, {}).items():
            t[i, PAIRS.index(pair)] = x
    return t


def deck_pairs(deck, colors):
    """The column of table() for each deck: its two most-played colors, a card counted for each of its colors."""
    n = deck.astype(np.float32) @ colors.astype(np.float32)
    top = np.sort(np.argsort(-n, axis=1, kind="stable")[:, :2], axis=1)
    index = np.full((5, 5), len(PAIRS))
    for j, (a, b) in enumerate(combinations(range(5), 2)):
        index[a, b] = j
    second = np.sort(n, axis=1)[:, -2]
    return np.where(second > 0, index[top[:, 0], top[:, 1]], len(PAIRS))


def values(d, at, points, pair):
    """luck.values with a last entry: what a point of the card's fit to the deck's pair is worth, a copy.
    (names, values, covariance)."""
    import luck

    at = np.where(at)[0]
    at = at[np.argsort(d["draft"][at], kind="stable")]
    own = np.where(d["opening_hand"][at].sum(0) >= luck.LEAST)[0]
    J = len(own) + 1            # the last card column is all the thin cards
    y = luck.noise_cut(d, at)

    def columns(ix):
        deck, hand, draw = (d[k][ix] for k in luck.KINDS)
        f = points.T[pair[ix]]
        parts = []
        for e in (luck.excess(hand, deck), luck.excess(draw, deck - hand)):
            parts.append(np.column_stack([e[:, own], e.sum(1) - e[:, own].sum(1), (e * f).sum(1)]))
        return np.hstack(parts).astype(np.float64)

    p = 2 * (J + 1)
    A, c = np.zeros((p, p)), np.zeros(p)
    for i in range(0, len(at), luck.CHUNK):
        x = columns(at[i : i + luck.CHUNK])
        A += x.T @ x
        c += x.T @ y[i : i + luck.CHUNK]
    inv = np.linalg.pinv(A, rcond=1e-9, hermitian=True)
    b = inv @ c
    who = np.unique(d["draft"][at], return_inverse=True)[1]  # at is in draft order
    B, left, last = np.zeros((p, p)), np.zeros(p), -1
    for i in range(0, len(at), luck.CHUNK):
        ix, w = at[i : i + luck.CHUNK], who[i : i + luck.CHUNK]
        x = columns(ix)
        first = np.r_[0, np.flatnonzero(np.diff(w)) + 1]
        sums = np.add.reduceat(x * (y[i : i + luck.CHUNK] - x @ b)[:, None], first, axis=0)
        if w[0] == last:
            sums[0] += left
        else:
            B += np.outer(left, left)
        left, last, sums = sums[-1], w[-1], sums[:-1]
        B += sums.T @ sums
    B += np.outer(left, left)
    copies = d["deck"][at].sum()
    po = d["opening_hand"][at].sum() / copies
    pd = d["drawn"][at].sum() / copies / (1 - po)
    L = 100 * np.hstack([po * np.eye(J + 1), pd * np.eye(J + 1)])
    v, C = L @ b, L @ (inv @ B @ inv) @ L.T
    w = d["deck"][at].sum(0).astype(float)
    w = np.r_[w[own], w.sum() - w[own].sum()]
    M = np.eye(J + 1)
    M[:J, :J] -= np.outer(np.ones(J), w / w.sum())  # only differences between cards are known; the fit's worth is as it is
    v, C = M @ v, M @ C @ M.T
    keep = np.r_[np.arange(J - 1), J]
    return [d["names"][j] for j in own], v[keep], C[np.ix_(keep, keep)]


def main(argv=None):
    import luck
    from ratings import DumpNames, half

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--set", "--games", "--prep"):
        ap.add_argument(k, required=True)
    ap.add_argument("--deals", type=int, default=4)
    a = ap.parse_args(argv)
    csv.field_size_limit(1 << 30)
    cards = {}
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(a.prep, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            cards[h] = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
    front = DumpNames()
    for n in cards[1]:
        front.setdefault(n.split(" // ")[0], n)
        front.setdefault(n, n)
    with gzip.open(a.games, "rt", encoding="utf-8", newline="") as f:
        dump = [h[5:] for h in next(csv.reader([f.readline()])) if h.startswith("deck_")]
    full = {n: front.get(n) for n in dump}
    d = luck.read_games(a.games, {n for n, m in full.items() if m and "Land" not in cards[1][m]["types"]})
    d["names"] = [full[n] for n in d["names"]]
    colors = np.array([[c in (cards[1][n].get("colors") or []) for c in "WUBRG"] for n in d["names"]])
    pair = np.concatenate([deck_pairs(d["deck"][i : i + luck.CHUNK], colors) for i in range(0, len(d["won"]), luck.CHUNK)])
    ids, at = np.unique(d["draft"], return_inverse=True)
    halves, ok = np.array([half(i) for i in ids])[at], luck.usable(d)
    points = {h: table(fit(cards[3 - h].values()), d["names"]) for h in (1, 2)}
    won, out = d["won"].copy(), {}
    for deal in range(a.deals + 1):
        if deal:
            d["won"] = np.random.default_rng(deal).permutation(won)
        for h in (1, 2):
            names, v, C = values(d, ok & (halves == h), points[h], pair)
            out.update({f"names{h}": np.array(names), f"v{h}_{deal}": v, f"C{h}_{deal}": C})
    np.savez_compressed(os.path.join(a.prep, "luck_pair.npz"), deals=a.deals, **out)
    print(f"{a.set}: {int(ok.sum()):,} games; a point of fit to the pair is worth a copy, by half: "
          + ", ".join(f"{out[f'v{h}_0'][-1]:+.3f} ({out[f'C{h}_0'][-1, -1] ** 0.5:.3f})" for h in (1, 2)))


if __name__ == "__main__":
    main()
