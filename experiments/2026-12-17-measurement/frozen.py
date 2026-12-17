"""Frozen judges: fit once on the Phase 1 decks, save, load and apply (NOTES.md, step 1).

A frozen judge is a JSON file:

    {"format": 1, "name": "C", "kind": "linear" | "boost",
     "columns": [...],            # the deck facts it reads, in order
     "mu", "sd", "beta",          # linear: part = ((x - mu) / sd) . beta
     "model",                     # boost: a LightGBM model string, raw score = part
     "c0",                        # mean of the controls over the fitted decks
     "provenance": {...}}         # data, ratings, app copy, validation

win(x) = 100 * expit(c0 + part(x)) in win-rate points. Differences between
decks are what readings use; c0 only places them on the curve.
"""

import hashlib
import json

import numpy as np

from judge2 import TERMS
from judge3 import LAND_FACTS, SPELL_FACTS
from meas_data import RIDGE, expit, newton, standardize

FORMAT = 1
BLOCKS = {
    "C": ("linear", ["score", "terms", "spell"]),
    "C+": ("linear", ["score", "terms", "spell", "land"]),
    "D": ("boost", ["score", "terms", "spell"]),
}
NAMES = {"score": ["score"], "terms": list(TERMS), "spell": list(SPELL_FACTS), "land": list(LAND_FACTS)}


def columns(blocks):
    return [c for b in blocks for c in NAMES[b]]


def ids_digest(ids):
    """sha256 of the sorted training deck IDs, one per line."""
    h = hashlib.sha256()
    for i in sorted(str(x) for x in ids):
        h.update(i.encode() + b"\n")
    return h.hexdigest()


def controls(D):
    sets = (D.set[D.c_deck][:, None] == np.array(D.sets)[None, :]).astype(float)
    return np.hstack([sets, D.c_play[:, None], D.player[D.c_deck]])


def fit_linear(D, name, blocks, ctrl):
    B = np.hstack([D.block(b) for b in blocks])
    kb = B.shape[1]
    everything = np.ones(D.n, dtype=bool)
    mu, sd = standardize(B, everything)
    X = np.hstack([((B - mu) / sd)[D.c_deck], ctrl])
    pen = np.r_[np.full(kb, RIDGE), np.zeros(ctrl.shape[1])]
    beta, _ = newton(X, D.c_wins, D.c_games, ridge=pen)
    c = ctrl @ beta[kb:]
    return {"format": FORMAT, "name": name, "kind": "linear", "columns": columns(blocks),
            "mu": mu.tolist(), "sd": sd.tolist(), "beta": beta[:kb].tolist(), "c0": float(c.mean()),
            "ridge": RIDGE}, c


def fit_boost(D, name, blocks, rounds, offset, params):
    import lightgbm

    Z = np.hstack([D.block(b) for b in blocks])
    dk = D.c_deck
    data = lightgbm.Dataset(np.vstack([Z[dk], Z[dk]]), label=np.r_[np.ones(len(dk)), np.zeros(len(dk))],
                            weight=np.r_[D.c_wins, D.c_games - D.c_wins], init_score=np.r_[offset, offset])
    booster = lightgbm.train(params, data, num_boost_round=rounds)
    return {"format": FORMAT, "name": name, "kind": "boost", "columns": columns(blocks),
            "c0": float(offset.mean()), "rounds": rounds, "params": params,
            "model": booster.model_to_string()}


class Judge:
    """A frozen judge loaded from its JSON file."""

    def __init__(self, path_or_dict):
        if isinstance(path_or_dict, dict):
            self.spec = path_or_dict
        else:
            with open(path_or_dict, encoding="utf-8") as f:
                self.spec = json.load(f)
        if self.spec.get("format") != FORMAT:
            raise ValueError(f"unknown judge format {self.spec.get('format')}")
        self.name = self.spec["name"]
        self.columns = self.spec["columns"]
        self.needs_lands = any(c in LAND_FACTS for c in self.columns)
        self.c0 = self.spec["c0"]
        if self.spec["kind"] == "linear":
            self.mu = np.array(self.spec["mu"])
            self.sd = np.array(self.spec["sd"])
            self.beta = np.array(self.spec["beta"])
            self.booster = None
        else:
            import lightgbm

            self.booster = lightgbm.Booster(model_str=self.spec["model"])

    def matrix(self, facts):
        """Rows of facts ({column: value} dicts) as this judge's matrix."""
        return np.array([[f[c] for c in self.columns] for f in facts], dtype=float).reshape(len(facts), len(self.columns))

    def part(self, facts):
        X = self.matrix(facts)
        if self.booster is None:
            return ((X - self.mu) / self.sd) @ self.beta
        return self.booster.predict(X, raw_score=True)

    def win(self, facts):
        """Game win rate in points for each deck's facts."""
        return 100 * expit(self.c0 + self.part(facts))
