"""Fit the second judge (JUDGE2.md) and check it on held-out sets.

    python judge2_fit.py FEATURES [--drafts DRAFTS] --out judge2.json > judge2-fit.md

FEATURES holds Tools/DeckScoreFit/features.py's output, one SET.json per set,
computed with half-B ratings. DRAFTS, optional, holds each set's simulation
drafts (SET/drafts.json.gz): their decks are left out. Only decks of half-B
drafts (fold_ratings.py's split) are fitted.

The model is a binomial logistic regression of each deck's games won on its
deck score (the app's weights) less 75, the composition terms (judge2.TERMS),
the set, and the player's win-rate and experience buckets, as fit.py controls
for them. c0 is the mean of the set and player terms over the fitted decks.
"""

import argparse
import glob
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "..", "..", "Tools", "DeckScoreFit")
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
from judge2 import TERMS, terms  # noqa: E402
from decks import deck_hash  # noqa: E402
from fit import Data, fit_clustered, fit_logit, log_loss, spread, varying  # noqa: E402

FOLD_SALT = "p3fold"  # fold_ratings.SALT
MIN_SETS_BETTER = 14


def half_b(key):
    draft = key.rsplit(":", 1)[0]
    return 1 + deck_hash(draft, FOLD_SALT) % 2 == 2


def load(features_dir, drafts_dir):
    files, dropped = [], {}
    for path in sorted(glob.glob(os.path.join(features_dir, "**", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if "rows" not in data:
            continue
        held = set()
        if drafts_dir:
            for dp in glob.glob(os.path.join(drafts_dir, "**", data["set"], "drafts.json.gz"), recursive=True):
                with gzip.open(dp, "rt", encoding="utf-8") as f:
                    held |= {d["id"] for d in json.load(f)}
        rows = [r for r in data["rows"] if half_b(r["id"]) and r["id"].rsplit(":", 1)[0] not in held]
        dropped[data["set"]] = {"rows": len(data["rows"]), "kept": len(rows), "held_drafts": len(held)}
        files.append(dict(data, rows=rows))
    return files, dropped


def matrices(d):
    w = np.array([d.weights[k] for k in d.names])
    score = d.base_score + d.X @ w - 75.0
    T = np.array([[terms(r["rules"])[k] for k in TERMS] for r in d.rows], dtype=float)
    return score, T


def design(score, T, d, mask, sets, with_terms=True):
    cols = [score[mask][:, None]] + ([T[mask]] if with_terms else [])
    return np.hstack(cols + [d.set_dummies(mask, sets), d.C[mask]])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    files, kept = load(args.features, args.drafts)
    d = Data(files)
    score, T = matrices(d)
    everything = np.ones(len(d.rows), dtype=bool)
    C = varying(d.C)
    d.C = C
    sets = d.sets
    A = design(score, T, d, everything, sets)
    beta, model, cluster = fit_clustered(A, d.wins, d.games, d.set)
    k = 1 + len(TERMS)
    c0 = float(np.mean(A[:, k:] @ beta[k:]))
    win = d.wins.sum() / d.games.sum()
    per_pp = 100 * win * (1 - win)
    se = lambda i: float(np.sqrt(max(model[i, i], cluster[i, i] if cluster is not None else 0.0)))

    out = {
        "c0": c0, "score": float(beta[0]), "terms": {t: float(beta[1 + i]) for i, t in enumerate(TERMS)},
        "se": {"score": se(0), **{t: se(1 + i) for i, t in enumerate(TERMS)}},
        "decks": len(d.rows), "games": float(d.games.sum()), "win_rate": float(win), "kept": kept,
    }

    # Held out: each set scored by models fit on the other sets.
    rows, better = {}, 0
    tot_a = tot_b = tot_games = 0.0
    for s in sets:
        train, test = d.set != s, d.set == s
        tr_sets = sorted(set(d.set[train]))
        res = {}
        for label, with_terms in (("deck score", False), ("second judge", True)):
            At = design(score, T, d, train, tr_sets, with_terms)
            b = fit_logit(At, d.wins[train], d.games[train])[0]
            kk = 1 + (len(TERMS) if with_terms else 0)
            Ate = design(score, T, d, test, [], with_terms)  # no set columns for the held-out set
            deck_part = Ate[:, :kk] @ b[:kk]
            player = Ate[:, kk:] @ b[kk + len(tr_sets):]
            res[label] = (log_loss(deck_part + player, d.wins[test], d.games[test]),
                          spread(deck_part, d.wins[test], d.games[test]))
        g = d.games[test].sum()
        tot_a += res["deck score"][0] * g
        tot_b += res["second judge"][0] * g
        tot_games += g
        better += int(res["second judge"][0] < res["deck score"][0])
        rows[s] = res
    pooled = (tot_b - tot_a) / tot_games
    valid = pooled < 0 and better >= MIN_SETS_BETTER
    out["held_out"] = {"per_set": rows, "pooled_delta": pooled, "sets_better": better,
                       "sets": len(sets), "valid": bool(valid)}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=float)

    print("# The second judge: fit (JUDGE2.md)\n")
    print(f"{len(d.rows)} half-B decks, {int(d.games.sum())} games, {len(sets)} sets; "
          f"game win rate {win:.4f}.\n")
    untagged = sorted(f["set"] for f in files if not (f.get("tags") or {}).get("removal"))
    print(f"Sets whose data tag no removal (removal reads 0 there): {', '.join(untagged) or 'none'}.\n")
    print("| term | log-odds | SE | win-rate points per unit | deck-score points per unit |\n|---|---|---|---|---|")
    print(f"| deck score - 75 | {beta[0]:+.5f} | {se(0):.5f} | {per_pp * beta[0]:+.3f} | 1 |")
    for i, t in enumerate(TERMS):
        b = beta[1 + i]
        print(f"| {t} | {b:+.5f} | {se(1 + i):.5f} | {per_pp * b:+.3f} | {b / beta[0]:+.2f} |")
    print(f"\nc0 {c0:+.4f}. SEs are the larger of the model's and the set-clustered.\n")
    print("## Held out by set\n")
    print("| set | log loss, deck score | log loss, second judge | difference | spread, deck score | "
          "spread, second judge |\n|---|---|---|---|---|---|")
    for s, r in rows.items():
        a, b = r["deck score"], r["second judge"]
        print(f"| {s} | {a[0]:.5f} | {b[0]:.5f} | {b[0] - a[0]:+.6f} | {a[1]:.4f} | {b[1]:.4f} |")
    print(f"\nPooled difference in log loss per game {pooled:+.6f}; the second judge is better in "
          f"{better} of {len(sets)} sets.\n")
    print(f"**{'Valid' if valid else 'Not valid'}** as a judge (needs a lower pooled log loss and "
          f"{MIN_SETS_BETTER} of {len(sets)} sets better).")


if __name__ == "__main__":
    main()
