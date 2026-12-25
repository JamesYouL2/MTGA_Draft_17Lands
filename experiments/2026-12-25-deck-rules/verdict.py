"""Which deck rules earn their place (PROTOCOL.md).

    python verdict.py --rules graded/*-rules-*.json.gz --free graded/*-free-*.json.gz \
        --shortlist graded/*-shortlist-*.json.gz --json verdict.json > verdict.md

--free holds base and no-fixing-price graded with the fixing penalty out of the deck
score, so that no judge reads it. Exit 1 if a check fails; then no reading is shown.
"""

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "Experiments")]
import compare  # noqa: E402
import experiment as ex  # noqa: E402

T = 2.10  # Student's t, 95%, 19 sets
LOSS, D_LOSS, SET_LOSS, GAIN, SCREW = 0.02, 0.04, 0.05, 0.02, 2.0
REMOVALS = ("no-soup", "no-soup-bonus", "rare-gone", "no-fixing-price")
CHANGES = ("soup-bonus-10", "splash-by-rating")
SHOWN = ("no-land-bar", "no-colorless-cap")
BAD, BASE = "best-card-out", "base"
JUDGES = ("C", "C+")


def over(cells):
    """(mean, SE) of sets' (mean, SE), equal weight; the larger of the sets' own
    errors and the spread between them."""
    m = np.array([c[0] for c in cells])
    own = math.sqrt(sum(c[1] ** 2 for c in cells)) / len(cells)
    return float(m.mean()), max(own, float(m.std(ddof=1) / math.sqrt(len(m))))


def read(sets, arm, base, measures=(*JUDGES, "D", "deck score")):
    out = {"sets": {}, "changed": float(np.mean([np.mean([d[arm]["cards"] != d[base]["cards"] for d in u.values()])
                                                for u in sets.values()]))}
    for m in measures:
        by = {s: compare.mean(compare.differences(u, arm, base, m))[:2] for s, u in sets.items()}
        out["sets"][m], out[m] = by, over(list(by.values()))
    # A share of hands, on the changed decks of all sets together.
    for m in ("color_screw_t3", "cast_t3"):
        d = [x for u in sets.values() for x in compare.differences(
            {i: v for i, v in u.items() if all(m in v[a]["grades"] for a in (arm, base))}, arm, base, m, changed=True)]
        out[m] = compare.mean(d)
    return out


def low(r):
    return r[0] - T * r[1]


def high(r):
    return r[0] + T * r[1]


def worse_sets(r):
    return sorted(s for s in r["sets"]["C"] if all(r["sets"][j][s][0] + 1.96 * r["sets"][j][s][1] < -SET_LOSS for j in JUDGES))


def screw(r):
    m = r["color_screw_t3"][0]
    return m is None or m <= SCREW


def removal(r):
    if all(high(r[j]) < 0 for j in JUDGES):
        return "keep the rule: decks are worse without it"
    ok = all(low(r[j]) > -LOSS for j in JUDGES) and low(r["D"]) > -D_LOSS and not worse_sets(r) and screw(r)
    return "**remove**" if ok else "keep the rule: not shown to be harmless"


def change(r):
    ok = (all(low(r[j]) > 0 and r[j][0] >= GAIN for j in JUDGES) and low(r["D"]) > -D_LOSS and not worse_sets(r) and screw(r))
    return "**change**" if ok else "no change"


def cell(r):
    return "n/a" if r[1] is None or r[0] is None else f"{r[0]:+.3f} ({r[1]:.3f})"


def table(rows):
    lines = ["| arm | decks changed | C | C+ | D | deck score | per changed deck, C | color screw, changed decks | sets worse | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name, r, v in rows:
        per = f"{r['C'][0] / r['changed']:+.2f}" if r["changed"] else "-"
        lines.append(f"| {name} | {r['changed']:.2%} | {cell(r['C'])} | {cell(r['C+'])} | {cell(r['D'])} | {cell(r['deck score'])} | {per} | "
                     f"{cell(r['color_screw_t3'])} | {', '.join(worse_sets(r)) or '-'} | {v} |")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for n in ("--rules", "--free", "--shortlist"):
        ap.add_argument(n, nargs="+", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    whole = ex.load(os.path.join(HERE, "rules.py"))
    short = ex.load(os.path.join(HERE, "shortlist.py"))
    free = ex.Experiment(on="pools", units=whole.units, each_set=False, rules=whole.rules,
                         arms=(ex.Arm(BASE), ex.Arm("no-fixing-price")))
    got, fails = {}, []
    for name, paths, e in (("rules", args.rules, whole), ("free", args.free, free), ("shortlist", args.shortlist, short)):
        got[name], bad = compare.gather([compare.read(p) for p in paths], e)
        fails += [f"{name}: {x}" for x in bad]
    print("# Which deck rules earn their place\n")
    if not fails:
        bad = read(got["rules"], BAD, BASE)
        fails = [f"no power: {BAD} reads {cell(bad[j])} on {j}" for j in JUDGES if not bad[j][0] < -3 * bad[j][1]]
    if fails:
        print("**A check failed: no reading.**\n\n" + "\n".join(f"- {x}" for x in fails[:40]))
        return 1
    print(f"All checks passed. {sum(len(u) for u in got['rules'].values()):,} pools in {len(got['rules'])} sets. Points of game win rate, "
          f"arm less today's app, over all pools (SE, sets as a sample). Known worse, {BAD}: {cell(bad['C'])} on C.\n")
    rows, out = [], {}
    for a in REMOVALS:
        r = read(got["rules"], a, BASE)
        if a == "no-fixing-price":
            f = read(got["free"], a, BASE, measures=(*JUDGES, "D", "deck score"))
            r = {**f, "color_screw_t3": r["color_screw_t3"], "cast_t3": r["cast_t3"]}
        rows.append((a, r, removal(r)))
    rows += [(a, r := read(got["rules"], a, BASE), change(r)) for a in CHANGES]
    rows += [(a, read(got["rules"], a, BASE), "shown only: no judge sees a land's quality") for a in SHOWN]
    print("\n".join(table(rows)))
    print("\n## Auto-Optimize's shortlist, against 5 x 5\n")
    swaps = [(a.name, r := read(got["shortlist"], a.name, "5 x 5"), change(r)) for a in short.arms[1:]]
    print("\n".join(table(swaps)))
    print("\n## By set, C; C+\n\n| set | " + " | ".join(n for n, _, _ in rows) + " |\n|---|" + "---|" * len(rows))
    for s in sorted(got["rules"]):
        print(f"| {s} | " + " | ".join("; ".join(f"{r['sets'][j][s][0]:+.3f}" for j in JUDGES) for _, r, _ in rows) + " |")
    for n, r, v in rows + swaps:
        out[n] = {**r, "verdict": v.strip("*")}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
