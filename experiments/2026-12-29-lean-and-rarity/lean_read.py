"""What a set's own game results say the arms' decks are worth (PROTOCOL.md).

Same arguments and method as ../2026-12-28-set-facts/set_read.py, with two changes. The names grader also counts the
deck's spells of each color and rarity, so it can see a kind that wins more than its GIH WR says. And a third grader,
luck, adds up what the deck's spells are worth by the luck of the draw.
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-28-set-facts"))
import set_read  # noqa: E402

from arms_kinds import KINDS, kinds  # noqa: E402

LADDER = ("shipped", "no-deck-value", "no-pair-rate", "gihwr-only")
PAIRS = (("lean", "shipped"), ("correct", "shipped"), ("both", "shipped"), ("both", "lean"), ("both", "correct"),
         *zip(LADDER, LADDER[1:]), ("gihwr-only", "shipped"))
set_read.PAIRS = PAIRS
KIND_OF = {}  # {name or front face: its KINDS}


class View(set_read.View):
    """set_read's graders, names with the counts of each kind too."""

    def __init__(self, D, kind):
        super().__init__(D, kind)
        if kind == "names":
            self.K = np.array([KIND_OF.get(n, KIND_OF.get(n.split(" // ")[0], [0] * len(KINDS))) for n in D.card_names], np.float32)
            self.X = np.column_stack([self.X, D.cards @ self.K])
            self.ridge = np.r_[self.ridge, np.full(len(KINDS), set_read.FACT_RIDGE)]

    def of(self, facts, colors, cards):
        x = super().of(facts, colors, cards)
        return np.column_stack([x, cards @ self.K]) if self.kind == "names" else x


set_read.View = View


def predicted(names, v, C, X, at):
    """Every spell's worth and covariance: what its GIH WR and kinds predict, and part of the way from there to its own
    reading. X: a row for each spell; at: the rows of the spells read."""
    se2, tau2, x = np.diag(C).astype(float), 0.0, X[at]
    for _ in range(100):
        w = 1 / (se2 + tau2)
        # pinv: a kind with no spell read (rares in small sets) gets no credit of its own
        G = np.linalg.pinv(x.T @ (x * w[:, None]), hermitian=True) @ (x * w[:, None]).T
        r = v - x @ (G @ v)
        new = max(0.0, tau2 + ((w * r * r).sum() - (len(v) - x.shape[1])) / w.sum())
        if abs(new - tau2) < 1e-9:
            break
        tau2 = new
    k = tau2 / (se2 + tau2)
    H = X @ G
    H[at] += k[:, None] * (np.eye(len(v)) - x @ G)
    left = np.full(len(X), tau2)       # a spell's own part that the reading doesn't tell
    left[at] = tau2 * (1 - k)
    return H @ v, H @ C @ H.T + np.diag(left), G @ v


def luck_reading(units, prep, ratings):
    """{pair: [points, SE]}, the z of dealt results, and the slope of worth on GIH WR."""
    z = np.load(os.path.join(prep, "luck.npz"))
    pick = {h: {c["name"]: c for c in ratings[h] if "Land" not in c["types"]} for h in (1, 2)}
    parts, deals, slopes = {p: [] for p in PAIRS}, [], []
    for h in (1, 2):  # drafted on half h's ratings, worth from the other half's games
        rate = {n: float(c["deck_colors"].get("All Decks", {}).get("gihwr") or c["deck_colors"].get("All Decks", {}).get("gihwr_estimate") or 0)
                for n, c in pick[h].items()}
        mean = np.mean([r for r in rate.values() if r])
        spells = [n for n, r in rate.items() if r]
        row = {n: i for i, n in enumerate(spells)}
        X = np.array([[1, rate[n] - mean] + kinds(pick[h][n]) for n in spells], float)
        names = [str(n) for n in z[f"names{3 - h}"]]
        keep = np.array([n in row for n in names])
        at = np.array([row[n] for n in names if n in row])
        us = [a for u, a in units if set_read.half(u) == h]
        counts = {}
        for arm in {a for p in PAIRS for a in p}:
            M = counts[arm] = np.zeros((len(us), len(spells)))
            for i, a in enumerate(us):
                for n, k in a[arm]["cards"].items():
                    if n in row:
                        M[i, row[n]] += k
        for deal in range(int(z["deals"]) + 1):
            v, C = z[f"v{3 - h}_{deal}"][keep], z[f"C{3 - h}_{deal}"].astype(float)[np.ix_(keep, keep)]
            worth, V, g = predicted(names, v, C, X, at)
            if deal == 0:
                slopes.append(float(g[1]))
            for p in PAIRS:
                d = counts[p[0]] - counts[p[1]]
                m = d.mean(axis=0)
                own = d @ worth
                if deal == 0:
                    parts[p].append((len(us), float(m @ worth), float(m @ V @ m), own))
                elif p in PAIRS[:2]:
                    deals.append(float(m @ worth / np.sqrt(m @ V @ m)))
    out = {}
    for p, hs in parts.items():
        n = sum(x[0] for x in hs)
        each = np.concatenate([x[3] for x in hs])
        out[" - ".join(p)] = [sum(x[0] * x[1] for x in hs) / n,
                              float(np.sqrt(sum((x[0] / n) ** 2 * x[2] for x in hs) + each.var(ddof=1) / n))]
    return out, deals, slopes


def main():
    ap = argparse.ArgumentParser()
    for k in ("--prep", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--graded", nargs="+", required=True)
    ap.add_argument("--smoke", action="store_true")
    a, _ = ap.parse_known_args()
    ratings = {}
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(a.prep, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            ratings[h] = list(json.load(f)["card_ratings"].values())
    for c in ratings[1]:
        for n in (c["name"].split(" // ")[0], c["name"]):
            KIND_OF.setdefault(n, kinds(c))
    set_read.main()
    units = []
    for path in a.graded:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            units += list(json.load(f)["units"].items())
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    got, out["deals"]["luck"], out["luck slope"] = luck_reading(units, a.prep, ratings)
    out["readings"]["luck"] = dict.fromkeys(got, [0.0, 1.0]) if a.smoke else got
    out["kinds"] = {arm: dict(zip(KINDS, np.mean([np.sum([np.array(KIND_OF.get(n, [0] * len(KINDS))) * k for n, k in u[arm]["cards"].items()], axis=0)
                                                  for _, u in units], axis=0).round(3).tolist())) for arm in out["facts"]}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
