"""Checks, readings and rules of V3 x the Safe Core promotion, and V3's land switches (PROTOCOL.md).

    python combo_report.py --results DIR --fit FIT --sets BLB ... TMT --json out.json > report.md

DIR holds same_pool.py's outputs for V0, V3 (the confirmation's), V0np and
V3np, and land_sim.py's land-SET.json.gz files. FIT is 2B's v2-fit artifact
(for eval/C+.json, K5). P0 failing stops the report before any reading and
exits 1.
"""

import argparse
import glob
import gzip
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
from same_pool_report import Data, cards_hash, combine, deck, fmt, k0_prepared, load_slim, prepare, win  # noqa: E402,F401

LABELS = ("V0", "V3", "V0np", "V3np")
PAIRS = (("V0np", "V0"), ("V3np", "V3"))  # (no promotion, with it)
MARGIN = 0.05
Z95 = 1.96
FACTS = ("lands", "q_mean", "cmc_mean", "n_colors", "duals")
STATS = ("mulligans", "screw_t3", "screw_t4", "flood_t5", "cast_t2", "cast_t3", "cast_t4", "curve_out",
         "color_screw_t3")


def slim(r):
    """The first deck (grades, colors, facts, rating, label) and the keys P0 compares."""
    key = lambda i: cards_hash(r["decks"][i])
    f = r["decks"][r["roles"]["first"]]
    first = {"cards": cards_hash(f), "win": f["win"], "rule_colors": f["rule_colors"],
             "facts": {x: f["facts"].get(x) for x in FACTS}, "rating": f.get("rating"), "label": f.get("label")}
    shown = {key(i) for i in r["shown"]}
    top = r["roles"]["top"]
    return {"id": r["id"], "kind": r["kind"], "in_training": r["in_training"], "roles": {"first": 0},
            "pool_n": sum(r["pool"].values()),
            "decks": [first], "gen": sorted(key(i) for i in r["generated"]), "shown": sorted(shown),
            "top": key(top), "top_rating": r["decks"][top].get("rating"),
            "hidden": [(r["decks"][i].get("label"), r["decks"][i]["rating"]) for i in r["generated"]
                       if key(i) not in shown]}


def load(results, cplus=None, min_pool=0):
    """The slimmed outputs; with min_pool, only pools of at least that many cards
    (basics aside), the same pools in every head."""
    runs = load_slim(results, slim, cplus)
    if min_pool:
        for sets in runs.values():
            for d in sets.values():
                d["records"] = [r for r in d["records"] if r["pool_n"] >= min_pool]
    return runs


def fmt0(r, d=2):
    """fmt, but a reading with no spread (the simulator's land-only stats, which
    its fixed seed makes exact given the land count) shows as exact."""
    if len(r) > 1 and r[1] is not None and math.isfinite(r[1]) and r[1] < 1e-9:
        return f"{r[0]:+.{d}f} (exact)"
    return fmt(r, d)


def label_collision(r):
    """A better deck that isn't shown has the first deck's variant name and rounded power
    (the promotion experiment's first amendment)."""
    f = deck(r, "first")
    return any(label == f.get("label") and round(rating) == round(f["rating"]) and rating > f["rating"]
               for label, rating in r.get("hidden", []))


def p0(runs, sets, allowed=None):
    """P0's failures; allowed counts, per pair, the first-deck mismatches a tie or a
    label collision explains."""
    allowed = defaultdict(Counter) if allowed is None else allowed
    fails = []
    for label in LABELS:
        if label not in runs:
            fails.append(f"{label}: no results")
            continue
        fails += [f"{label}: {x}" for x in k0_prepared(runs[label], sets)]
        want = label.startswith("V3")
        for s, d in runs[label].items():
            if bool(d.get("scorer")) != want:
                fails.append(f"{label} {s}: scorer is {d.get('scorer')!r}")
    if fails:
        return fails
    for s in sets:
        recs = {label: {r["id"]: r for r in runs[label][s]["records"]} for label in LABELS}
        ids = set(recs["V0"])
        for label in LABELS[1:]:
            if set(recs[label]) != ids:
                fails.append(f"{label} {s}: pools differ from V0's ({len(set(recs[label]) ^ ids)})")
        if fails:
            continue
        for i in ids:
            if len({tuple(recs[label][i]["gen"]) for label in LABELS}) != 1:
                fails.append(f"{s} {i}: the heads build different decks")
            for np_label, p_label in PAIRS:
                n, p = recs[np_label][i], recs[p_label][i]
                if n["shown"] != p["shown"]:
                    fails.append(f"{s} {i}: {np_label} and {p_label} show different decks")
                first = deck(n, "first")
                if first["cards"] == p["top"]:
                    continue
                if p.get("top_rating") is not None and first["rating"] == p["top_rating"]:
                    allowed[f"{np_label}/{p_label} tie"][s] += 1
                elif label_collision(n):
                    allowed[f"{np_label}/{p_label} label collision"][s] += 1
                else:
                    fails.append(f"{s} {i}: {np_label}'s first deck is not {p_label}'s top-rated deck")
    return fails


def paired(runs, head, base, judge, grading, sets, keep=None):
    """{set: first(head) - first(base)} over main pools in both."""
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


def interaction(runs, judge, grading, sets):
    """{set: (V3np - V3) - (V0np - V0)} per pool."""
    out = {}
    for s in sets:
        f = {label: {r["id"]: deck(r, "first") for r in runs[label][s]["records"] if r["kind"] == "main"}
             for label in LABELS}
        ids = sorted(set.intersection(*(set(f[label]) for label in LABELS)))
        w = lambda label, i: win(f[label][i], judge, grading)
        out[s] = np.array([(w("V3np", i) - w("V3", i)) - (w("V0np", i) - w("V0", i)) for i in ids])
    return out


def bounds(r):
    return r[0] - Z95 * r[1], r[0] + Z95 * r[1]


def zval(r):
    return r[0] / r[1] if r[1] and math.isfinite(r[1]) else 0.0


def per_set(runs, head, base, sets):
    out = {}
    for s in sets:
        row = {}
        for j in ("C", "C+"):
            x = paired(runs, head, base, j, "rule", [s])[s]
            row[j] = [float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x)))] if len(x) > 1 else None
        out[s] = row
    return out


def confirmed(R, sets_row, headline):
    """The confirmation's four ranking rules."""
    r = R["rule"]
    signs = [np.sign(R[g][j][0]) for g in GRADINGS for j in ("C", "C+")]
    return {
        "3 SEs on C_e and C+_e, 2 on D_e": zval(r["C"]) >= 3 and zval(r["C+"]) >= 3 and zval(r["D"]) >= 2,
        "deck score judge's upper bound not below -0.05": bounds(r["deck score"])[1] >= -MARGIN,
        "C_e and C+_e one sign under all colorings": len(set(signs)) == 1 and signs[0] > 0,
        "no headline set below -0.05 on C_e or C+_e": all(
            sets_row[s][j] is None or bounds(sets_row[s][j])[1] >= -MARGIN for s in headline for j in ("C", "C+")),
    }


def removal_holds(R, sets_row, headline):
    """The promotion experiment's rule."""
    return {
        "every judge's lower bound above -0.05": all(bounds(R["rule"][j])[0] > -MARGIN for j in JUDGE_NAMES),
        "C_e and C+_e above -0.05 under every coloring": all(
            bounds(R[g][j])[0] > -MARGIN for g in GRADINGS for j in ("C", "C+")),
        "no headline set below -0.05 on C_e or C+_e": all(
            sets_row[s][j] is None or bounds(sets_row[s][j])[1] >= -MARGIN for s in headline for j in ("C", "C+")),
    }


def decide(combined_ok, removal_ok):
    if not combined_ok:
        return "the combined change is not confirmed: nothing combined goes forward"
    if removal_ok:
        return "port V3 on the app without the promotion"
    return "port V3 alone; hold the promotion PR (removing it doesn't hold under V3)"


def pooled(vals):
    """(mean, se, n) of one pooled sample."""
    v = np.asarray(vals, dtype=float)
    if len(v) < 2:
        return float(v.mean()) if len(v) else float("nan"), float("nan"), len(v)
    return float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v))), len(v)


def transition(a, b):
    a, b = int(round(a)), int(round(b))
    return "same land count" if a == b else f"{a} → {b}"


def land_sims(results, sets):
    out = {}
    for path in sorted(glob.glob(os.path.join(results, "**", "land-*.json.gz"), recursive=True)):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        if d["set"] in sets:
            out[d["set"]] = d
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--fit", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--min-pool", type=int, default=0,
                    help="Sensitivity: only pools of at least this many cards, basics aside (added after the run)")
    args = ap.parse_args(argv)
    with open(os.path.join(args.fit, "eval", "C+.json"), encoding="utf-8") as f:
        cplus = json.load(f)
    runs = load(args.results, min_pool=args.min_pool)
    rep = {}
    P = print
    P("# V3 × the Safe Core promotion, and V3's land switches (pool3)\n")
    if args.min_pool:
        P(f"**Sensitivity reading, added after the run:** only pools of {args.min_pool} cards or more (basics "
          "aside). Shorter pools make Suggest Deck expect fewer spells than the graders do; the live app's "
          "pools are full. The rules below are shown for reference; the registered verdict is the full run's.\n")
    rep["min pool"] = args.min_pool
    allowed = defaultdict(Counter)
    fails = p0(runs, args.sets, allowed)
    rep["P0"] = {"pass": not fails, "failures": fails[:200], "failure count": len(fails),
                 "allowed": {k: dict(v) for k, v in allowed.items()}}
    P("## P0 checks\n")
    if fails:
        P(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:50]:
            P(f"- {x}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        raise SystemExit(1)
    P("Passed: every head has every set and passes K0; all four build the same decks in every pool; each "
      "no-promotion head shows its promotion head's decks and puts its top-rated deck first, except: "
      + (", ".join(f"{k} {sum(v.values())} ({dict(v)})" for k, v in allowed.items()) or "none") + ".\n")

    headline = Data(runs["V0"], cplus).headline
    flagged = sorted(set(args.sets) - set(headline))
    rep["headline sets"], rep["flagged sets"] = headline, flagged
    changed = lambda h, f: h["cards"] != f["cards"]

    READ = (("V3np", "V0"), ("V0np", "V0"), ("V3np", "V3"), ("V3", "V0"), ("V3np", "V0np"))
    R, C = {}, {}
    for head, base in READ:
        k = f"{head} − {base}"
        R[k] = {g: {j: combine(paired(runs, head, base, j, g, headline)) for j in JUDGE_NAMES} for g in GRADINGS}
        C[k] = {j: combine(paired(runs, head, base, j, "rule", headline, changed)) for j in JUDGE_NAMES}
    I = {g: {j: combine(interaction(runs, j, g, headline)) for j in JUDGE_NAMES} for g in GRADINGS}
    rep["readings"] = {k: {g: {j: list(x) for j, x in row[g].items()} for g in GRADINGS} for k, row in R.items()}
    rep["where the first deck changes"] = {k: {j: list(x) for j, x in row.items()} for k, row in C.items()}
    rep["interaction"] = {g: {j: list(x) for j, x in I[g].items()} for g in GRADINGS}

    P(f"## Part A (headline sets: {', '.join(headline)}; flagged: {', '.join(flagged)})\n")
    P("First deck minus first deck, paired by pool, win-rate points (SE) z; color rule unless marked.\n")
    P("| reading | pools | deck score | C_e | C+_e | D_e | C_e, C+_e registered | C_e, C+_e builder |\n"
      "|---|---|---|---|---|---|---|---|")
    for k, row in list(R.items()) + [("interaction: (V3np − V3) − (V0np − V0)", I)]:
        r = row["rule"]
        alt = lambda g: f"{fmt(row[g]['C'], 2)}; {fmt(row[g]['C+'], 2)}"
        P(f"| {k} | {r['C'][2]} | {fmt(r['deck score'])} | {fmt(r['C'])} | {fmt(r['C+'])} | {fmt(r['D'])} | "
          f"{alt('registered')} | {alt('builder')} |")
    P("\nWhere the first deck changes:\n\n| reading | pools | deck score | C_e | C+_e | D_e |\n|---|---|---|---|---|---|")
    for k, row in C.items():
        P(f"| {k} | {row['C'][2]} | " + " | ".join(fmt(row[j]) for j in JUDGE_NAMES) + " |")
    shares = {}
    for head, base in READ:
        n = ch = 0
        for s in headline:
            b = {r["id"]: deck(r, "first")["cards"] for r in runs[base][s]["records"] if r["kind"] == "main"}
            for r in runs[head][s]["records"]:
                if r["kind"] == "main":
                    n += 1
                    ch += deck(r, "first")["cards"] != b[r["id"]]
        shares[f"{head} − {base}"] = ch / max(1, n)
    rep["first deck changes"] = shares
    P("\nFirst deck changes: " + ", ".join(f"{k} {v:.1%}" for k, v in shares.items()))

    sets_rows = {k: per_set(runs, h, b, sorted(args.sets)) for k, (h, b) in
                 (("V3np − V0", ("V3np", "V0")), ("V3np − V3", ("V3np", "V3")))}
    rep["by set"] = sets_rows
    P("\n### By set\n\n| set | flagged | V3np − V0 C_e | V3np − V0 C+_e | V3np − V3 C_e | V3np − V3 C+_e |\n"
      "|---|---|---|---|---|---|")
    for s in sorted(args.sets):
        cells = [fmt(sets_rows[k][s][j]) if sets_rows[k][s][j] else "n/a" for k in sets_rows for j in ("C", "C+")]
        P(f"| {s} | {'yes' if s in flagged else ''} | " + " | ".join(cells) + " |")

    rule1 = confirmed(R["V3np − V0"], sets_rows["V3np − V0"], headline)
    rule2 = removal_holds(R["V3np − V3"], sets_rows["V3np − V3"], headline)
    verdict = decide(all(rule1.values()), all(rule2.values()))
    rep["rules"] = {"1. the combined change is confirmed": rule1, "2. removing the promotion holds under V3": rule2}
    rep["verdict"] = verdict
    P("\n## Rules\n")
    for name, rules in rep["rules"].items():
        P(f"**{name}:** {'holds' if all(rules.values()) else 'fails'}\n")
        for k, v in rules.items():
            P(f"- {k}: {'yes' if v else 'no'}")
        P("")
    P(f"**Verdict:** {verdict}.")

    # Part B.
    P("\n## Part B: V3's land switches (V3 − V0, 4.36; descriptive)\n")
    groups = defaultdict(lambda: {"wins": defaultdict(list), "facts": defaultdict(list)})
    for s in headline:
        b = {r["id"]: deck(r, "first") for r in runs["V0"][s]["records"] if r["kind"] == "main"}
        for r in runs["V3"][s]["records"]:
            if r["kind"] != "main":
                continue
            h, f = deck(r, "first"), b[r["id"]]
            if h["cards"] == f["cards"]:
                continue
            g = groups[transition(f["facts"]["lands"], h["facts"]["lands"])]
            for j in JUDGE_NAMES:
                g["wins"][j].append(win(h, j) - win(f, j))
            for x in FACTS:
                if h["facts"].get(x) is not None and f["facts"].get(x) is not None:
                    g["facts"][x].append(h["facts"][x] - f["facts"][x])
    order = sorted(groups, key=lambda k: (k != "same land count", -len(groups[k]["wins"]["C"])))
    rep["B1"] = {k: {"pools": len(groups[k]["wins"]["C"]),
                     "wins": {j: list(pooled(v)) for j, v in groups[k]["wins"].items()},
                     "facts": {x: float(np.mean(v)) for x, v in groups[k]["facts"].items() if v}} for k in order}
    P("### B1, transitions (V0's lands → V3's lands; pools where the first deck changes; pooled over sets)\n")
    P("| transition | pools | deck score | C_e | C+_e | D_e | Δ q_mean | Δ cmc_mean | Δ colors | Δ duals |\n"
      "|---|---|---|---|---|---|---|---|---|---|")
    for k in order:
        row = rep["B1"][k]
        fx = row["facts"]
        P(f"| {k} | {row['pools']} | " + " | ".join(fmt(row["wins"][j], 2) for j in JUDGE_NAMES) + " | "
          + " | ".join(f"{fx.get(x, float('nan')):+.2f}" for x in ("q_mean", "cmc_mean", "n_colors", "duals")) + " |")

    sims = land_sims(args.results, headline)
    rep["B2 sets"] = sorted(sims)
    sg = defaultdict(lambda: defaultdict(list))
    for s, d in sims.items():
        kept = {r["id"] for r in runs["V0"][s]["records"]}
        for p in d["pools"]:
            if p["id"] not in kept:
                continue
            k = transition(*p["lands"])
            for x in STATS:
                sg[k][x].append(p["stats"][1][x] - p["stats"][0][x])
    sorder = sorted(sg, key=lambda k: (k != "same land count", -len(sg[k]["mulligans"])))
    rep["B2"] = {k: {x: list(pooled(v)) for x, v in sg[k].items()} for k in sorder}
    P(f"\n### B2, the app's mana simulator (V3 − V0, percentage points of 10,000 hands; sets: "
      f"{', '.join(sorted(sims)) or 'none'})\n")
    P("| transition | pools | " + " | ".join(STATS) + " |\n|---|---|" + "---|" * len(STATS))
    for k in sorder:
        P(f"| {k} | {len(sg[k]['mulligans'])} | " + " | ".join(fmt0(rep["B2"][k][x], 2) for x in STATS) + " |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
