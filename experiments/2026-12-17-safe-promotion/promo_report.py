"""Checks, reading and rule of the Safe Core promotion experiment (PROTOCOL.md).

    python promo_report.py --results DIR --sets BLB ... TMT --cplus C+.json --json out.json > report.md

DIR holds same_pool.py's outputs for the heads base, head and gap3 (each file
names its label). P0 failing stops the report before any reading and exits 1.
"""

import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, "..", "2026-12-17-same-pool")
sys.path.insert(0, SP)
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-measurement"))
from same_pool import GRADINGS, JUDGE_NAMES  # noqa: E402
from same_pool_report import (Data, atypical_share, cards_hash, combine, deck, fmt, k0_prepared,  # noqa: E402
                              load_slim, prepare, win)

MARGIN = 0.05
Z95 = 1.96
LABELS = ("base", "head", "gap3")
FACTS = ("n_colors", "off2_pips", "off2_spells", "src_short", "src_off2", "lands", "duals", "basics",
         "cmc_mean", "q_mean", "creatures", "removal")


def slim(r):
    """What the report reads of one record: the first deck (its grades, label,
    colors, facts and K5 flag) and the keys of the others it checks."""
    key = lambda i: cards_hash(r["decks"][i])
    f = r["decks"][r["roles"]["first"]]
    first = {"cards": cards_hash(f), "win": f["win"], "label": f.get("label"), "rule_colors": f["rule_colors"],
             "facts": {x: f["facts"].get(x) for x in FACTS}, "atypical": f.get("atypical")}
    first["rating"] = f.get("rating")
    safe = r["roles"].get("safe")
    shown = {key(i) for i in r["shown"]}
    hidden = [(r["decks"][i].get("label"), r["decks"][i]["rating"]) for i in r["generated"] if key(i) not in shown]
    return {"id": r["id"], "kind": r["kind"], "in_training": r["in_training"], "fires": r["fires"],
            "roles": {"first": 0}, "decks": [first], "hidden": hidden,
            "gen": sorted(key(i) for i in r["generated"]),
            "shown": sorted(key(i) for i in r["shown"]), "top": key(r["roles"]["top"]),
            "top_rating": r["decks"][r["roles"]["top"]].get("rating"),
            "safe": None if safe is None else key(safe)}


def load(results, cplus):
    return load_slim(results, slim, cplus)


cards_key = cards_hash


def label_collision(r):
    """Suggest Deck keys its entries by display label ("G Splash U [Est: 3.5 wins]
    (Power: 77)"): a later deck with the same label takes an earlier one's place
    and the earlier deck isn't shown. True if a better deck that isn't shown has
    the first deck's variant name and rounded power."""
    f = deck(r, "first")
    return any(label == f.get("label") and round(rating) == round(f["rating"]) and rating > f["rating"]
               for label, rating in r.get("hidden", []))


def p0(runs, sets, collisions=None, ties=None):
    """P0's failures; collisions and ties (Counters) count the first-deck mismatches
    that a label collision or a tie for the top rating explains (PROTOCOL.md,
    amendments)."""
    collisions = Counter() if collisions is None else collisions
    ties = Counter() if ties is None else ties
    fails = []
    for label in LABELS:
        if label not in runs:
            fails.append(f"{label}: no results")
            continue
        fails += [f"{label}: {x}" for x in k0_prepared(runs[label], sets)]
    if fails:
        return fails
    for s in sets:
        base = {r["id"]: r for r in runs["base"][s]["records"]}
        head = {r["id"]: r for r in runs["head"][s]["records"]}
        if set(base) != set(head):
            fails.append(f"{s}: base and head have different pools ({len(set(base) ^ set(head))} differ)")
            continue
        for i, b in base.items():
            h = head[i]
            if b["gen"] != h["gen"]:
                fails.append(f"{s} {i}: base and head build different decks")
            if b["shown"] != h["shown"]:
                fails.append(f"{s} {i}: base and head show different decks")
            mismatch = cards_key(deck(h, "first")) != b["top"]
            if mismatch and b.get("top_rating") is not None and deck(h, "first")["rating"] == b["top_rating"]:
                ties[s] += 1
            elif mismatch and label_collision(h):
                collisions[s] += 1
            elif cards_key(deck(h, "first")) != b["top"]:
                fails.append(f"{s} {i}: head's first deck is not base's top-rated deck")
            if b["fires"] and cards_key(deck(b, "first")) != b["safe"]:
                fails.append(f"{s} {i}: base's promotion fired but its first deck isn't Safe Core")
    return fails


def paired(runs, head, base, judge, grading, sets, keep=None):
    """{set: head first - base first} over pools in both."""
    out = {}
    for s in sets:
        b = {r["id"]: r for r in runs[base][s]["records"] if r["kind"] == "main"}
        vals = []
        for r in runs[head][s]["records"]:
            o = b.get(r["id"])
            if o is None or r["kind"] != "main":
                continue
            h, f = deck(r, "first"), deck(o, "first")
            if keep is not None and not keep(h, f):
                continue
            vals.append(win(h, judge, grading) - win(f, judge, grading))
        out[s] = np.array(vals)
    return out


def bounds(r):
    return r[0] - Z95 * r[1], r[0] + Z95 * r[1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--cplus", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    with open(args.cplus, encoding="utf-8") as f:
        cplus = json.load(f)
    runs = load(args.results, cplus)
    rep = {}
    P = print
    P("# Safe Core promotion: head (no promotion) vs base (4.36)\n")
    collisions, ties = Counter(), Counter()
    fails = p0(runs, args.sets, collisions, ties)
    rep["P0"] = {"pass": not fails, "failures": fails[:200], "failure count": len(fails),
                 "head first not base top, explained by a label collision": dict(collisions),
                 "head first not base top, tied for the top rating": dict(ties)}
    P("## P0 checks\n")
    if fails:
        P(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:50]:
            P(f"- {x}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        raise SystemExit(1)
    P("Passed: every head has every set and passes K0; base and head build and show the same decks in "
      "every pool; head's first deck is base's top-rated deck (except where a label collision hides "
      f"the top deck: {sum(collisions.values())} pools, {dict(collisions)}; or where two decks tie for "
      f"the top rating: {sum(ties.values())} pools, {dict(ties)}); base's fired promotions put "
      "Safe Core first.\n")

    data = Data(runs["base"], cplus)
    headline = data.headline
    flagged = sorted(set(args.sets) - set(headline))
    rep["headline sets"], rep["flagged sets"] = headline, flagged
    changed = lambda h, f: cards_key(h) != cards_key(f)

    R = {}
    for head in ("head", "gap3"):
        for name, keep in (("all pools", None), ("pools where the first deck changes", changed)):
            row = {g: {j: combine(paired(runs, head, "base", j, g, headline, keep)) for j in JUDGE_NAMES}
                   for g in GRADINGS}
            R[f"{head} - base, {name}"] = row
    rep["readings"] = {k: {g: {j: list(v) for j, v in row[g].items()} for g in row} for k, row in R.items()}
    P(f"## Readings (headline sets: {', '.join(headline)}; flagged: {', '.join(flagged) or 'none'})\n")
    P("First deck, head minus base, paired by pool, win-rate points (SE) z; color rule unless marked.\n")
    P("| reading | pools | deck score | C | C+ | D | C, C+ registered | C, C+ builder |\n|---|---|---|---|---|---|---|---|")
    for k, row in R.items():
        r = row["rule"]
        alt = lambda g: f"{fmt(row[g]['C'], 2)}; {fmt(row[g]['C+'], 2)}"
        P(f"| {k} | {r['C'][2]} | {fmt(r['deck score'])} | {fmt(r['C'])} | {fmt(r['C+'])} | {fmt(r['D'])} | "
          f"{alt('registered')} | {alt('builder')} |")

    # Shares and what changes.
    n = Counter()
    facts = defaultdict(list)
    for s in headline:
        b = {r["id"]: r for r in runs["base"][s]["records"] if r["kind"] == "main"}
        for r in runs["head"][s]["records"]:
            if r["kind"] != "main":
                continue
            n["pools"] += 1
            h, f = deck(r, "first"), deck(b[r["id"]], "first")
            if not changed(h, f):
                continue
            n["changed"] += 1
            label = h.get("label") or ""
            n["head first is soup"] += label == "Good Stuff (Soup)"
            n["head first is a splash entry"] += label.startswith("Splash")
            n["head first has 3+ rule colors"] += len(h["rule_colors"][0]) >= 3
            for x in FACTS:
                facts[x].append(h["facts"][x] - f["facts"][x])
    rep["shares"] = {"pools": n["pools"], "first deck changes": n["changed"] / max(1, n["pools"]),
                     **{k: v / max(1, n["changed"]) for k, v in n.items() if k.startswith("head first")}}
    rep["facts where changed"] = {x: float(np.mean(v)) if v else float("nan") for x, v in facts.items()}
    P(f"\nThe first deck changes in {rep['shares']['first deck changes']:.1%} of {n['pools']} headline pools. "
      "Where it does, head's first deck is: " + ", ".join(
          f"{k[len('head first '):]} {v:.0%}" for k, v in rep["shares"].items() if k.startswith("head first")))
    P("\nFacts, head first − base first, where it changes: "
      + ", ".join(f"{x} {v:+.2f}" for x, v in rep["facts where changed"].items()))

    typ = {}
    for label in ("base", "head"):
        typ[label] = atypical_share(runs[label])
    rep["atypical first decks"] = typ
    pct = lambda x: "n/a" if x is None else f"{x:.1%}"
    P(f"\nAtypical first decks (same-pool K5): base {pct(typ['base'])}, head {pct(typ['head'])}")

    by_set = {}
    P("\n### By set (head − base, all pools)\n\n| set | flagged | deck score | C | C+ | D |\n|---|---|---|---|---|---|")
    for s in sorted(args.sets):
        row = {}
        for j in JUDGE_NAMES:
            v = paired(runs, "head", "base", j, "rule", [s])[s]
            row[j] = [float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v)))] if len(v) > 1 else None
        by_set[s] = row
        P(f"| {s} | {'yes' if s in flagged else ''} | " + " | ".join(fmt(row[j]) if row[j] else "n/a" for j in JUDGE_NAMES) + " |")
    rep["by set"] = by_set

    main_row = R["head - base, all pools"]
    lower_ok = all(bounds(main_row["rule"][j])[0] > -MARGIN for j in JUDGE_NAMES)
    colorings_ok = all(bounds(main_row[g][j])[0] > -MARGIN for g in GRADINGS for j in ("C", "C+"))
    sets_ok = all(by_set[s][j] is None or bounds(by_set[s][j])[1] >= -MARGIN for s in headline for j in ("C", "C+"))
    fail = any(bounds(main_row["rule"][j])[1] < -MARGIN for j in JUDGE_NAMES)
    improvement = all(main_row["rule"][j][0] / main_row["rule"][j][1] >= 3 for j in ("C", "C+")
                      if main_row["rule"][j][1])
    verdict = ("remove the promotion" if lower_ok and colorings_ok and sets_ok else
               "fail" if fail else "inconclusive")
    rep["rule"] = {"lower bounds above -0.05 (all judges)": lower_ok,
                   "C, C+ above -0.05 under every coloring": colorings_ok,
                   "no headline set below -0.05 on C or C+": sets_ok,
                   "a judge clearly worse (fail)": fail, "improvement (3 SEs on C and C+)": improvement,
                   "verdict": verdict}
    P("\n## Rule\n")
    for k, v in rep["rule"].items():
        P(f"- {k}: {v}")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
