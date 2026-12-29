"""What a set's own game results say the arms' decks are worth, by graders that see fit to a color pair (PROTOCOL.md).

Same arguments and method as ../2026-12-29-lean-and-rarity/lean_read.py, with two changes:
- facts and names have one more deck fact, pair_fit: the mean fit (pair_fit.py) of the deck's spells to its two colors;
- luck adds up the cards' worth and what their fit is worth, both by the luck of the draw.
A deck's fit always comes from the half its game results are NOT in. The advisor drafts with that half too, so a card that
only looked good in a pair by luck gains nothing here.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
sys.path.insert(0, HERE)
import lean_read  # noqa: E402
import pair_fit  # noqa: E402

set_read = lean_read.set_read
PAIRS = (("pair-picks", "shipped"), ("pair-picks-and-deck", "shipped"), ("pair-picks-and-deck", "pair-picks"), ("gihwr-only", "shipped"))
lean_read.PAIRS = set_read.PAIRS = PAIRS
BASE_SIMULATED = set_read.simulated
TABLES, SPELL = {}, None  # half: table() over a grader's card names; which of those are spells


def ready(ratings, names):
    """Line the two halves' fits up with the graders' card names."""
    global SPELL
    for h, cards in ratings.items():
        full = {}
        for c in cards:
            for n in (c["name"].split(" // ")[0], c["name"]):
                full.setdefault(n, c)
        fits = pair_fit.fit(cards)
        look = [full.get(n) or full.get(n.split(" // ")[0]) for n in names]
        TABLES[h] = pair_fit.table({n: fits.get(c["name"], {}) for n, c in zip(names, look) if c}, names)
        SPELL = np.array([bool(c) and "Land" not in c["types"] for c in look])


def mean_fit(cards, colors, h):
    """A row of card counts for each deck: the mean fit of its spells to its two colors, on half h's ratings."""
    column = [pair_fit.PAIRS.index(k) if (k := pair_fit.in_order(c)) else len(pair_fit.PAIRS) for c in colors]
    spells = cards * SPELL
    return (spells * TABLES[h].T[column]).sum(1) / np.maximum(1, spells.sum(1))


class Decks(set_read.Decks):
    """The drafters' decks, with pair_fit among their facts."""

    def __init__(self, path):
        super().__init__(path)
        ready(RATINGS, self.card_names)
        fit = np.zeros(len(self.half))
        for h in (1, 2):
            at = np.flatnonzero(self.half == h)
            for i in range(0, len(at), 20000):
                ix = at[i : i + 20000]
                fit[ix] = mean_fit(self.cards[ix], self.colors[ix], 3 - h)
        self.names, self.facts = self.names + ["pair_fit"], np.column_stack([self.facts, fit])


def simulated(D, apps, units, deck_facts):
    out = BASE_SIMULATED(D, apps, units, lambda *a: (f := deck_facts(*a)) and {**f, "pair_fit": 0.0})
    for arm, decks in out.items():
        for i, d in enumerate(decks):
            if d:
                d[0][-1] = float(mean_fit(d[2][None], [d[1]], set_read.half(units[i][0]))[0])
    return out


set_read.Decks, set_read.simulated = Decks, simulated
RATINGS = {}


def predicted(v, C, X, at):
    """lean_read.predicted's worth, covariance and slopes, and the matrix that takes v to the worth."""
    se2, tau2, x = np.diag(C).astype(float), 0.0, X[at]
    for _ in range(100):
        w = 1 / (se2 + tau2)
        G = np.linalg.pinv(x.T @ (x * w[:, None]), hermitian=True) @ (x * w[:, None]).T
        r = v - x @ (G @ v)
        new = max(0.0, tau2 + ((w * r * r).sum() - (len(v) - x.shape[1])) / w.sum())
        if abs(new - tau2) < 1e-9:
            break
        tau2 = new
    k = tau2 / (se2 + tau2)
    H = X @ G
    H[at] += k[:, None] * (np.eye(len(v)) - x @ G)
    left = np.full(len(X), tau2)
    left[at] = tau2 * (1 - k)
    return H @ v, H @ C @ H.T + np.diag(left), G @ v, H


def luck_reading(units, prep, ratings):
    """lean_read.luck_reading, with the fit's worth in the total. SHARE keeps the two parts."""
    z = np.load(os.path.join(prep, "luck_pair.npz"))
    pick = {h: {c["name"]: c for c in ratings[h] if "Land" not in c["types"]} for h in (1, 2)}
    parts, deals, slopes = {p: [] for p in PAIRS}, [], []
    for h in (1, 2):  # drafted on half h's ratings, worth from the other half's games
        overall = {n: pair_fit.stat(c, "All Decks")[0] or float((c["deck_colors"].get("All Decks") or {}).get("gihwr_estimate") or 0)
                   for n, c in pick[h].items()}
        mean = np.mean([r for r in overall.values() if r])
        spells = [n for n, r in overall.items() if r]
        row = {n: i for i, n in enumerate(spells)}
        X = np.array([[1, overall[n] - mean] + lean_read.kinds(pick[h][n]) for n in spells], float)
        names = [str(n) for n in z[f"names{3 - h}"]]
        keep = np.array([n in row for n in names])
        at = np.array([row[n] for n in names if n in row])
        colors = np.array([[c in (pick[h][n].get("colors") or []) for c in "WUBRG"] for n in spells])
        fit = pair_fit.table(pair_fit.fit(ratings[h]), spells)
        us = [a for u, a in units if set_read.half(u) == h]
        M, F = {}, {}
        for arm in {a for p in PAIRS for a in p}:
            m = M[arm] = np.zeros((len(us), len(spells)))
            for i, a in enumerate(us):
                for n, k in a[arm]["cards"].items():
                    if n in row:
                        m[i, row[n]] += k
            F[arm] = (m * fit.T[pair_fit.deck_pairs(m, colors)]).sum(1)
        for deal in range(int(z["deals"]) + 1):
            v, C = z[f"v{3 - h}_{deal}"], z[f"C{3 - h}_{deal}"].astype(float)
            b, c, s2 = v[-1], C[:-1, -1][keep], C[-1, -1]
            worth, V, g, H = predicted(v[:-1][keep], C[:-1, :-1][np.ix_(keep, keep)], X, at)
            if deal == 0:
                slopes.append([float(g[1]), float(b), float(s2 ** 0.5)])
            for p in PAIRS:
                d, f = M[p[0]] - M[p[1]], F[p[0]] - F[p[1]]
                m, fm = d.mean(axis=0), f.mean()
                var = float(m @ V @ m + fm * fm * s2 + 2 * fm * (m @ (H @ c)))
                if deal == 0:
                    parts[p].append((len(us), float(m @ worth + fm * b), var, d @ worth + f * b, float(fm * b), float(fm)))
                elif p in PAIRS[:2]:
                    deals.append(float((m @ worth + fm * b) / np.sqrt(var)))
    out = {}
    for p, hs in parts.items():
        n, each = sum(x[0] for x in hs), np.concatenate([x[3] for x in hs])
        name = " - ".join(p)
        out[name] = [sum(x[0] * x[1] for x in hs) / n, float(np.sqrt(sum((x[0] / n) ** 2 * x[2] for x in hs) + each.var(ddof=1) / n))]
        SHARE[name] = {"fit": sum(x[0] * x[4] for x in hs) / n, "points of fit": sum(x[0] * x[5] for x in hs) / n}
    SLOPES[:] = slopes
    return out, deals, [s[0] for s in slopes]


SHARE, SLOPES = {}, []
lean_read.luck_reading = luck_reading


def main():
    import argparse
    import gzip
    import json

    ap = argparse.ArgumentParser()
    for k in ("--prep", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--smoke", action="store_true")
    a, _ = ap.parse_known_args()
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(a.prep, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            RATINGS[h] = list(json.load(f)["card_ratings"].values())
    lean_read.main()
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    out["fit share"] = {} if a.smoke else SHARE
    out["fit slope"] = [s[1:] for s in SLOPES]
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
