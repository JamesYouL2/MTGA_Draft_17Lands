"""Checks, readings and rules of the refit deck score run, 2B (PROTOCOL.md).

    python v2_report.py --results DIR --fit FIT --sets BLB ... TMT --json out.json > report.md

DIR holds same_pool.py's outputs for V0 ... V5 (each file names its label);
FIT is v2_fit.py's output folder (fit.json and eval/C+.json). P0 failing stops
the report before any reading and exits 1.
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
from guard import CHANGES  # noqa: E402

MARGIN = 0.05
Z95 = 1.96
LABELS = ("V0", "V1", "V2", "V3", "V4", "V5")
CANDIDATES = LABELS[1:]
FACTS = ("n_colors", "off2_pips", "off2_spells", "src_short", "lands", "duals", "cmc_mean", "q_mean",
         "q_min", "creatures", "removal", "early")
NAME = {"deck score": "deck score", "C": "C_e", "C+": "C+_e", "D": "D_e"}


def slim(r):
    """What the report reads of one record: the first deck (grades, colors, facts,
    K5 flag), E3's changed decks (grades) and the keys of the builds."""
    f = r["decks"][r["roles"]["first"]]
    first = {"cards": cards_hash(f), "win": f["win"], "rule_colors": f["rule_colors"],
             "facts": {x: f["facts"].get(x) for x in FACTS}, "atypical": f.get("atypical")}
    decks, guard = [first], {}
    for change, i in (r.get("guard") or {}).items():
        decks.append({"win": r["decks"][i]["win"]})
        guard[change] = len(decks) - 1
    return {"id": r["id"], "kind": r["kind"], "in_training": r["in_training"], "roles": {"first": 0},
            "decks": decks, "guard": guard, "guard_v": r.get("guard_v") or {},
            "gen": sorted(cards_hash(r["decks"][i]) for i in r["generated"]),
            "pool_n": sum(r["pool"].values())}


def load(results, cplus):
    return load_slim(results, slim, cplus)


cards_key = cards_hash


def p0(runs, sets, fit, labels=LABELS):
    """P0's failures for V0 and the candidates in labels."""
    fails = []
    for label in labels:
        if label not in runs:
            fails.append(f"{label}: no results")
            continue
        fails += [f"{label}: {x}" for x in k0_prepared(runs[label], sets)]
        want_scorer = label != "V0"
        for s, d in runs[label].items():
            if bool(d.get("scorer")) != want_scorer:
                fails.append(f"{label} {s}: scorer is {d.get('scorer')!r}")
            if not d.get("guard_spec"):
                fails.append(f"{label} {s}: no E3 (guard) score")
    for name in labels:
        if name not in fit.get("V", {}) or name not in fit.get("E1", {}):
            fails.append(f"fit: {name} missing from fit.json")
    split = fit.get("split", {})
    if split.get("development ids sha256") == split.get("evaluation ids sha256"):
        fails.append("fit: development and evaluation halves are the same")
    if fails:
        return fails
    gen = lambda r: r["gen"]
    for s in sets:
        base = {r["id"]: r for r in runs["V0"][s]["records"]}
        for label in labels[1:]:
            other = {r["id"]: r for r in runs[label][s]["records"]}
            if set(base) != set(other):
                fails.append(f"{label} {s}: pools differ from V0's ({len(set(base) ^ set(other))})")
                continue
            for i, b in base.items():
                if gen(b) != gen(other[i]):
                    fails.append(f"{label} {s} {i}: builds different decks from V0")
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


def pct(x, d=1):
    return "n/a" if x is None else f"{x:.{d}%}"


def bounds(r):
    return r[0] - Z95 * r[1], r[0] + Z95 * r[1]


def zval(r):
    return r[0] / r[1] if r[1] and math.isfinite(r[1]) else 0.0


def e3(runs, label, sets):
    """{change: {"V": share, "C+": share, "deck score": share, "pools": n}}: the share of
    pools where the changed deck rates above the original."""
    n, up = Counter(), defaultdict(Counter)
    for s in sets:
        for r in runs[label][s]["records"]:
            if r["kind"] != "main" or not r.get("guard"):
                continue
            first = deck(r, "first")
            for change, i in r["guard"].items():
                n[change] += 1
                up[change]["V"] += r["guard_v"][change] > 0
                for j in ("C+", "deck score"):
                    up[change][j] += win(r["decks"][i], j) > win(first, j)
    return {c: {"pools": n[c], **{k: up[c][k] / n[c] for k in ("V", "C+", "deck score")}}
            for c in CHANGES if n[c]}


def e3_pass(shares):
    return {c: v["V"] <= max(0.10, 2 * max(v["C+"], v["deck score"])) for c, v in shares.items()}


def choose(rules):
    """(verdict, chosen V or None): the smallest qualifying V whose gain is at least
    80% of the largest qualifying gain, if its C_e gain is at least 0.10."""
    qual = [v for v in CANDIDATES if rules[v]["qualifies"]]
    if not qual:
        return "no V qualifies: the linear refit fails here", None
    best = max(rules[v]["gain (mean of C_e, C+_e)"] for v in qual)
    chosen = next(v for v in qual if rules[v]["gain (mean of C_e, C+_e)"] >= 0.8 * best)
    if rules[chosen]["C_e"] < 0.10:
        return f"{chosen} would be chosen, but its C_e gain is under 0.10: no practical gain", None
    return f"chosen {chosen}", chosen


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--fit", required=True, help="v2_fit.py's output folder")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--min-pool", type=int, default=0,
                    help="After P0, keep only pools of at least this many cards (a sensitivity reading)")
    args = ap.parse_args(argv)
    with open(os.path.join(args.fit, "fit.json"), encoding="utf-8") as f:
        fit = json.load(f)
    with open(os.path.join(args.fit, "eval", "C+.json"), encoding="utf-8") as f:
        cplus = json.load(f)
    runs = load(args.results, cplus)
    rep = {}
    P = print
    P("# A refit deck score for Suggest Deck's ranking (2B): V1-V5 against V0 (4.36)\n")
    fails = p0(runs, args.sets, fit)
    rep["P0"] = {"pass": not fails, "failures": fails[:200], "failure count": len(fails)}
    P("## P0 checks\n")
    if fails:
        P(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:50]:
            P(f"- {x}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        raise SystemExit(1)
    P("Passed: every V has every set and passes K0; V0 is the unchanged app and V1-V5 rank by their "
      "score; all Vs have the same pools and build the same decks in every pool; the fit has every V; "
      "the development and evaluation halves differ.\n")
    rep["charge"] = sorted({d.get("charge", "full") for sets in runs.values() for d in sets.values()})
    P(f"Missing spells charged against: {', '.join('each pool' if c == 'pool' else '45 cards' for c in rep['charge'])}.\n")
    rep["min pool"] = args.min_pool
    if args.min_pool:
        for sets in runs.values():
            for d in sets.values():
                d["records"] = [r for r in d["records"] if r["pool_n"] >= args.min_pool]
        P(f"**Sensitivity reading:** from here on, only pools of {args.min_pool} cards or more (basics not "
          f"counted): {sum(len(d['records']) for d in runs['V0'].values())} pools.\n")

    data = Data(runs["V0"], cplus)
    headline = data.headline
    flagged = sorted(set(args.sets) - set(headline))
    rep["headline sets"], rep["flagged sets"] = headline, flagged

    P("## E1, held-out prediction on the evaluation half (report only)\n")
    P(f"Split: salt {fit['split']['salt']}, {fit['split']['development decks']} development decks, "
      f"{fit['split']['evaluation decks']} evaluation decks.\n")
    P("| V | columns | dropped (wrong sign) | gain over controls (1e-4/game) | slope (SE) |\n|---|---|---|---|---|")
    for name in LABELS:
        e, v = fit["E1"][name], fit["V"][name]
        P(f"| {name} | {len(v['columns'])} | {', '.join(v['dropped']) or '-'} | {e['gain']:.2f} | "
          f"{e['slope']:.3f} ({e['slope_se']:.3f}) |")
    rep["E1"] = fit["E1"]
    rep["dropped"] = {k: v["dropped"] for k, v in fit["V"].items()}

    changed = lambda h, f: cards_key(h) != cards_key(f)
    R, C = {}, {}
    for v in CANDIDATES:
        R[v] = {g: {j: combine(paired(runs, v, "V0", j, g, headline)) for j in JUDGE_NAMES} for g in GRADINGS}
        C[v] = {j: combine(paired(runs, v, "V0", j, "rule", headline, changed)) for j in JUDGE_NAMES}
    rep["E2"] = {v: {g: {j: list(x) for j, x in R[v][g].items()} for g in GRADINGS} for v in CANDIDATES}
    rep["E2 where the first deck changes"] = {v: {j: list(x) for j, x in C[v].items()} for v in CANDIDATES}
    P(f"\n## E2, ranking (headline sets: {', '.join(headline)}; flagged: {', '.join(flagged) or 'none'})\n")
    P("First deck, V_k minus V0, paired by pool, win-rate points (SE) z; color rule unless marked.\n")
    P("| V | pools | deck score | C_e | C+_e | D_e | C_e, C+_e registered | C_e, C+_e builder |\n"
      "|---|---|---|---|---|---|---|---|")
    for v in CANDIDATES:
        r = R[v]["rule"]
        alt = lambda g: f"{fmt(R[v][g]['C'], 2)}; {fmt(R[v][g]['C+'], 2)}"
        P(f"| {v} | {r['C'][2]} | {fmt(r['deck score'])} | {fmt(r['C'])} | {fmt(r['C+'])} | {fmt(r['D'])} | "
          f"{alt('registered')} | {alt('builder')} |")
    P("\nWhere the first deck changes:\n\n| V | pools | deck score | C_e | C+_e | D_e |\n|---|---|---|---|---|---|")
    for v in CANDIDATES:
        P(f"| {v} | {C[v]['C'][2]} | " + " | ".join(fmt(C[v][j]) for j in JUDGE_NAMES) + " |")

    # What changes, and typical decks.
    rep["what changes"], rep["atypical first decks"] = {}, {}
    typ0 = atypical_share(runs["V0"])
    rep["atypical first decks"]["V0"] = typ0
    P("\n### What changes (headline pools)\n")
    P("| V | first deck changes | colors change | splash added | 3+ rule colors | atypical first decks | "
      + " | ".join(FACTS) + " |\n|" + "---|" * (6 + len(FACTS)))
    P(f"| V0 | | | | | {pct(typ0)} |" + " |" * len(FACTS))
    for v in CANDIDATES:
        n, facts = Counter(), defaultdict(list)
        for s in headline:
            b = {r["id"]: r for r in runs["V0"][s]["records"] if r["kind"] == "main"}
            for r in runs[v][s]["records"]:
                if r["kind"] != "main":
                    continue
                n["pools"] += 1
                h, f = deck(r, "first"), deck(b[r["id"]], "first")
                if not changed(h, f):
                    continue
                n["changed"] += 1
                n["colors"] += sorted(h["rule_colors"][0][:2]) != sorted(f["rule_colors"][0][:2])
                n["splash"] += len(h["rule_colors"][1]) > len(f["rule_colors"][1])
                n["3+"] += len(h["rule_colors"][0]) >= 3
                for x in FACTS:
                    facts[x].append(h["facts"][x] - f["facts"][x])
        typ = atypical_share(runs[v])
        ch = max(1, n["changed"])
        w = {"first deck changes": n["changed"] / max(1, n["pools"]), "colors change": n["colors"] / ch,
             "splash added": n["splash"] / ch, "3+ rule colors": n["3+"] / ch,
             "facts": {x: float(np.mean(vals)) if vals else float("nan") for x, vals in facts.items()}}
        rep["what changes"][v], rep["atypical first decks"][v] = w, typ
        P(f"| {v} | {w['first deck changes']:.1%} | {w['colors change']:.0%} | {w['splash added']:.0%} | "
          f"{w['3+ rule colors']:.0%} | {pct(typ)} | " + " | ".join(f"{w['facts'].get(x, float('nan')):+.2f}"
                                                                for x in FACTS) + " |")

    by_set = {}
    P("\n### By set, C_e (V_k − V0, all pools)\n\n| set | flagged | " + " | ".join(CANDIDATES)
      + " |\n|---|---|" + "---|" * len(CANDIDATES))
    for s in sorted(args.sets):
        row = {}
        for v in CANDIDATES:
            x = paired(runs, v, "V0", "C", "rule", [s])[s]
            row[v] = [float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x)))] if len(x) > 1 else None
        by_set[s] = row
        P(f"| {s} | {'yes' if s in flagged else ''} | " + " | ".join(fmt(row[v]) if row[v] else "n/a"
                                                                   for v in CANDIDATES) + " |")
    rep["by set, C_e"] = by_set

    P("\n## E3, deliberately bad decks (headline pools; the first N main pools of each set)\n")
    P("Share of pools where the changed deck rates above the original: V on the builder's half, "
      "C+_e and the deck score judge on the grading half. Passes if V's share ≤ max(10%, 2 × the larger "
      "of the other two).\n")
    P("| V | " + " | ".join(CHANGES) + " |\n|---|" + "---|" * len(CHANGES))
    rep["E3"] = {}
    for v in LABELS:
        sh = e3(runs, v, headline)
        ok = e3_pass(sh)
        rep["E3"][v] = {"shares": sh, "pass": ok}
        P(f"| {v} | " + " | ".join(
            (f"{sh[c]['V']:.0%} (C+_e {sh[c]['C+']:.0%}, deck score {sh[c]['deck score']:.0%}; n {sh[c]['pools']})"
             + ("" if ok[c] else " **fails**")) if c in sh else "n/a" for c in CHANGES) + " |")

    P("\n## Rules\n")
    rules = {}
    for v in CANDIDATES:
        r = R[v]["rule"]
        r1 = zval(r["C"]) >= 3 and zval(r["C+"]) >= 3 and zval(r["D"]) >= 2
        r2 = bounds(r["deck score"])[1] >= -MARGIN
        signs = [np.sign(R[v][g][j][0]) for g in GRADINGS for j in ("C", "C+")]
        r3 = len(set(signs)) == 1 and signs[0] != 0
        r4 = bool(rep["E3"][v]["pass"]) and all(rep["E3"][v]["pass"].values()) and \
            len(rep["E3"][v]["pass"]) == len(CHANGES)
        gain = (r["C"][0] + r["C+"][0]) / 2
        rules[v] = {"1. 3 SEs on C_e and C+_e, 2 on D_e": r1, "2. deck score judge not clearly worse": r2,
                    "3. C_e and C+_e one sign under all colorings": r3, "4. E3 passes": r4,
                    "qualifies": r1 and r2 and r3 and r4, "gain (mean of C_e, C+_e)": gain, "C_e": r["C"][0]}
    rep["rules"] = rules
    P("| V | 1. z C_e, C+_e, D_e | 2. deck score upper bound | 3. one sign | 4. E3 | qualifies | gain |\n"
      "|---|---|---|---|---|---|---|")
    for v in CANDIDATES:
        r, q = R[v]["rule"], rules[v]
        P(f"| {v} | {zval(r['C']):+.1f}, {zval(r['C+']):+.1f}, {zval(r['D']):+.1f} "
          f"{'yes' if q['1. 3 SEs on C_e and C+_e, 2 on D_e'] else 'no'} | "
          f"{bounds(r['deck score'])[1]:+.3f} {'yes' if q['2. deck score judge not clearly worse'] else 'no'} | "
          f"{'yes' if q['3. C_e and C+_e one sign under all colorings'] else 'no'} | "
          f"{'yes' if q['4. E3 passes'] else 'no'} | {'**yes**' if q['qualifies'] else 'no'} | {q['gain (mean of C_e, C+_e)']:+.3f} |")

    verdict, chosen = choose(rules)
    rep["verdict"], rep["chosen"] = verdict, chosen
    P(f"\n**Verdict:** {verdict}.")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
