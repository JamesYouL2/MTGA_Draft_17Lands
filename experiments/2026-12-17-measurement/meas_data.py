"""Shared loading and fitting for the measurement run (PROTOCOL.md).

Decks come from meas_features.py (one SET.npz each). A deck has two cells, on
the play and on the draw; a cell with no games is dropped. Every model is a
binomial logistic regression on the cells.
"""

import glob
import gzip
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))
from judge2 import TERMS, terms  # noqa: E402
from decks import deck_hash  # noqa: E402

VAL_SALT = "meas-val"
RIDGE = 10.0
CHUNK = 400_000


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


class Decks:
    """All sets' decks as arrays, wire1 simulation drafts left out."""

    def __init__(self, features_dir, drafts_dir=None):
        parts = []
        for path in sorted(glob.glob(os.path.join(features_dir, "**", "*.npz"), recursive=True)):
            z = np.load(path)
            held = set()
            if drafts_dir:
                code = str(z["set"])
                for dp in glob.glob(os.path.join(drafts_dir, "**", code, "drafts.json.gz"), recursive=True):
                    with gzip.open(dp, "rt", encoding="utf-8") as f:
                        held |= {d["id"] for d in json.load(f)}
            ids = z["id"]
            keep = np.array([i.rsplit(":", 1)[0] not in held for i in ids], dtype=bool)
            parts.append({k: z[k][keep] for k in z.files if z[k].ndim and len(z[k]) == len(ids)}
                         | {"set": np.full(keep.sum(), str(z["set"]))})
            self.spell_names = [str(x) for x in z["spell_names"]]
            self.land_names = [str(x) for x in z["land_names"]]
            self.comp_names = [str(x) for x in z["comp_names"]]
        cat = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        self.id = cat["id"]
        self.draft = np.array([i.rsplit(":", 1)[0] for i in self.id])
        self.set = cat["set"]
        self.sets = sorted(set(self.set))
        self.half = cat["half"]
        self.time = cat["time"]
        self.cells = cat["cells"].astype(float)
        self.score = cat["score"]
        self.score_own = cat["score_own"]
        comp = {k: cat["comp"][:, i] for i, k in enumerate(self.comp_names)}
        T = [terms({k: comp[k][j] for k in self.comp_names}) for j in range(len(self.id))]
        self.terms = np.array([[t[k] for k in TERMS] for t in T], dtype=float).reshape(-1, len(TERMS))
        self.spell = cat["spell"]
        self.land = cat["land"]
        # Player: indicators of skill, experience and rank, the most common of each left out.
        cols = []
        for key in ("skill", "experience", "rank"):
            values = cat[key]
            for value, _ in Counter(values.tolist()).most_common()[1:]:
                cols.append(values == value)
        self.player = np.array(cols, dtype=float).T.reshape(len(self.id), len(cols))
        self.n = len(self.id)
        # Cells: deck index, on the play, wins, games.
        d = np.repeat(np.arange(self.n), 2)
        play = np.tile([1.0, 0.0], self.n)
        wins = self.cells[:, [0, 2]].ravel()
        games = self.cells[:, [1, 3]].ravel()
        ok = games > 0
        self.c_deck, self.c_play, self.c_wins, self.c_games = d[ok], play[ok], wins[ok], games[ok]
        self.games = self.cells[:, 1] + self.cells[:, 3]
        self.wins = self.cells[:, 0] + self.cells[:, 2]
        # Games in match order (budget.py): deck index, on the play, won, and the
        # tracked record before the game (wins capped at 6, losses at 2).
        seq = cat["seq"].astype(int)
        has = seq >= 0
        self.g_deck = np.repeat(np.arange(self.n), has.sum(axis=1))
        g = seq[has]
        self.g_play, self.g_won = (g // 2).astype(float), (g % 2).astype(float)
        won = np.where(has, seq % 2, 0)
        lost = np.where(has, 1 - seq % 2, 0)
        before_w = np.cumsum(won, axis=1) - won
        before_l = np.cumsum(lost, axis=1) - lost
        self.g_wb = np.minimum(before_w[has], 6)
        self.g_lb = np.minimum(before_l[has], 2)

    def val(self):
        """10% of drafts by hash, for LightGBM's early stopping."""
        return np.array([deck_hash(x, VAL_SALT) % 10 == 0 for x in self.draft], dtype=bool)

    def block(self, name, own=False):
        """Deck-part columns by name: score, terms, spell, land."""
        if name == "score":
            return (self.score_own if own else self.score)[:, None]
        return {"terms": self.terms, "spell": self.spell, "land": self.land}[name]

    def set_dummies(self, mask, sets):
        return (self.set[mask][:, None] == np.array(sets)[None, :]).astype(float)


def newton(X, wins, games, offset=0.0, ridge=None, maxit=60):
    """Binomial logistic MLE (with an optional ridge on chosen columns), chunked.

    ridge: per-column penalty (lambda * beta^2), or None. Returns beta and the
    inverse Hessian.
    """
    k = X.shape[1]
    R = np.zeros(k) if ridge is None else np.asarray(ridge, dtype=float)
    beta = np.zeros(k)
    offset = np.broadcast_to(np.asarray(offset, dtype=float), (len(wins),))
    for _ in range(maxit):
        H = np.diag(2 * R) + 1e-8 * np.eye(k)
        g = -2 * R * beta
        for s in range(0, len(wins), CHUNK):
            e = slice(s, s + CHUNK)
            p = expit(X[e] @ beta + offset[e])
            w = games[e] * p * (1 - p)
            H += X[e].T @ (X[e] * w[:, None])
            g += X[e].T @ (wins[e] - games[e] * p)
        step = np.linalg.solve(H, g)
        beta += step
        if np.abs(step).max() < 1e-8:
            break
    return beta, np.linalg.inv(H)


def cell_ll(eta, wins, games):
    """Log likelihood of each cell (binomial kernel, no constant)."""
    p = np.clip(expit(eta), 1e-12, 1 - 1e-12)
    return wins * np.log(p) + (games - wins) * np.log(1 - p)


def refit_intercept(eta, wins, games):
    a = newton(np.ones((len(eta), 1)), wins, games, offset=eta)[0][0]
    return a


def standardize(X, mask):
    mu, sd = X[mask].mean(axis=0), X[mask].std(axis=0)
    sd[sd == 0] = 1.0
    return mu, sd
