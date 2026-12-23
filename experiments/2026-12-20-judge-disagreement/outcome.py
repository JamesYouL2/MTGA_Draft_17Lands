"""What drafters' results say about the switch to bestC+ (PROTOCOL.md).

    python outcome.py --facts facts/ --results results/ --size size.json --json report.json [--shuffle 1]
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-measurement"))
from meas_data import expit, newton  # noqa: E402
from size import DECK_SCORE_SLOPE, FROZEN, KINDS, design, load_facts  # noqa: E402

# Registered
BAR = 0.10
EXPECTED = {"TDM": (48476, 238234), "SNC": (91298, 461400)}
Z95 = 1.96


def fit(X, wins, games, drafts):
    """Logistic fit on (play, draw) cells: (slopes, draft-clustered covariance, win rate)."""
    n = len(X)
    Z = np.column_stack([np.vstack([X, X]), np.r_[np.ones(n), np.zeros(n)]])
    w, g = wins.T.ravel().astype(float), games.T.ravel().astype(float)
    ok = g > 0
    Z, w, g, who = Z[ok], w[ok], g[ok], np.r_[drafts, drafts][ok]
    # The facts hold exact sums (spells and lands make 40), so a light ridge fixes
    # the split between them; the change being read obeys the same sums.
    b, inv = newton(Z, w, g, ridge=np.full(Z.shape[1], 1e-3))
    r = (w - g * expit(Z @ b))[:, None] * Z
    S = np.zeros((who.max() + 1, Z.shape[1]))
    np.add.at(S, who, r)
    return b, inv @ (S.T @ S) @ inv, w.sum() / g.sum()


def part_of(d, keep):
    return {k: (v if k == "names" else v[keep]) for k, v in d.items()}


def reading(d, change, players=True):
    """(points, SE) of a change in the facts."""
    Z, sd, C = design(d)
    _, who = np.unique([i.rsplit(":", 1)[0] for i in d["id"].tolist()], return_inverse=True)
    b, V, p = fit(np.column_stack([Z, C if players else C[:, :1]]), d["wins"], d["games"], who)
    c = np.zeros(len(b))
    c[: len(sd)] = np.asarray(change) / sd
    unit = 100 * p * (1 - p)
    return float(unit * c @ b), float(unit * (c @ V @ c) ** 0.5)


def between(d, names):
    """(g, SE): 0 if results follow the deck score judge, 1 if they follow C."""
    at = {n: i for i, n in enumerate(names)}
    with open(os.path.join(FROZEN, "C.json"), encoding="utf-8") as f:
        j = json.load(f)
    c = sum(b * (d["facts"][:, at[k]] - m) / s for k, b, m, s in zip(j["columns"], j["beta"], j["mu"], j["sd"]))
    base = DECK_SCORE_SLOPE * d["facts"][:, at["score"]]
    gap = c - base
    _, who = np.unique([i.rsplit(":", 1)[0] for i in d["id"].tolist()], return_inverse=True)
    n, C = len(gap), design(d)[2]
    Z = np.column_stack([np.r_[gap, gap] - gap.mean(), np.vstack([C, C]), np.r_[np.ones(n), np.zeros(n)]])
    w, g = d["wins"].T.ravel().astype(float), d["games"].T.ravel().astype(float)
    ok = g > 0
    off = np.r_[base, base][ok]
    b, inv = newton(Z[ok], w[ok], g[ok], offset=off)
    r = (w[ok] - g[ok] * expit(Z[ok] @ b + off))[:, None] * Z[ok]
    S = np.zeros((who.max() + 1, Z.shape[1]))
    np.add.at(S, np.r_[who, who][ok], r)
    return float(b[0]), float((inv @ (S.T @ S) @ inv)[0, 0] ** 0.5)


def verdict(by_set):
    """The rule on {set: (reading, SE)}."""
    if all(m >= BAR and m - Z95 * se > 0 for m, se in by_set.values()):
        return "bestC+"
    if all(m + Z95 * se < 0 for m, se in by_set.values()):
        return "deck score"
    return "not settled"


def strong(with_players, without):
    """Whether a pass survives a hidden lean as large as the one the controls remove."""
    return all(m - max(0.0, without[s][0] - m) > 0 for s, (m, _) in with_players.items())


def load(args, s):
    d = load_facts(os.path.join(args.facts, f"{s}.npz"))
    r = np.load(os.path.join(args.results, f"{s}.npz"))
    if not np.array_equal(d["id"], r["id"]):
        raise SystemExit(f"{s}: facts and results are of different decks")
    d["wins"] = r["wins"]
    got = len(d["id"]), int(d["games"].sum())
    if got != EXPECTED[s] or (d["wins"] > d["games"]).any():
        raise SystemExit(f"{s}: {got} decks and games, expected {EXPECTED[s]}")
    if args.shuffle is not None:
        # Deal whole decks' results (wins with their games) to other decks.
        at = np.random.default_rng(args.shuffle).permutation(len(d["id"]))
        d["wins"], d["games"] = d["wins"][at], d["games"][at]
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--facts", "--results", "--size", "--json"):
        ap.add_argument(k, required=True)
    ap.add_argument("--shuffle", type=int, help="Check 2: deal the results to other decks with this seed")
    args = ap.parse_args(argv)
    with open(args.size, encoding="utf-8") as f:
        size = json.load(f)
    out = {"shuffled": args.shuffle, "readings": {}, "without players": {}, "3+ colors": {}, "between": {}}
    for s in EXPECTED:
        d = load(args, s)
        names = [str(x) for x in d["names"]]
        wide = part_of(d, d["facts"][:, names.index("n_colors")] >= 3)
        for k in KINDS:
            change = [size[s][k]["change"][n] for n in names]
            out["readings"].setdefault(k, {})[s] = reading(d, change)
            out["without players"].setdefault(k, {})[s] = reading(d, change, players=False)
            out["3+ colors"].setdefault(k, {})[s] = reading(wide, change)
        out["between"][s] = {"every deck": between(d, names), "3+ colors": between(wide, names)}
    P = print
    P("# Which judge do drafters' results side with?\n")
    if args.shuffle is not None:
        P("**CHECK: results dealt at random. Nothing here is a finding.**\n")
    cell = lambda r: f"{r[0]:+.3f} ({r[1]:.3f})"
    P("Points of game win rate per pool (SE).\n\n| switch | set | deck score says | C says | **results say** | 95% | "
      "without player controls | 3+ color decks |\n|---|---|---|---|---|---|---|---|")
    for k in KINDS:
        for s in EXPECTED:
            m, se = out["readings"][k][s]
            says = size[s][k]["says"]
            P(f"| {k} | {s} | {says[0]:+.3f} | {says[1]:+.3f} | **{m:+.3f}** ({se:.3f}) | {m - Z95 * se:+.3f} to {m + Z95 * se:+.3f} | "
              f"{cell(out['without players'][k][s])} | {cell(out['3+ colors'][k][s])} |")
    out["verdict"] = {}
    P("")
    for k in KINDS:
        v = verdict(out["readings"][k])
        if v == "bestC+":
            v += ", strong" if strong(out["readings"][k], out["without players"][k]) else ", weak"
        out["verdict"][k] = v
        P(f"- **{k}: {v}**")
    P("\n| slope between the judges (0 deck score, 1 C) | every deck | 3+ colors |\n|---|---|---|")
    for s, by in out["between"].items():
        P(f"| {s} | " + " | ".join(f"{g:.2f} ({se:.2f})" for g, se in by.values()) + " |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
