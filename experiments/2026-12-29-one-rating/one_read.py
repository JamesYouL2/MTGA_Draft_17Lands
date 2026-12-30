"""What a set's own game results say the arms' decks are worth, by graders that see both kinds of fit (PROTOCOL.md).

Same arguments and method as ../2026-12-29-pair-value/pair_read.py. Facts and names have two more deck facts, pair_fit and trio_fit,
and luck adds what each is worth. So neither kind of fit is graded by a measure made for the other.
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
sys.path.insert(0, HERE)
import one_fit  # noqa: E402
import pair_read  # noqa: E402

lean_read, set_read, pair_fit = pair_read.lean_read, pair_read.set_read, pair_read.pair_fit
PAIRS = (("one-rating", "shipped"), ("one-rating-trios", "shipped"), ("deck-score", "shipped"), ("one-rating", "deck-score"),
         ("one-rating-trios", "one-rating"), ("gihwr-only", "shipped"))
lean_read.PAIRS = set_read.PAIRS = PAIRS
KINDS = ("pair_fit", "trio_fit")
TABLES, SPELL, RATINGS = {}, None, {}  # (half, kind): table() over the graders' card names; which of those are spells
SHARE, SLOPES = {}, []


def ready(names):
    global SPELL
    for h, cards in RATINGS.items():
        full = {}
        for c in cards:
            for n in (c["name"].split(" // ")[0], c["name"]):
                full.setdefault(n, c)
        look = [full.get(n) or full.get(n.split(" // ")[0]) for n in names]
        for kind, fit in zip(KINDS, one_fit.FITS):
            fits = fit(cards)
            TABLES[h, kind] = pair_fit.table({n: fits.get(c["name"], {}) for n, c in zip(names, look) if c}, names)
        SPELL = np.array([bool(c) and "Land" not in c["types"] for c in look])


def mean_fits(cards, colors, h):
    """(decks, kinds): the mean fit of each deck's spells to its two colors, on half h's ratings."""
    column = [pair_fit.PAIRS.index(k) if (k := pair_fit.in_order(c)) else len(pair_fit.PAIRS) for c in colors]
    spells = cards * SPELL
    return np.column_stack([(spells * TABLES[h, kind].T[column]).sum(1) for kind in KINDS]) / np.maximum(1, spells.sum(1))[:, None]


class Decks(pair_read.Decks.__mro__[1]):
    def __init__(self, path):
        super().__init__(path)
        ready(self.card_names)
        fit = np.zeros((len(self.half), len(KINDS)))
        for h in (1, 2):
            at = np.flatnonzero(self.half == h)
            for i in range(0, len(at), 20000):
                ix = at[i : i + 20000]
                fit[ix] = mean_fits(self.cards[ix], self.colors[ix], 3 - h)
        self.names, self.facts = self.names + list(KINDS), np.column_stack([self.facts, fit])


def simulated(D, apps, units, deck_facts):
    out = pair_read.BASE_SIMULATED(D, apps, units, lambda *a: (f := deck_facts(*a)) and {**f, **dict.fromkeys(KINDS, 0.0)})
    for decks in out.values():
        for i, d in enumerate(decks):
            if d:
                d[0][-len(KINDS):] = mean_fits(d[2][None], [d[1]], set_read.half(units[i][0]))[0].tolist()
    return out


def luck_reading(units, prep, ratings):
    """pair_read.luck_reading with two kinds of fit."""
    z = np.load(os.path.join(prep, "luck_two.npz"))
    m2 = len(KINDS)
    pick = {h: {c["name"]: c for c in ratings[h] if "Land" not in c["types"]} for h in (1, 2)}
    parts, deals, slopes = {p: [] for p in PAIRS}, [], []
    SLOPES[:] = z["alone"].tolist()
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
        fits = [pair_fit.table(fit(ratings[h]), spells) for fit in one_fit.FITS]
        us = [a for u, a in units if set_read.half(u) == h]
        M, F = {}, {}
        for arm in {a for p in PAIRS for a in p}:
            m = M[arm] = np.zeros((len(us), len(spells)))
            for i, a in enumerate(us):
                for n, k in a[arm]["cards"].items():
                    if n in row:
                        m[i, row[n]] += k
            column = pair_fit.deck_pairs(m, colors)
            F[arm] = np.column_stack([(m * t.T[column]).sum(1) for t in fits])
        for deal in range(int(z["deals"]) + 1):
            v, C = z[f"v{3 - h}_{deal}"], z[f"C{3 - h}_{deal}"].astype(float)
            b, c, S = v[-m2:], C[:-m2, -m2:][keep], C[-m2:, -m2:]
            worth, V, g, H = pair_read.predicted(v[:-m2][keep], C[:-m2, :-m2][np.ix_(keep, keep)], X, at)
            if deal == 0:
                slopes.append(float(g[1]))
            for p in PAIRS:
                d, f = M[p[0]] - M[p[1]], F[p[0]] - F[p[1]]
                m, fm = d.mean(axis=0), f.mean(axis=0)
                total, var = float(m @ worth + fm @ b), float(m @ V @ m + fm @ S @ fm + 2 * (m @ (H @ c)) @ fm)
                if deal == 0:
                    parts[p].append((len(us), total, var, d @ worth + f @ b, fm, float(fm @ b)))
                elif p in PAIRS[:2]:
                    deals.append(float(total / np.sqrt(var)))
    out = {}
    for p, hs in parts.items():
        n, each = sum(x[0] for x in hs), np.concatenate([x[3] for x in hs])
        name = " - ".join(p)
        out[name] = [sum(x[0] * x[1] for x in hs) / n, float(np.sqrt(sum((x[0] / n) ** 2 * x[2] for x in hs) + each.var(ddof=1) / n))]
        SHARE[name] = {**{k: float(sum(x[0] * x[4][j] for x in hs) / n) for j, k in enumerate(KINDS)}, "worth": sum(x[0] * x[5] for x in hs) / n}
    return out, deals, slopes


set_read.Decks, set_read.simulated, lean_read.luck_reading = Decks, simulated, luck_reading


def main():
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
    out["fit slope"] = [half[0] for half in SLOPES]   # the pair's own fit alone: pair_report's check
    out["trio slope"] = [half[1] for half in SLOPES]
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
