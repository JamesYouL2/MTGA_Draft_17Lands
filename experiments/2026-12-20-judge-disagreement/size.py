"""How well can drafters' results settle the judges' disagreement? No result is read.

    python size.py --facts facts/ --sp sp/ --json size.json

Model: each game's result on set, play or draw, the player's buckets and every
deck fact the judges read. The question is the model's reading of one switch: the
average change in those facts from the top-rated deck to bestC+. Its standard
error needs only the facts and how many games were played.
"""

import argparse
import glob
import gzip
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P = 0.55  # drafters' game win rate; sets the variance, and turns log-odds into points
BUCKETS = ("skill", "experience", "rank")
KINDS = ("all", "color added", "other")
FROZEN = os.path.join(HERE, "..", "2026-12-17-measurement", "frozen")
DECK_SCORE_SLOPE = 0.05048  # deck_scorer.WIN_LOG_ODDS_PER_POINT (4.36)


def load_facts(path):
    z = np.load(path)
    return {k: z[k] for k in z.files}


def dummies(values, least=200):
    """Indicators of each value but the commonest; rare values share one."""
    n = Counter(values.tolist())
    v = np.array([x if n[x] >= least else "(rare)" for x in values.tolist()])
    return [(v == x).astype(float) for x, _ in Counter(v.tolist()).most_common()[1:]]


def switches(paths, names):
    """{kind: (mean change of each fact over every pool, share of pools)}: zero where the deck stays."""
    total, rows, kinds = 0, [], []
    for path in paths:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            records = json.load(f)["records"]
        for r in records:
            total += 1
            a, b = (r["decks"][r["roles"][k]] for k in ("top", "bestC+"))
            if a["cards"] == b["cards"]:
                continue
            rows.append([b["facts"][k] - a["facts"][k] for k in names])
            (m0, s0), (m1, s1) = ((set(d["built"][0]), set(d["built"][1])) for d in (a, b))
            kinds.append("color added" if m0 | s0 < m1 | s1 else "other")
    rows, kinds = np.array(rows), np.array(kinds)
    out = {"all": (rows.sum(axis=0) / total, len(rows) / total)}
    for k in KINDS[1:]:
        out[k] = (rows[kinds == k].sum(axis=0) / total, float((kinds == k).mean() * len(rows) / total))
    return out


def design(d):
    """(facts scaled, their scale, controls) of a set's decks."""
    X = d["facts"]
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    controls = [np.ones(len(X))] + [c for k in BUCKETS for c in dummies(d[k])]
    return (X - X.mean(axis=0)) / sd, sd, np.column_stack(controls)


def standard_error(d, change, keep=None):
    """SE, in points, of the model's reading of a change in the facts."""
    keep = np.ones(len(d["id"]), bool) if keep is None else keep
    d = {k: (v[keep] if len(v) == len(keep) and k != "names" else v) for k, v in d.items()}
    Z, sd, C = design(d)
    M = np.column_stack([Z, C])
    games = d["games"].sum(axis=1).astype(float)
    H = (M * (games * P * (1 - P))[:, None]).T @ M
    c = np.r_[change / sd, np.zeros(C.shape[1])]
    inv = np.linalg.pinv(H, rcond=1e-10, hermitian=True)
    # A change outside what the decks vary in can't be read at all.
    reach = float(np.linalg.norm(H @ inv @ c - c) / np.linalg.norm(c))
    return 100 * P * (1 - P) * float((c @ inv @ c) ** 0.5), reach


def judge_reading(name, change, names):
    """A judge's own reading of the change, in points."""
    at = {n: i for i, n in enumerate(names)}
    if name == "deck score":
        part = change[at["score"]] * DECK_SCORE_SLOPE
    else:
        with open(os.path.join(FROZEN, f"{name}.json"), encoding="utf-8") as f:
            j = json.load(f)
        part = sum(b * change[at[c]] / s for c, b, s in zip(j["columns"], j["beta"], j["sd"]))
    return 100 * P * (1 - P) * part


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--facts", "--sp", "--json"):
        ap.add_argument(k, required=True)
    args = ap.parse_args(argv)
    out = {}
    for s in ("TDM", "SNC"):
        d = load_facts(os.path.join(args.facts, f"{s}.npz"))
        names = [str(x) for x in d["names"]]
        colors = d["facts"][:, names.index("n_colors")]
        drafts = len({i.rsplit(":", 1)[0] for i in d["id"].tolist()})
        out[s] = {"decks": len(colors), "drafts": drafts, "games": int(d["games"].sum()),
                  "by colors": {str(int(k)): int(n) for k, n in zip(*np.unique(colors, return_counts=True))}}
        print(f"\n{s}: {len(colors):,} decks of {drafts:,} drafts, {d['games'].sum():,} games; colors {out[s]['by colors']}")
        print("| switch | share of pools | deck score says | C says | C+ says | SE, every deck | SE, 3+ colors |\n|---|---|---|---|---|---|---|")
        for k, (change, share) in switches(sorted(glob.glob(os.path.join(args.sp, f"sp-{s}-*.json.gz"))), names).items():
            says = [judge_reading(j, change, names) for j in ("deck score", "C", "C+")]
            se, off = standard_error(d, change)
            se3, off3 = standard_error(d, change, colors >= 3)
            out[s][k] = {"change": dict(zip(names, change.tolist())), "share": share, "says": says, "se": se, "se3": se3,
                         "outside": [off, off3]}
            print(f"| {k} | {share:.1%} | " + " | ".join(f"{x:+.3f}" for x in says) + f" | {se:.3f} | {se3:.3f} |")
            if max(off, off3) > 1e-3:
                print(f"  (outside the decks' range: {off:.2g}, {off3:.2g})")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
