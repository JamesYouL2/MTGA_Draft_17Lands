"""Fit the candidate deck scores V1-V5 and the evaluation judges (PROTOCOL.md).

    python v2_fit.py FEATURES --drafts PREP --frozen-d ../2026-12-17-measurement/frozen/D.json --out OUT

FEATURES holds run 50149580802's deck facts (feat-SET/SET.npz), PREP its prep
artifacts (wire1 drafts left out). Drafts split by hash (salt v2fold): V1-V5
on the development half, with the protocol's signs; C_e, C+_e and D_e on the
evaluation half. Writes OUT/V0.json ... V5.json, OUT/eval/{C,C+,D}.json (the
frozen-judge format) and OUT/fit.json, and prints E1.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MEAS = os.path.join(HERE, "..", "2026-12-17-measurement")
for p in (MEAS, os.path.join(HERE, "..", "2026-11-22-deck-value"),
          os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"),
          os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit")):
    sys.path.insert(0, p)

from decks import deck_hash  # noqa: E402
from judge2 import TERMS  # noqa: E402
from judge3 import LAND_FACTS, SPELL_FACTS  # noqa: E402

SALT = "v2fold"
RIDGE = 10.0
POINT = 0.05048  # deck_scorer.WIN_LOG_ODDS_PER_POINT (4.36)
ADDS = {
    "V1": ["n_colors", "pips_top2", "off2_spells", "off2_pips", "cheap_double", "max_pips", "fixing_spells"],
    "V2": ["q_mean", "q_sd", "q_top3", "q_bottom3", "q_max", "q_min", "q_bombs", "q_weak", "q_unrated"],
    "V3": list(TERMS) + ["noncreature"],
    "V4": ["cmc1", "cmc2", "cmc3", "cmc4", "cmc5", "cmc6", "cmc_mean"],
    "V5": list(LAND_FACTS),
}
SIGNS = {
    **{c: +1 for c in ("score", "q_mean", "q_top3", "q_bottom3", "q_max", "q_min", "q_bombs", "removal",
                       "lands", "src_small", "src_large")},
    **{c: -1 for c in ("q_sd", "q_weak", "q_unrated", "cmc_mean", "creatures_short", "removal_short",
                       "early_short", "src_short")},
}


def sequence():
    """{V: columns}, nested."""
    out, cols = {}, ["score"]
    for v in ("V1", "V2", "V3", "V4", "V5"):
        cols = cols + ADDS[v]
        out[v] = list(cols)
    return out


def where(col):
    """(block, index) of a deck-fact column in meas_data.Decks."""
    if col == "score":
        return "score", 0
    for block, names in (("terms", TERMS), ("spell", SPELL_FACTS), ("land", LAND_FACTS)):
        if col in names:
            return block, list(names).index(col)
    raise KeyError(col)


class Sub:
    """The decks of a mask, with Decks' interface for the fits."""

    def __init__(self, D, mask):
        idx = np.flatnonzero(mask)
        remap = np.full(D.n, -1)
        remap[idx] = np.arange(len(idx))
        cm = mask[D.c_deck]
        self.c_deck, self.c_play = remap[D.c_deck[cm]], D.c_play[cm]
        self.c_wins, self.c_games = D.c_wins[cm], D.c_games[cm]
        for k in ("id", "draft", "set", "score", "terms", "spell", "land", "player"):
            setattr(self, k, getattr(D, k)[idx])
        self.sets = sorted(set(self.set.tolist()))
        self.n = len(idx)
        self.games = D.games[idx]

    def block(self, name, own=False):
        if name == "score":
            return self.score[:, None]
        return {"terms": self.terms, "spell": self.spell, "land": self.land}[name]


def matrix(S, cols):
    return np.column_stack([S.block(b)[:, i] for b, i in map(where, cols)]).astype(float)


def fit_v(S, name, cols, ctrl, signs=SIGNS):
    """Ridge logistic fit of the columns over the controls; a column whose
    coefficient breaks its sign is dropped (the worst first) and the rest refit."""
    from meas_data import newton, standardize

    active, dropped = list(cols), []
    while True:
        B = matrix(S, active)
        mu, sd = standardize(B, np.ones(S.n, dtype=bool))
        X = np.hstack([((B - mu) / sd)[S.c_deck], ctrl])
        k = len(active)
        beta, _ = newton(X, S.c_wins, S.c_games, ridge=np.r_[np.full(k, RIDGE), np.zeros(ctrl.shape[1])])
        bad = [(abs(b), c) for c, b in zip(active, beta[:k]) if signs.get(c, 0) * b < 0]
        if not bad:
            break
        worst = max(bad)[1]
        dropped.append(worst)
        active.remove(worst)
    part = ((B - mu) / sd) @ beta[:k]
    c = ctrl @ beta[k:]
    return {"format": 1, "name": name, "kind": "linear", "columns": active, "mu": mu.tolist(),
            "sd": sd.tolist(), "beta": beta[:k].tolist(), "c0": float(c.mean()), "ridge": RIDGE,
            "part_mean": float(part.mean()), "dropped": dropped,
            "signs": {c: signs[c] for c in cols if c in signs}}


def v0_spec(S):
    part = POINT * S.score
    return {"format": 1, "name": "V0", "kind": "linear", "columns": ["score"], "mu": [0.0], "sd": [1.0],
            "beta": [POINT], "c0": 0.0, "part_mean": float(part.mean()), "dropped": [],
            "note": "the current deck score, unfit: part = 0.05048 x (score - 75)"}


def part_of(spec, S):
    B = matrix(S, spec["columns"])
    return ((B - np.array(spec["mu"])) / np.array(spec["sd"])) @ np.array(spec["beta"])


def held_out(spec, S, ctrl):
    """E1: log-loss gain over the controls per game (1e-4) and the slope on V's part."""
    from meas_data import cell_ll, newton

    base, _ = newton(ctrl, S.c_wins, S.c_games)
    ll0 = cell_ll(ctrl @ base, S.c_wins, S.c_games).sum()
    part = part_of(spec, S)[S.c_deck]
    X = np.hstack([part[:, None], ctrl])
    beta, cov = newton(X, S.c_wins, S.c_games)
    ll = cell_ll(X @ beta, S.c_wins, S.c_games).sum()
    games = S.c_games.sum()
    return {"gain": float((ll - ll0) / games * 1e4), "slope": float(beta[0]),
            "slope_se": float(np.sqrt(cov[0, 0]))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--frozen-d", required=True, help="Frozen D, for its rounds and parameters")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    from frozen import BLOCKS, controls, fit_boost, fit_linear, ids_digest
    from meas_data import Decks, newton

    D = Decks(args.features, args.drafts)
    dev_mask = np.array([deck_hash(d, SALT) % 2 == 0 for d in D.draft], dtype=bool)
    dev, ev = Sub(D, dev_mask), Sub(D, ~dev_mask)
    assert not set(dev.draft.tolist()) & set(ev.draft.tolist())
    ctrl_d, ctrl_e = controls(dev), controls(ev)
    os.makedirs(os.path.join(args.out, "eval"), exist_ok=True)
    report = {"split": {"salt": SALT, "development decks": dev.n, "evaluation decks": ev.n,
                        "development ids sha256": ids_digest(dev.id), "evaluation ids sha256": ids_digest(ev.id)},
              "V": {}, "E1": {}}

    specs = {"V0": v0_spec(dev)}
    for name, cols in sequence().items():
        specs[name] = fit_v(dev, name, cols, ctrl_d)
        print(f"{name}: {len(specs[name]['columns'])} columns, dropped {specs[name]['dropped']}", flush=True)
    for name, spec in specs.items():
        with open(os.path.join(args.out, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(spec, f)
        report["V"][name] = {"columns": spec["columns"], "dropped": spec["dropped"],
                             "beta": dict(zip(spec["columns"], spec["beta"]))}
        report["E1"][name] = held_out(spec, ev, ctrl_e)

    with open(args.frozen_d, encoding="utf-8") as f:
        frozen_d = json.load(f)
    A = np.hstack([ev.block("score")[ev.c_deck], ctrl_e])
    beta_a, _ = newton(A, ev.c_wins, ev.c_games)
    offset = ctrl_e @ beta_a[1:]
    for name, (kind, blocks) in BLOCKS.items():
        if kind == "linear":
            spec, _ = fit_linear(ev, name, blocks, ctrl_e)
        else:
            spec = fit_boost(ev, name, blocks, frozen_d["rounds"], offset, frozen_d["params"])
        spec["provenance"] = {"fit on": "the evaluation half (salt v2fold, odd draft hashes)",
                              "decks": ev.n, "ids_sha256": ids_digest(ev.id)}
        with open(os.path.join(args.out, "eval", f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(spec, f)
        print(f"eval {name}: {len(spec['columns'])} columns", flush=True)
    with open(os.path.join(args.out, "fit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)

    print("\n## E1, held-out prediction on the evaluation half\n")
    print("| V | columns | dropped | gain over controls (1e-4/game) | slope (SE) |\n|---|---|---|---|---|")
    for name, e in report["E1"].items():
        v = report["V"][name]
        print(f"| {name} | {len(v['columns'])} | {', '.join(v['dropped']) or '-'} | {e['gain']:.2f} | "
              f"{e['slope']:.3f} ({e['slope_se']:.3f}) |")


if __name__ == "__main__":
    main()
