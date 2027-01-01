"""When does a third color pay? The price of one, fitted to three-color decks less Suggest Deck's from the same pools (PROTOCOL.md).

    python third_rule.py first/ --design SNC --json rules.json

points of game win rate = worth x (GIH WR the deck adds, summed over its cards) + strength x (the family's win rate on 17Lands less the
pair's) - a price for the deck's fixing cards - a price for each card of the third color past 4. One fit for luck at 0.7 of its charge for
stranded spells and one for names. The rule builds three colors if both say more than 0.

Writes a rule for every set: "design", fitted on --design alone, and "others", fitted on all sets but that one.
"""

import argparse
import glob
import json
import os

import numpy as np

FIXERS = ((0, 2), (3, 4), (5, 99))
TERMS = ("gain", "strength", *(f"fixers {lo} to {hi}" if hi < 99 else f"fixers {lo} or more" for lo, hi in FIXERS), "past 4")
GRADERS = ("luck at 0.7", "names")
CHEAP, REAL = 0.3, 4


def usable(r):
    """A row a price can be read from or a rule can use: a family 17Lands has a win rate for, against a deck of two colors or a splash."""
    return r["strength"] is not None and r["shipped off"] < REAL


def line(r):
    return [r["gain"], r["strength"], *(float(lo <= r["fixers"] <= hi) for lo, hi in FIXERS), float(r["third"] - REAL)]


def points(r, grader):
    return r["luck"] - CHEAP * r["stranded"] if grader == "luck at 0.7" else r[grader]


def fit(by_set):
    """{grader: coefficients of TERMS}, each set counting the same."""
    out = {}
    for g in GRADERS:
        A, b = np.zeros((len(TERMS),) * 2), np.zeros(len(TERMS))
        for rows in by_set.values():
            rows = [r for r in rows if usable(r)]
            if rows:
                x, y = np.array([line(r) for r in rows]), np.array([points(r, g) for r in rows])
                A, b = A + x.T @ x / len(rows), b + x.T @ y / len(rows)
        out[g] = (np.linalg.pinv(A, hermitian=True) @ b).tolist()
    return out


def says(rule, r):
    """The lower of the two predictions for a row, or None if the rule can't use it."""
    return min(float(np.dot(rule[g], line(r))) for g in GRADERS) if usable(r) else None


def choose(rule, rows):
    """{unit: arm} where the rule builds three colors: the family it says most for."""
    best = {}
    for r in rows:
        s = says(rule, r)
        if s is not None and s > 0 and s > best.get(r["unit"], (0.0,))[0]:
            best[r["unit"]] = (s, r["arm"])
    return {u: a for u, (_, a) in best.items()}


def load(folder):
    """{set: rows}"""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        out.setdefault(r["set"], []).extend(r["rows"])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--design", required=True)
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    rows = {s: [r for r in x if r["sample"] == "player"] for s, x in load(a.folder).items()}
    design = fit({a.design: rows[a.design]})
    out = {s: {"design": design, "others": fit({t: x for t, x in rows.items() if t != s})} for s in rows}
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump({"terms": TERMS, "rules": out}, f, indent=1)
    print(f"rules for {len(out)} sets")  # the prices are in the report, if its checks pass


if __name__ == "__main__":
    main()
