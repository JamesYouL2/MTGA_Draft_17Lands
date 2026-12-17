"""Readings (PROTOCOL.md, M3): the final judges on earlier runs' simulated decks.

    python regrade.py FEATURES --drafts PREP --folds FOLDS --src APP_COPY \
        --compare NAME RESULTS HEAD BASE [...] --json readings.json > readings.md

A, B, B_own and C are refit on all decks; D is LightGBM with the median of its
S1 rounds. Simulated decks are read with half-B ratings (PREP/SET/ratings_b),
their deck score being the saved judge_rating. Head minus base, paired by
draft, win-rate points, equal-weight over sets (SE = sqrt(sum SE^2) / sets).
"""

import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"))
from judge2 import TERMS, terms  # noqa: E402
from judge2_apply import merged  # noqa: E402
from p3_report import combine, fmt  # noqa: E402

from fold_fit import LGB_PARAMS  # noqa: E402
from judge3 import SPELL_FACTS, spell_facts  # noqa: E402
from meas_data import RIDGE, Decks, expit, newton, standardize  # noqa: E402

COMP = ("creatures", "removal", "early", "heavy")
JUDGES = ("A", "B", "B_own", "C", "D")


class Judges:
    def __init__(self, D, rounds):
        sets = (D.set[D.c_deck][:, None] == np.array(D.sets)[None, :]).astype(float)
        ctrl = np.hstack([sets, D.c_play[:, None], D.player[D.c_deck]])
        everything = np.ones(D.n, dtype=bool)
        self.fit = {}
        specs = {"A": (["score"], False, False), "B": (["score", "terms"], False, False),
                 "B_own": (["score", "terms"], True, False), "C": (["score", "terms", "spell"], False, True)}
        ctrl_A = None
        for name, (blocks, own, ridge) in specs.items():
            B = np.hstack([D.block(b, own) for b in blocks])
            kb = B.shape[1]
            mu, sd = standardize(B, everything) if ridge else (np.zeros(kb), np.ones(kb))
            X = np.hstack([((B - mu) / sd)[D.c_deck], ctrl])
            pen = np.r_[np.full(kb, RIDGE if ridge else 0.0), np.zeros(ctrl.shape[1])]
            beta, _ = newton(X, D.c_wins, D.c_games, ridge=pen)
            c = ctrl @ beta[kb:]
            if name == "A":
                ctrl_A = c
            self.fit[name] = {"beta": beta[:kb], "mu": mu, "sd": sd, "c0": float(c.mean())}
        import lightgbm

        Z = np.hstack([D.block(b) for b in ("score", "terms", "spell")])
        dk = D.c_deck
        data = lightgbm.Dataset(np.vstack([Z[dk], Z[dk]]), label=np.r_[np.ones(len(dk)), np.zeros(len(dk))],
                                weight=np.r_[D.c_wins, D.c_games - D.c_wins], init_score=np.r_[ctrl_A, ctrl_A])
        self.boost = lightgbm.train(LGB_PARAMS, data, num_boost_round=rounds)
        self.fit["D"] = {"c0": float(ctrl_A.mean()), "rounds": rounds}

    def wins(self, rows):
        """{judge: win-rate points} for rows of [score, *terms, *spell facts]."""
        rows = np.asarray(rows, dtype=float)
        out = {}
        for name in ("A", "B", "B_own", "C"):
            f = self.fit[name]
            k = len(f["beta"])
            part = ((rows[:, :k] - f["mu"]) / f["sd"]) @ f["beta"]
            out[name] = 100 * expit(f["c0"] + part)
        out["D"] = 100 * expit(self.fit["D"]["c0"] + self.boost.predict(rows, raw_score=True))
        return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--folds", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--compare", nargs=4, action="append", metavar=("NAME", "RESULTS", "HEAD", "BASE"),
                    required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)

    rounds = []
    for path in glob.glob(os.path.join(args.folds, "**", "fold-*.json"), recursive=True):
        with open(path, encoding="utf-8") as f:
            js = json.load(f)
        if js["fold"] != "chrono" and "D" in js["models"]:
            rounds.append(js["models"]["D"]["best_iteration"])
    n_rounds = int(np.median(rounds))
    D = Decks(args.features, args.drafts)
    J = Judges(D, n_rounds)
    del D

    sys.path.insert(0, os.path.abspath(args.src))
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))
    from features import App  # noqa: E402

    apps, memo, missing = {}, {}, {}

    def facts(code, p):
        if p.get("judge_rating") is None or not p.get("cards"):
            return None
        key = (code, tuple(p["cards"]))
        if key not in memo:
            if code not in apps:
                found = glob.glob(os.path.join(args.drafts, "**", code, "ratings_b.json.gz"), recursive=True)
                apps[code] = App(found[0]) if found else None
            app = apps[code]
            named = {}
            for entry in p["cards"]:
                n, name = entry.split(" ", 1)
                named[name] = named.get(name, 0) + int(n)
            deck = app.deck(named) if app else None
            if deck is None:
                missing[code] = missing.get(code, 0) + 1
                memo[key] = None
            else:
                rc = app.rule_counts(deck, [], [])
                t = terms({k: float(rc[k]) for k in COMP})
                sf = spell_facts(app, deck)
                memo[key] = [t[k] for k in TERMS] + [sf[k] for k in SPELL_FACTS]
        rest = memo[key]
        return None if rest is None else [p["judge_rating"] - 75.0] + rest

    rep, cache = {}, {}
    print("# Readings on simulated decks (M3)\n")
    print(f"Final judges fit on all decks; D uses {n_rounds} rounds (median of S1). Head minus base, "
          "win-rate points (SE), z.\n")
    print("| comparison | drafts | deck score judge | " + " | ".join(JUDGES) + " | flags |\n|---|---|---|"
          + "---|" * len(JUDGES) + "---|")
    for name, roots, head, base in args.compare:
        if roots not in cache:
            cache[roots] = merged(roots)
        sets = cache[roots]
        diffs = {k: {} for k in ("deck score",) + JUDGES}
        n = 0
        for code, labels in sorted(sets.items()):
            if head not in labels or base not in labels:
                continue
            hs, bs, js = [], [], []
            for i, h in labels[head].items():
                o = labels[base].get(i)
                if not o:
                    continue
                ph = (h.get("sim") or {}).get("parts") or {}
                po = (o.get("sim") or {}).get("parts") or {}
                fh, fo = facts(code, ph), facts(code, po)
                if fh is None or fo is None:
                    continue
                hs.append(fh)
                bs.append(fo)
                js.append(ph["judge_win"] - po["judge_win"])
            if len(hs) < 2:
                continue
            wh, wb = J.wins(hs), J.wins(bs)
            diffs["deck score"][code] = np.array(js)
            for k in JUDGES:
                diffs[k][code] = wh[k] - wb[k]
            n += len(hs)
        r = {k: combine(v) for k, v in diffs.items() if v}
        if not r:
            print(f"| {name} | 0 |" + " |" * (len(JUDGES) + 2))
            continue
        ref = r["deck score"][0]
        flags = [k for k in JUDGES if np.sign(r[k][0]) != np.sign(ref) and abs(r[k][0]) >= 2 * r[k][1]]
        rep[name] = {"drafts": n, **{k: list(v) for k, v in r.items()}, "flags": flags}
        print(f"| {name} | {n} | {fmt(*r['deck score'])} | " + " | ".join(fmt(*r[k]) for k in JUDGES)
              + f" | {', '.join(flags) or 'none'} |")
    if missing:
        print(f"\nDecks with a card missing from the set's data, left out: {missing}.")
    print("\nFlag (PROTOCOL.md, M3): sign differs from the deck score judge's, at 2 SEs on that judge.")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"rounds": n_rounds, "fits": {k: {kk: (vv.tolist() if hasattr(vv, "tolist") else vv)
                                                     for kk, vv in v.items()} for k, v in J.fit.items()},
                   "readings": rep}, f, indent=1)


if __name__ == "__main__":
    main()
