"""The budget (PROTOCOL.md, M1) and power (M4).

    python budget.py FEATURES --drafts PREP --folds FOLDS --json budget.json > budget.md

Premier Draft pairs players by their event record, so a deck's chance in a game
depends on its record before it. Each game is a row:

    logit p = a + c * eta_deck + g * on_play + d_w[wins before] + d_l[losses before] + u_deck

with u ~ N(0, s^2) and eta_deck the deck-level part of a logistic fit at that
ladder level (set, player buckets, deck parts). The record terms and u are fit
together by marginal likelihood (Gauss-Hermite), the game likelihoods taken in
match order. s is the deck-to-deck spread, in log-odds against opponents of the
same record, that the level leaves. FOLDS holds fold_fit.py's S1 outputs, whose
deck parts give C, D and D+ out of set.
"""

import argparse
import glob
import json
import os

import numpy as np
from scipy.optimize import minimize

from meas_data import Decks, expit, newton

NODES = 15
X_GH, W_GH = np.polynomial.hermite.hermgauss(NODES)
LOGW = np.log(W_GH / np.sqrt(np.pi))
LADDER = [
    ("set + play", []),
    ("+ player", ["player"]),
    ("+ score (A)", ["player", "score"]),
    ("+ composition (B)", ["player", "score", "terms"]),
    ("+ C out of set", ["player", "oof:C"]),
    ("+ D out of set", ["player", "oof:D"]),
    ("+ D+ out of set", ["player", "oof:D+"]),
    ("reversed: + B's deck facts, no player", ["score", "terms"]),
    ("reversed: + D out of set, no player", ["oof:D"]),
]
CHUNK = 150_000  # decks a chunk


def oof_parts(D, folds):
    out = {}
    index = {k: i for i, k in enumerate(D.id)}
    for path in glob.glob(os.path.join(folds, "**", "fold-*.npz"), recursive=True):
        if path.endswith("fold-chrono.npz"):
            continue
        z = np.load(path)
        names = [str(x) for x in z["names"]]
        rows = np.array([index[i] for i in z["id"]])
        for j, name in enumerate(names):
            out.setdefault(name, np.full(D.n, np.nan))[rows] = z["part"][:, j]
    return out


class Games:
    """Game rows sorted by deck, with the record-state columns."""

    def __init__(self, D):
        self.deck, self.y, self.play = D.g_deck, D.g_won, D.g_play
        self.S = np.column_stack([D.g_wb == k for k in range(1, 7)] + [D.g_lb == k for k in (1, 2)]).astype(float)
        counts = np.bincount(self.deck, minlength=D.n)
        self.start = np.r_[0, np.cumsum(counts)]
        self.n = D.n

    def nll_grad(self, theta, eta):
        """Negative marginal log likelihood and its gradient.

        theta = (a, c, g, d_w1..6, d_l1..2, log s)."""
        a, c, g = theta[:3]
        d = theta[3:11]
        s = np.exp(theta[11])
        z = np.sqrt(2.0) * X_GH
        total, grad = 0.0, np.zeros(len(theta))
        for i0 in range(0, self.n, CHUNK):
            i1 = min(self.n, i0 + CHUNK)
            g0, g1 = self.start[i0], self.start[i1]
            if g1 == g0:
                continue
            e = eta[self.deck[g0:g1]]
            base = a + c * e + g * self.play[g0:g1] + self.S[g0:g1] @ d
            x = base[:, None] + s * z[None, :]
            y = self.y[g0:g1, None]
            ll = -(y * np.logaddexp(0, -x) + (1 - y) * np.logaddexp(0, x))
            starts = self.start[i0:i1] - g0
            nonempty = self.start[i0 + 1:i1 + 1] > self.start[i0:i1]
            per = np.add.reduceat(ll, starts[nonempty], axis=0) + LOGW[None, :]
            m = per.max(axis=1, keepdims=True)
            lse = m[:, 0] + np.log(np.exp(per - m).sum(axis=1))
            total += lse.sum()
            post = np.exp(per - lse[:, None])  # (decks, K) posterior weights
            rel = self.deck[g0:g1] - i0
            # Map each game to its deck's row among the non-empty decks.
            row_of = np.cumsum(nonempty) - 1
            pg = post[row_of[rel]]
            r = (y - expit(x)) * pg  # (games, K)
            rg = r.sum(axis=1)
            grad[0] += rg.sum()
            grad[1] += (rg * e).sum()
            grad[2] += (rg * self.play[g0:g1]).sum()
            grad[3:11] += self.S[g0:g1].T @ rg
            grad[11] += (r * (s * z)[None, :]).sum()
        return -total, -grad


def fit_spread(G, eta):
    theta0 = np.r_[0.0, 1.0, 0.0, np.zeros(8), np.log(0.3)]
    f = lambda t: G.nll_grad(t, eta)
    res = minimize(f, theta0, jac=True, method="L-BFGS-B")
    t = res.x
    h = 1e-4
    H = np.zeros((len(t), len(t)))
    for i in range(len(t)):
        e = np.zeros(len(t))
        e[i] = h
        H[i] = (f(t + e)[1] - f(t - e)[1]) / (2 * h)
    H = (H + H.T) / 2
    try:
        se_logs = float(np.sqrt(max(np.linalg.inv(H)[11, 11], 0.0)))
    except np.linalg.LinAlgError:
        se_logs = float("nan")
    s = float(np.exp(t[11]))
    return {"a": float(t[0]), "c": float(t[1]), "on_play": float(t[2]),
            "wins_before": t[3:9].tolist(), "losses_before": t[9:11].tolist(),
            "s": s, "s_se": s * se_logs, "nll": float(res.fun), "converged": bool(res.success)}


def record_table(D):
    """Game win rate by tracked record before the game."""
    rows = []
    for w in range(7):
        for l in range(3):
            m = (D.g_wb == w) & (D.g_lb == l)
            if m.sum() >= 100:
                rows.append((w, l, int(m.sum()), float(D.g_won[m].mean())))
    return rows


def level(D, G, oof, label, blocks):
    """Fit one ladder level: the spread, and the deck residuals' variance (for M4)."""
    sets = (D.set[:, None] == np.array(D.sets)[None, :]).astype(float)
    cols = [sets]
    for b in blocks:
        if b == "player":
            cols.append(D.player)
        elif b.startswith("oof:"):
            v = oof.get(b[4:])
            if v is None or np.isnan(v).any():
                return None
            cols.append(v[:, None])
        else:
            cols.append(D.block(b))
    Xd = np.hstack(cols)
    k = Xd.shape[1]
    X = np.hstack([Xd[G.deck], G.play[:, None], G.S])
    beta, _ = newton(X, G.y, np.ones(len(G.y)))
    eta = Xd @ beta[:k]
    p = expit(X @ beta)
    resid = np.bincount(G.deck, weights=G.y - p, minlength=D.n) / np.maximum(D.games, 1)
    r = fit_spread(G, eta - eta.mean())
    pbar = D.wins.sum() / D.games.sum()
    r["s_points"] = r["s"] * 100 * pbar * (1 - pbar)
    r["s_points_se"] = r["s_se"] * 100 * pbar * (1 - pbar)
    r["resid_var"] = float(resid[D.games > 0].var())
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts")
    ap.add_argument("--folds", required=True)
    ap.add_argument("--level", type=int, help="one ladder level (0-based); default all")
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)

    D = Decks(args.features, args.drafts)
    G = Games(D)
    oof = oof_parts(D, args.folds)
    todo = range(len(LADDER)) if args.level is None else [args.level]
    out = {"decks": int(D.n), "games": float(D.games.sum()),
           "win_rate": float(D.wins.sum() / D.games.sum()), "games_per_deck": float(D.games.mean()),
           "record": record_table(D), "ladder": {}}
    for i in todo:
        label, blocks = LADDER[i]
        out["ladder"][label] = level(D, G, oof, label, blocks)
        r = out["ladder"][label]
        print(f"{label}: " + (f"s {r['s']:.4f} ({r['s_se']:.4f})" if r else "skipped"), flush=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
