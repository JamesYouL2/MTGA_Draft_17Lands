"""The verdict (PROTOCOL.md).

    python judge_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check (R0) fails: then no reading is shown.
"""

import argparse
import glob
import json
import math
import os
import sys

GRADERS = ("facts", "names")
ARMS = ("draft-C", "draft-C+")
POWER = "gihwr-only - shipped"
GAIN, Z = 0.30, 1.96
READ = 0.90  # least share of a set's drafts read; one left out is left out of every arm
FACTS = ("score", "creatures", "removal", "early", "heavy", "cmc_mean", "q_mean", "n_colors", "off2_spells", "lands", "duals")


def pooled(cells):
    """[mean, SE] with equal weight for each set. The SE is the larger of the one
    from the sets' own SEs and the one from how much the sets differ."""
    n = len(cells)
    m = sum(x for x, _ in cells) / n
    own = math.sqrt(sum(s * s for _, s in cells)) / n
    apart = math.sqrt(sum((x - m) ** 2 for x, _ in cells) / (n - 1) / n) if n > 1 else 0.0
    return [m, max(own, apart)]


def over(res, kind, grader, pair):
    return pooled([r[kind][grader][pair] for r in res.values()])


def checks(res, sets, drafts):
    missing = [s for s in sets if s not in res]
    out = [("every set is there", not missing, ", ".join(missing) or "ok")]
    if missing:
        return out
    worst = min(res, key=lambda s: res[s]["read"])
    least = res[worst]["read"] / drafts
    out.append((f"at least {READ:.0%} of the drafts are read in every set", least >= READ, f"{worst} {least:.1%}"))
    for g in GRADERS:
        z = [x for r in res.values() for x in r["deals"][g]]
        m = sum(z) / len(z)
        sd = math.sqrt(sum((x - m) ** 2 for x in z) / (len(z) - 1))
        out.append((f"random results read zero, with the right SE ({g})", abs(m) < 0.25 and 0.6 < sd < 1.2,
                    f"mean z {m:+.2f}, spread {sd:.2f}, {len(z)} deals"))
        m, se = over(res, "readings", g, POWER)
        out.append((f"win rate alone reads worse by 3 SEs over the sets ({g})", m < -3 * se, f"{m:+.2f} ({se:.2f})"))
    return out


def verdict(readings):
    """The protocol's rule, from {grader: [mean, SE]} of an arm less shipped."""
    if all(m >= GAIN and m - Z * se > 0 for m, se in readings.values()):
        return "WORKS"
    if any(m + Z * se < GAIN for m, se in readings.values()):
        return "DROP IT"
    return "NOT SETTLED"


def cell(r):
    return f"{r[0]:+.3f} ({r[1]:.3f})"


def report(res, sets, drafts):
    r0 = checks(res, sets, drafts)
    lines = ["# Drafting for judge C or C+", ""]
    if any(r["smoke"] for r in res.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**R0 failed: no reading.**"], {"r0": False}
    res = {s: res[s] for s in sets}
    pairs = list(res[sets[0]]["readings"]["facts"])
    judges = list(res[sets[0]]["judges"][pairs[0]])
    out = {"r0": True, "verdict": {}, "pooled": {}, "sets": res}
    lines.append("")
    for a in ARMS:
        what = out["verdict"][a] = verdict({g: over(res, "readings", g, f"{a} - shipped") for g in GRADERS})
        lines.append(f"**{a}: {what}**")
        lines.append("")
    lines += [f"Points of game win rate (SE), mean of {len(sets)} sets. Facts and names are fit on real results; the rest are the frozen judges.", "",
              "| arms | decks differ | facts | facts, no player controls | names | names, no player controls | " + " | ".join(judges) + " |",
              "|---|---|" + "---|" * (4 + len(judges))]
    for p in pairs:
        row = {f"{k} {g}": over(res, k, g, p) for g in GRADERS for k in ("readings", "without players")}
        row.update({j: pooled([r["judges"][p][j] for r in res.values()]) for j in judges})
        out["pooled"][p] = row
        differ = sum(r["differ"][p] for r in res.values()) / len(res)
        lines.append(f"| {p} | {differ:.0%} | " + " | ".join(cell(x) for x in row.values()) + " |")
    lines += ["", "By set, facts; names:", "", "| set | decks | drafts read | " + " | ".join(pairs) + " |", "|---|---|---|" + "---|" * len(pairs)]
    for s, r in res.items():
        lines.append(f"| {s} | {r['decks']:,} | {r['read']} | "
                     + " | ".join("; ".join(cell(r["readings"][g][p]) for g in GRADERS) for p in pairs) + " |")
    arms = list(res[sets[0]]["facts"])
    lines += ["", "Mean facts of the decks:", "", "| fact | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
    for f in FACTS:
        lines.append(f"| {f} | " + " | ".join(f"{sum(r['facts'][a][f] for r in res.values()) / len(res):.2f}" for a in arms) + " |")
    return lines, out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    res = {}
    for path in glob.glob(os.path.join(args.folder, "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        res[r["set"]] = r
    lines, out = report(res, args.sets, args.drafts)
    print("\n".join(lines))
    os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0 if out["r0"] else 1


if __name__ == "__main__":
    sys.exit(main())
