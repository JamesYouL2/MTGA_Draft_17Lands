"""Grade simulated decks with the second judge and compare heads (JUDGE2.md).

    python judge2_apply.py JUDGE2_JSON RATINGS SRC --compare NAME RESULTS HEAD BASE [...] \
        [--json out.json]

RATINGS holds each set's half-B ratings (SET/ratings_b.json.gz); SRC is a copy
of the app (its src/ gives card types, tags and mana values). Each --compare
reads the p3_decomp.py results under RESULTS (any depth) and reports HEAD minus
BASE, paired by draft, on the deck score judge (judge_win) and the second
judge, with SE = sqrt(sum of per-set SE^2) / sets as everywhere else.
RESULTS may be several folders joined by commas.
"""

import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "..", "..", "Tools", "DeckScoreFit"))
from judge2 import Judge  # noqa: E402
from p3_report import combine, fmt, load  # noqa: E402


class Counter:
    """Rule counts of a simulated deck's spells, from one set's card data."""

    def __init__(self, app_cls, ratings):
        self.app = app_cls(ratings)
        self.memo = {}
        self.missing = 0

    def counts(self, cards):
        key = tuple(cards)
        if key not in self.memo:
            named = {}
            for entry in cards:
                n, name = entry.split(" ", 1)
                named[name] = named.get(name, 0) + int(n)
            deck = self.app.deck(named)
            if deck is None:
                self.missing += 1
                self.memo[key] = None
            else:
                c = self.app.rule_counts(deck, [], [])
                self.memo[key] = {k: float(c[k]) for k in ("creatures", "removal", "early", "heavy")}
        return self.memo[key]


def merged(roots):
    sets = {}
    for root in roots.split(","):
        part, _ = load(root)
        for code, labels in part.items():
            for label, drafts in labels.items():
                sets.setdefault(code, {}).setdefault(label, {}).update(drafts)
    return sets


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("judge")
    ap.add_argument("ratings")
    ap.add_argument("src")
    ap.add_argument("--compare", nargs=4, action="append", metavar=("NAME", "RESULTS", "HEAD", "BASE"),
                    required=True)
    ap.add_argument("--json")
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    from features import App  # noqa: E402  (imports the app from src)

    judge = Judge(args.judge)
    counters = {}

    def counter(code):
        if code not in counters:
            found = glob.glob(os.path.join(args.ratings, "**", code, "ratings_b.json.gz"), recursive=True)
            counters[code] = Counter(App, found[0]) if found else None
        return counters[code]

    def grade(code, d):
        p = (d.get("sim") or {}).get("parts") or {}
        if p.get("judge_rating") is None or not p.get("cards"):
            return None
        c = counter(code)
        counts = c.counts(p["cards"]) if c else None
        if counts is None:
            return None
        return p["judge_win"], judge.win(p["judge_rating"], counts), counts

    rep = {}
    print("# The second judge on simulated decks (JUDGE2.md)\n")
    print("Head minus base, paired by draft, win-rate points (SE).\n")
    print("| comparison | drafts | deck score judge | second judge | creatures | removal | "
          "early plays | heavy |\n|---|---|---|---|---|---|---|---|")
    cache = {}
    for name, roots, head, base in args.compare:
        if roots not in cache:
            cache[roots] = merged(roots)
        sets = cache[roots]
        d1, d2, facts, n = {}, {}, {k: {} for k in ("creatures", "removal", "early", "heavy")}, 0
        for code, labels in sorted(sets.items()):
            if head not in labels or base not in labels:
                continue
            a, b, f = [], [], {k: [] for k in facts}
            for i, h in labels[head].items():
                o = labels[base].get(i)
                if not o:
                    continue
                gh, go = grade(code, h), grade(code, o)
                if gh is None or go is None:
                    continue
                a.append(gh[0] - go[0])
                b.append(gh[1] - go[1])
                for k in facts:
                    f[k].append(gh[2][k] - go[2][k])
            if a:
                d1[code], d2[code] = np.array(a), np.array(b)
                for k in facts:
                    facts[k][code] = np.array(f[k])
                n += len(a)
        if not d1:
            print(f"| {name} | 0 | | | | | | |")
            continue
        r = rep[name] = {
            "drafts": n, "deck_score": combine(d1), "second": combine(d2),
            "facts": {k: combine(v) for k, v in facts.items()},
            "second_per_set": {c: float(v.mean()) for c, v in d2.items()},
        }
        fx = r["facts"]
        print(f"| {name} | {n} | {fmt(*r['deck_score'])} | {fmt(*r['second'])} | "
              f"{fx['creatures'][0]:+.2f} | {fx['removal'][0]:+.2f} | {fx['early'][0]:+.2f} | "
              f"{fx['heavy'][0]:+.2f} |")
    print()
    missing = {c: k.missing for c, k in counters.items() if k and k.missing}
    if missing:
        print(f"Decks with a card missing from the set's data, left out: {missing}.\n")
    absent = sorted(c for c, k in counters.items() if k is None)
    if absent:
        print(f"Sets without half-B ratings, left out: {', '.join(absent)}.\n")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
