"""Checks, readings and rules of the V2/V3 confirmation on fresh pools (PROTOCOL.md).

    python confirm_report.py --results DIR --fit FIT --sets BLB ... TMT --json out.json > report.md

DIR holds same_pool.py's outputs for V0, V2 and V3; FIT is 2B's v2-fit
artifact (fit.json and eval/C+.json). P0 failing stops the report before any
reading and exits 1. That every pool leaves out pool1 and pool2 drafts is
checked in the pools job, which fails otherwise.
"""

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(HERE, "..", "2026-12-17-deck-score-v2")
sys.path.insert(0, V2)
import v2_report as vr  # noqa: E402
from v2_report import GRADINGS, JUDGE_NAMES, bounds, combine, e3, fmt, paired, pct, zval  # noqa: E402
from same_pool_report import atypical_share  # noqa: E402
from guard import CHANGES  # noqa: E402

LABELS = ("V0", "V2", "V3")
CANDIDATES = LABELS[1:]
MARGIN = 0.05
MIN_V3_GAIN = 0.03


def e3_pass(shares):
    """V's share at most max(10%, 2x the deck score judge's), for every change."""
    return {c: v["V"] <= max(0.10, 2 * v["deck score"]) for c, v in shares.items()}


def per_set(runs, head, base, judges, sets):
    """{set: {judge: [mean, se] or None}}, head first - base first."""
    out = {}
    for s in sets:
        row = {}
        for j in judges:
            x = paired(runs, head, base, j, "rule", [s])[s]
            row[j] = [float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x)))] if len(x) > 1 else None
        out[s] = row
    return out


def confirmed(R, sets_row, headline):
    """The four ranking rules for one candidate: {rule: bool}."""
    r = R["rule"]
    signs = [np.sign(R[g][j][0]) for g in GRADINGS for j in ("C", "C+")]
    return {
        "1. 3 SEs on C_e and C+_e, 2 on D_e": zval(r["C"]) >= 3 and zval(r["C+"]) >= 3 and zval(r["D"]) >= 2,
        "2. deck score judge's upper bound not below -0.05": bounds(r["deck score"])[1] >= -MARGIN,
        "3. C_e and C+_e one sign under all colorings": len(set(signs)) == 1 and signs[0] > 0,
        "4. no headline set below -0.05 on C_e or C+_e": all(
            sets_row[s][j] is None or bounds(sets_row[s][j])[1] >= -MARGIN for s in headline for j in ("C", "C+")),
    }


def choose(ok, diff):
    """(verdict, chosen): ok is {V: confirmed?}, diff is V3 - V2 by judge (mean, se, n)."""
    if ok["V2"] and ok["V3"]:
        v3 = (zval(diff["C"]) >= 3 and zval(diff["C+"]) >= 3
              and (diff["C"][0] + diff["C+"][0]) / 2 >= MIN_V3_GAIN)
        return ("both confirmed; V3 beats V2 by the rule" if v3 else
                "both confirmed; V3 does not beat V2 by the rule, so the smaller goes forward"), "V3" if v3 else "V2"
    if ok["V2"] or ok["V3"]:
        v = "V2" if ok["V2"] else "V3"
        return f"only {v} confirmed", v
    return "neither confirmed", None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--fit", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    with open(os.path.join(args.fit, "fit.json"), encoding="utf-8") as f:
        fit = json.load(f)
    with open(os.path.join(args.fit, "eval", "C+.json"), encoding="utf-8") as f:
        cplus = json.load(f)
    runs = vr.load(args.results, cplus)
    rep = {}
    P = print
    P("# Confirming V2 and V3 on fresh pools (pool3), against V0 (4.36)\n")
    fails = vr.p0(runs, args.sets, fit, LABELS)
    rep["P0"] = {"pass": not fails, "failures": fails[:200], "failure count": len(fails)}
    P("## P0 checks\n")
    if fails:
        P(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:50]:
            P(f"- {x}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        raise SystemExit(1)
    P("Passed: every head has every set and passes K0; V0 is the unchanged app and V2, V3 rank by "
      "their score; all heads have the same pools and build the same decks in every pool. (The pools "
      "job checked that no pool1 or pool2 draft is used.)\n")

    data = vr.Data(runs["V0"], cplus)
    headline = data.headline
    flagged = sorted(set(args.sets) - set(headline))
    rep["headline sets"], rep["flagged sets"] = headline, flagged

    changed = lambda h, f: vr.cards_key(h) != vr.cards_key(f)
    lands_differ = lambda h, f: h["facts"]["lands"] != f["facts"]["lands"]
    lands_same = lambda h, f: changed(h, f) and not lands_differ(h, f)
    R, C, L = {}, {}, {}
    for v in CANDIDATES:
        R[v] = {g: {j: combine(paired(runs, v, "V0", j, g, headline)) for j in JUDGE_NAMES} for g in GRADINGS}
        C[v] = {j: combine(paired(runs, v, "V0", j, "rule", headline, changed)) for j in JUDGE_NAMES}
        L[v] = {name: {j: combine(paired(runs, v, "V0", j, "rule", headline, keep)) for j in JUDGE_NAMES}
                for name, keep in (("land count differs", lands_differ), ("same land count", lands_same))}
    D = {j: combine(paired(runs, "V3", "V2", j, "rule", headline)) for j in JUDGE_NAMES}
    rep["E2"] = {v: {g: {j: list(x) for j, x in R[v][g].items()} for g in GRADINGS} for v in CANDIDATES}
    rep["E2 where the first deck changes"] = {v: {j: list(x) for j, x in C[v].items()} for v in CANDIDATES}
    rep["E2 by land count"] = {v: {k: {j: list(x) for j, x in row.items()} for k, row in L[v].items()}
                               for v in CANDIDATES}
    rep["V3 - V2"] = {j: list(x) for j, x in D.items()}

    P(f"## E2, ranking (headline sets: {', '.join(headline)}; flagged: {', '.join(flagged) or 'none'})\n")
    P("First deck, paired by pool, win-rate points (SE) z; color rule unless marked.\n")
    P("| reading | pools | deck score | C_e | C+_e | D_e | C_e, C+_e registered | C_e, C+_e builder |\n"
      "|---|---|---|---|---|---|---|---|")
    for v in CANDIDATES:
        r = R[v]["rule"]
        alt = lambda g: f"{fmt(R[v][g]['C'], 2)}; {fmt(R[v][g]['C+'], 2)}"
        P(f"| {v} − V0 | {r['C'][2]} | {fmt(r['deck score'])} | {fmt(r['C'])} | {fmt(r['C+'])} | {fmt(r['D'])} | "
          f"{alt('registered')} | {alt('builder')} |")
    P(f"| V3 − V2 | {D['C'][2]} | " + " | ".join(fmt(D[j]) for j in JUDGE_NAMES) + " | | |")
    P("\nWhere the first deck changes, and by whether its land count changes:\n")
    P("| V − V0 | pools | deck score | C_e | C+_e | D_e |\n|---|---|---|---|---|---|")
    for v in CANDIDATES:
        P(f"| {v}, first deck changes | {C[v]['C'][2]} | " + " | ".join(fmt(C[v][j]) for j in JUDGE_NAMES) + " |")
        for k, row in L[v].items():
            P(f"| {v}, {k} | {row['C'][2]} | " + " | ".join(fmt(row[j]) for j in JUDGE_NAMES) + " |")

    rep["what changes"], rep["atypical first decks"] = {}, {"V0": atypical_share(runs["V0"])}
    P("\n### What changes (headline pools)\n")
    P("| V | first deck changes | land count changes | mean land change where it changes | "
      "atypical first decks |\n|---|---|---|---|---|")
    P(f"| V0 | | | | {pct(rep['atypical first decks']['V0'])} |")
    for v in CANDIDATES:
        n = changed_n = land_n = 0
        land_d = []
        for s in headline:
            b = {r["id"]: r for r in runs["V0"][s]["records"] if r["kind"] == "main"}
            for r in runs[v][s]["records"]:
                if r["kind"] != "main":
                    continue
                n += 1
                h, f = vr.deck(r, "first"), vr.deck(b[r["id"]], "first")
                changed_n += changed(h, f)
                if lands_differ(h, f):
                    land_n += 1
                    land_d.append(h["facts"]["lands"] - f["facts"]["lands"])
        typ = atypical_share(runs[v])
        w = {"first deck changes": changed_n / max(1, n), "land count changes": land_n / max(1, n),
             "mean land change": float(np.mean(land_d)) if land_d else float("nan")}
        rep["what changes"][v], rep["atypical first decks"][v] = w, typ
        P(f"| {v} | {w['first deck changes']:.1%} | {w['land count changes']:.1%} | "
          f"{w['mean land change']:+.2f} | {pct(typ)} |")

    by_set = {v: per_set(runs, v, "V0", ("C", "C+"), sorted(args.sets)) for v in CANDIDATES}
    rep["by set"] = by_set
    P("\n### By set (V − V0, all pools)\n\n| set | flagged | V2 C_e | V2 C+_e | V3 C_e | V3 C+_e |\n"
      "|---|---|---|---|---|---|")
    for s in sorted(args.sets):
        cells = [fmt(by_set[v][s][j]) if by_set[v][s][j] else "n/a" for v in CANDIDATES for j in ("C", "C+")]
        P(f"| {s} | {'yes' if s in flagged else ''} | " + " | ".join(cells) + " |")

    P("\n## E3, deliberately bad decks (headline pools)\n")
    P("Share of pools where the changed deck rates above the original: V on the builder's half; the deck "
      "score judge and C+_e on the grading half. Passes if V's share ≤ max(10%, 2 × the deck score "
      "judge's share); C+_e is shown, not used.\n")
    P("| V | " + " | ".join(CHANGES) + " |\n|---|" + "---|" * len(CHANGES))
    rep["E3"] = {}
    for v in LABELS:
        sh = e3(runs, v, headline)
        ok = e3_pass(sh)
        rep["E3"][v] = {"shares": sh, "pass": ok}
        P(f"| {v} | " + " | ".join(
            (f"{sh[c]['V']:.0%} (deck score {sh[c]['deck score']:.0%}, C+_e {sh[c]['C+']:.0%}; n {sh[c]['pools']})"
             + ("" if ok[c] else " **fails**")) if c in sh else "n/a" for c in CHANGES) + " |")

    P("\n## Rules\n")
    rules = {v: confirmed(R[v], by_set[v], headline) for v in CANDIDATES}
    ok = {v: all(rules[v].values()) for v in CANDIDATES}
    verdict, chosen = choose(ok, D)
    e3_ok = None if chosen is None else (len(rep["E3"][chosen]["pass"]) == len(CHANGES)
                                         and all(rep["E3"][chosen]["pass"].values()))
    rep["rules"] = {v: {**rules[v], "confirmed": ok[v]} for v in CANDIDATES}
    rep["verdict"], rep["goes forward"], rep["E3 passes (safe to port as is)"] = verdict, chosen, e3_ok
    P("| rule | V2 | V3 |\n|---|---|---|")
    for k in rules["V2"]:
        P(f"| {k} | {'yes' if rules['V2'][k] else 'no'} | {'yes' if rules['V3'][k] else 'no'} |")
    P(f"| **confirmed** | {'**yes**' if ok['V2'] else 'no'} | {'**yes**' if ok['V3'] else 'no'} |")
    P(f"\nV3 − V2: C_e {fmt(D['C'])}, C+_e {fmt(D['C+'])} (V3 goes forward at 3 SEs on both and a mean of "
      f"{MIN_V3_GAIN} or more).")
    P(f"\n**Verdict:** {verdict}. Goes forward: {chosen or 'none'}.")
    if chosen:
        P(f"\n**E3 (safe to port as is):** {'passes' if e3_ok else 'fails'} for {chosen}.")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
