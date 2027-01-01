"""What a set's own game results say the drafters' decks are worth, with colors paid for (PROTOCOL.md).

Same arguments and method as ../2026-12-29-one-rating/one_read.py, with two changes:
- luck also charges a deck for the spells its colors strand, for its tapped lands and for the extra mulligans, at mana_fit.py's prices from
  the half of the drafts the advisor did NOT see. The spells' own worth is fit beside those prices.
- facts and names are checked on players' decks of two and of three colors apart: fit on one half's games, tried on the other's.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-one-rating"))
sys.path.insert(0, HERE)
import mana_fit  # noqa: E402
import one_read  # noqa: E402

lean_read, set_read, pair_fit = one_read.lean_read, one_read.set_read, one_read.pair_fit
PAIRS = (("three", "two"), ("free", "two"), ("three", "shipped"), ("free", "shipped"), ("two", "shipped"), ("gihwr-only", "shipped"))
one_read.PAIRS = lean_read.PAIRS = set_read.PAIRS = PAIRS
SHUFFLES = 200
PARTS = ("spells", "fit", "stranded", "tapped", "mulligans")
SHARE, MANA = {}, {}
EACH = {}  # {pair of arms: {unit: (points, those of them for stranded spells)}}
KINDS_OF_DECK = {"two colors": lambda off: off == 0, "three colors": lambda off: off >= 4}


def deck_costs(decks, of, price):
    """For each deck {name: copies}: what it strands in an average opening hand, by the end, its tapped lands seen, and what it strands in
    seven random cards."""
    names = sorted({n for d in decks for n in d})
    cards, at = mana_fit.Cards(names, of), {n: j for j, n in enumerate(names)}
    rows = np.zeros((len(decks), len(names)), int)
    for i, d in enumerate(decks):
        for n, k in d.items():
            rows[i, at[n]] = k
    old, mana_fit.SHUFFLES = mana_fit.SHUFFLES, SHUFFLES
    try:
        T = np.array([cards.table(r, np.random.default_rng(0)) for r in rows])
    finally:
        mana_fit.SHUFFLES = old
    lands = float(np.arange(len(price["seen"][0])) @ np.array(price["seen"][0]))
    tapped = rows[:, cards.tapped].sum(1) / np.maximum(1, rows[:, cards.land].sum(1)) * lands
    return np.column_stack([mana_fit.expected(T, price["hand"]), mana_fit.expected(T, price["seen"]), tapped,
                            mana_fit.expected(T, price["random"])])


def luck_reading(units, prep, ratings):
    """one_read.luck_reading with the three costs beside the two kinds of fit, and mulligans at their average price."""
    z = np.load(os.path.join(prep, "mana.npz"))
    with open(os.path.join(prep, "mana.json"), encoding="utf-8") as f:
        prices = json.load(f)
    MANA.update(prices)
    extra = len(one_read.KINDS) + len(mana_fit.COSTS)
    arms = sorted({a for p in PAIRS for a in p})
    parts, deals, slopes = {p: [] for p in PAIRS}, [], []
    for h in (1, 2):  # drafted on half h's ratings, worth from the other half's games
        price = prices[str(3 - h)]
        of = {c["name"]: c for c in ratings[h]}
        pick = {n: c for n, c in of.items() if "Land" not in c["types"]}
        overall = {n: pair_fit.stat(c, "All Decks")[0] or float((c["deck_colors"].get("All Decks") or {}).get("gihwr_estimate") or 0)
                   for n, c in pick.items()}
        mean = np.mean([r for r in overall.values() if r])
        spells = [n for n, r in overall.items() if r]
        row = {n: i for i, n in enumerate(spells)}
        X = np.array([[1, overall[n] - mean] + lean_read.kinds(pick[n]) for n in spells], float)
        names = [str(n) for n in z[f"names{3 - h}"]]
        keep = np.array([n in row for n in names])
        at = np.array([row[n] for n in names if n in row])
        colors = np.array([[c in (pick[n].get("colors") or []) for c in "WUBRG"] for n in spells])
        fits = [pair_fit.table(fit(ratings[h]), spells) for fit in one_read.one_fit.FITS]
        us, ids = [a for u, a in units if set_read.half(u) == h], [u for u, _ in units if set_read.half(u) == h]
        M, F, mull = {}, {}, {}
        for arm in arms:
            m = M[arm] = np.zeros((len(us), len(spells)))
            for i, a in enumerate(us):
                for n, k in a[arm]["cards"].items():
                    if n in row:
                        m[i, row[n]] += k
            column = pair_fit.deck_pairs(m, colors)
            costs = deck_costs([a[arm]["cards"] for a in us], of, price)
            F[arm] = np.column_stack([*((m * t.T[column]).sum(1) for t in fits), costs[:, :3]])
            mull[arm] = costs[:, 3] * price["mulligans"][0] * price["mulligans"][1]
        for deal in range(int(z["deals"]) + 1):
            v, C = z[f"v{3 - h}_{deal}"], z[f"C{3 - h}_{deal}"].astype(float)
            b, c, S = v[-extra:], C[:-extra, -extra:][keep], C[-extra:, -extra:]
            worth, V, g, H = one_read.pair_read.predicted(v[:-extra][keep], C[:-extra, :-extra][np.ix_(keep, keep)], X, at)
            if deal == 0:
                slopes.append(float(g[1]))
            for p in PAIRS:
                d, f = M[p[0]] - M[p[1]], F[p[0]] - F[p[1]]
                m, fm, gone = d.mean(axis=0), f.mean(axis=0), mull[p[0]] - mull[p[1]]
                total, var = float(m @ worth + fm @ b), float(m @ V @ m + fm @ S @ fm + 2 * (m @ (H @ c)) @ fm)
                if deal == 0:
                    each = d @ worth + f @ b + gone
                    EACH.setdefault(" - ".join(p), {}).update(zip(ids, zip(each.tolist(), (f[:, 2:4] @ b[2:4]).tolist())))
                    share = (m @ worth, fm[:2] @ b[:2], fm[2:4] @ b[2:4], fm[4] * b[4], gone.mean())
                    parts[p].append((len(us), total + gone.mean(), var, each, [float(x) for x in share]))
                elif p == PAIRS[0]:
                    deals.append(float(total / np.sqrt(var)))
    out = {}
    for p, hs in parts.items():
        n, each, name = sum(x[0] for x in hs), np.concatenate([x[3] for x in hs]), " - ".join(p)
        out[name] = [sum(x[0] * x[1] for x in hs) / n, float(np.sqrt(sum((x[0] / n) ** 2 * x[2] for x in hs) + each.var(ddof=1) / n))]
        SHARE[name] = {k: float(sum(x[0] * x[4][j] for x in hs) / n) for j, k in enumerate(PARTS)}
    return out, deals, slopes


lean_read.luck_reading = luck_reading


def misses(D, kind):
    """{kind of deck: [points that players' decks won beyond the grader's prediction, SE, games]}, each half predicted from the other."""
    from games_fit import expit

    v, off, out = set_read.View(D, kind), D.facts[:, D.names.index("off2_spells")], {}
    slopes = {h: D.full_slopes(h, v.X, v.penalty(D, h)) for h in (1, 2)}
    rest = np.column_stack([np.ones(len(D.half)), D.player])
    k = v.X.shape[1]
    over, games = np.zeros(len(D.half)), D.cells[:, 1] + D.cells[:, 3]
    for h in (1, 2):
        at, b = D.half == 3 - h, slopes[h]
        eta = v.X[at] @ b[:k] + rest[at] @ b[k:-1]
        c = D.cells[at]
        over[at] = c[:, 0] - c[:, 1] * expit(eta + b[-1]) + c[:, 2] - c[:, 3] * expit(eta)
    for name, which in KINDS_OF_DECK.items():
        at = which(off)
        n = games[at].sum()
        by = np.bincount(D.draft[at], over[at] - games[at] * over[at].sum() / n)
        out[name] = [float(100 * over[at].sum() / n), float(100 * np.sqrt((by * by).sum()) / n), int(n)]
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("--set", "--prep", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--smoke", action="store_true")
    a, _ = ap.parse_known_args()
    os.environ["SET"] = a.set
    one_read.main()
    D = set_read.Decks(os.path.join(a.prep, "decks.npz"))
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    out["misses"] = {kind: misses(D, kind) for kind in set_read.GRADERS}
    out["luck parts"], out["prices"] = {} if a.smoke else SHARE, MANA
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
