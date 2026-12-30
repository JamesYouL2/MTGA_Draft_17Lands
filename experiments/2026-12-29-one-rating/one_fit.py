"""A card's fit to a color pair from every deck that holds both colors, three-color decks too, and what each kind of fit is worth.

    python one_fit.py --set KTK --games games.csv.gz --prep prep/KTK --deals 4

trio_fit() is ../2026-12-29-pair-value/pair_fit.py's fit() on the pooled rates of the pair and the three-color combinations
around it. As a script it writes PREP/luck_two.npz: each spell's worth by the luck of the draw, with two more numbers beside
them, a point of the pair's own fit and a point of trio fit. Method as in pair_fit.py.
"""

import argparse
import csv
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
import pair_fit  # noqa: E402  (puts Tools on the path)


def around(pair):
    """The pair and the three-color combinations that hold it, as the ratings write them."""
    return [pair] + ["".join(c for c in "WUBRG" if c in pair + third) for third in "WUBRG" if third not in pair]


def pooled(card, pair):
    """The card with one rate for the pair: over every deck of one to three colors that holds both."""
    rows = [pair_fit.stat(card, k) for k in around(pair)]
    rows = [(rate, n) for rate, n in rows if rate and n]
    n = sum(n for _, n in rows)
    return {"gihwr": sum(rate * k for rate, k in rows) / n, "samples": n} if n else {}


def trio_fit(cards):
    """{name: {pair: points}}, like pair_fit.fit."""
    return pair_fit.fit([{**c, "deck_colors": {"All Decks": (c.get("deck_colors") or {}).get("All Decks") or {},
                                               **{p: pooled(c, p) for p in pair_fit.PAIRS}}} for c in cards])


FITS = (pair_fit.fit, trio_fit)


def values(d, at, tables, pair):
    """pair_fit.values with an entry at the end for each of tables."""
    import luck

    at = np.where(at)[0]
    at = at[np.argsort(d["draft"][at], kind="stable")]
    own = np.where(d["opening_hand"][at].sum(0) >= luck.LEAST)[0]
    J, m = len(own) + 1, len(tables)
    y = luck.noise_cut(d, at)

    def columns(ix):
        deck, hand, draw = (d[k][ix] for k in luck.KINDS)
        parts = []
        for e in (luck.excess(hand, deck), luck.excess(draw, deck - hand)):
            parts.append(np.column_stack([e[:, own], e.sum(1) - e[:, own].sum(1), *((e * t.T[pair[ix]]).sum(1) for t in tables)]))
        return np.hstack(parts).astype(np.float64)

    p = 2 * (J + m)
    A, c = np.zeros((p, p)), np.zeros(p)
    for i in range(0, len(at), luck.CHUNK):
        x = columns(at[i : i + luck.CHUNK])
        A += x.T @ x
        c += x.T @ y[i : i + luck.CHUNK]
    inv = np.linalg.pinv(A, rcond=1e-9, hermitian=True)
    b = inv @ c
    who = np.unique(d["draft"][at], return_inverse=True)[1]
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
    L = 100 * np.hstack([po * np.eye(J + m), pd * np.eye(J + m)])
    v, C = L @ b, L @ (inv @ B @ inv) @ L.T
    w = d["deck"][at].sum(0).astype(float)
    w = np.r_[w[own], w.sum() - w[own].sum()]
    M = np.eye(J + m)
    M[:J, :J] -= np.outer(np.ones(J), w / w.sum())
    v, C = M @ v, M @ C @ M.T
    keep = np.r_[np.arange(J - 1), J : J + m]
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
    pair = np.concatenate([pair_fit.deck_pairs(d["deck"][i : i + luck.CHUNK], colors) for i in range(0, len(d["won"]), luck.CHUNK)])
    ids, at = np.unique(d["draft"], return_inverse=True)
    halves, ok = np.array([half(i) for i in ids])[at], luck.usable(d)
    tables = {h: [pair_fit.table(fit(cards[3 - h].values()), d["names"]) for fit in FITS] for h in (1, 2)}
    won, out, alone = d["won"].copy(), {}, []
    for h in (1, 2):  # what each kind is worth without the other
        for t in tables[h]:
            _, v, C = values(d, ok & (halves == h), [t], pair)
            alone.append([v[-1], C[-1, -1] ** 0.5])
    for deal in range(a.deals + 1):
        if deal:
            d["won"] = np.random.default_rng(deal).permutation(won)
        for h in (1, 2):
            names, v, C = values(d, ok & (halves == h), tables[h], pair)
            out.update({f"names{h}": np.array(names), f"v{h}_{deal}": v, f"C{h}_{deal}": C})
    alone = np.array(alone).reshape(2, len(FITS), 2)  # half, kind, [worth, SE]
    np.savez_compressed(os.path.join(a.prep, "luck_two.npz"), deals=a.deals, alone=alone, **out)
    print(f"{a.set}: {int(ok.sum()):,} games; a point of fit is worth a copy, by half: "
          + "; ".join(f"{k} " + ", ".join(f"{b:+.3f} ({s:.3f})" for b, s in alone[:, j]) for j, k in enumerate(("pair", "trio"))))


if __name__ == "__main__":
    main()
