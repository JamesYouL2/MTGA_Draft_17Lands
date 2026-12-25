"""Rank regret on both runs' drafts, put into the simulated drafts' report (EXTENSION.md).

    python guard_report.py --sim report.json --creature SIMS --lane SIMS --more PICKS \
        --sets BLB ... --drafts 1000 --json pooled.json

Exit 1 if a check fails; then no reading is shown.
"""

import argparse
import copy
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value"))
import p3_checks  # noqa: E402

BASE, CANDIDATES, POWER = "base", ("roles", "creatures"), "gihwr-only"
HEADS = CANDIDATES + (POWER,)


def slim(d):
    """As four_report.slim: mean rank a draft is all the slope reads."""
    p = d["picks"]
    return {**{k: d[k] for k in ("id", "skill", "games", "wins", "losses")},
            "keys": [(x[0], x[1]) for x in p], "full": [tuple(x) for x in p],
            "picks": [[0, 0, float(np.mean([x[2] for x in p])), float(np.mean([x[3] for x in p]))]] if p else []}


def load(folder, code, labels):
    out = {}
    for label in labels:
        got = out[label] = {}
        for path in sorted(glob.glob(os.path.join(folder, "**", f"{code}-{label}-[0-9]*.json"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if data["label"] != label:
                continue
            for d in data["drafts"]:
                if d["id"] in got:
                    raise SystemExit(f"{code} {label}: draft {d['id']} twice")
                got[d["id"]] = slim(d)
    return out


def check(own, lane, again, drafts, repeats):
    fails = []
    for code in own:
        for name, lab in (("creature", own[code]), ("lane", lane[code])):
            base = lab[BASE]
            if len(base) != drafts:
                fails.append(f"{code}: {len(base)} drafts in the {name} run, not {drafts}")
            for h in HEADS:
                if set(lab[h]) != set(base):
                    fails.append(f"{code} {h}: drafts differ from base's in the {name} run")
                elif any(lab[h][i]["keys"] != base[i]["keys"] for i in base):
                    fails.append(f"{code} {h}: different picks scored in the {name} run")
        if set(own[code][BASE]) & set(lane[code][BASE]):
            fails.append(f"{code}: a draft is in both runs")
        r = again[code]
        if len(r) != repeats:
            fails.append(f"{code}: base repeated on {len(r)} drafts, not {repeats}")
        elif any(i not in lane[code][BASE] or r[i]["full"] != lane[code][BASE][i]["full"] for i in r):
            fails.append(f"{code}: base repeated here differs from the lane run's")
    return fails


def regret(sets, head):
    return p3_checks.read(sets, head, {}, lambda p, q, code: True, True, base=BASE)[0]["rank regret"]


def pooled_report(sim, readings):
    """The simulated drafts' report with rank regret, its power and its guard pooled."""
    out = copy.deepcopy(sim)
    for h, r in readings.items():
        out["heads"][h]["rank regret"] = r
        rules = out["heads"][h]["rules"]
        rules["2. rank regret"] = bool(r[0] < 2 * r[1] or r[0] <= 0)
        out["heads"][h]["passes"] = all(rules.values())
    out["power"]["rank regret"] = bool(readings[POWER][0] >= 2 * readings[POWER][1])
    out["verdict"] = "rank regret pooled over two runs (EXTENSION.md)"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--sim", "--creature", "--lane", "--more", "--json"):
        ap.add_argument(name, required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--repeats", type=int, required=True)
    args = ap.parse_args(argv)
    with open(args.sim, encoding="utf-8") as f:
        sim = json.load(f)
    own, lane, again = {}, {}, {}
    for code in args.sets:
        own[code] = load(args.creature, code, (BASE,) + HEADS)
        lane[code] = load(args.lane, code, (BASE, POWER)) | load(args.more, code, CANDIDATES)
        again[code] = load(args.more, code, ("check-base",))["check-base"]
    fails = check(own, lane, again, args.drafts, args.repeats)
    print("# Rank regret on both runs' drafts\n")
    if not fails:
        alone = {h: regret(own, h) for h in HEADS}
        fails = [f"{h}: this script reads {r[0]:.6f} ({r[1]:.6f}) on the creature run, not its report's figures"
                 for h, r in alone.items() if not np.allclose(r, sim["heads"][h]["rank regret"], atol=1e-9)]
    if fails:
        print("**FAILED**\n\n" + "\n".join(f"- {x}" for x in fails[:60]))
        raise SystemExit(1)
    both = {c: {h: own[c][h] | lane[c][h] for h in (BASE,) + HEADS} for c in args.sets}
    pooled, new = ({h: regret(x, h) for h in HEADS} for x in (both, lane))
    cell = lambda r: f"{r[0]:+.4f} ({r[1]:.4f}), {r[0] / r[1]:+.1f} SE"  # noqa: E731
    print("Checks passed. Change in the wins slope, head minus base; positive is worse.\n")
    print("| head | creature run | lane run's drafts | **both (decides)** |\n|---|---|---|---|")
    for h in HEADS:
        print(f"| {h} | {cell(alone[h])} | {cell(new[h])} | {cell(pooled[h])} |")
    out = pooled_report(sim, pooled)
    print(f"\nPower: {'yes' if out['power']['rank regret'] else '**no**'}. Guards pass: "
          + ", ".join(f"{h} {'yes' if out['heads'][h]['passes'] else '**no**'}" for h in CANDIDATES) + ".")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
