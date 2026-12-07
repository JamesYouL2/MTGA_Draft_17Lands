"""Report for wiring/QUALITY.md.

    python quality_report.py RESULTS [--json out.json]

RESULTS holds quality_check.py's part files (any depth); each names its set.
"""

import argparse
import glob
import json
import math
import os
import statistics

import numpy as np

LEVELS = ["mean", "m05", "m10"]
BANDS = [("P2 picks 1-5", 2, 1, 5), ("P2 picks 6+", 2, 6, 99),
         ("P3 picks 1-5", 3, 1, 5), ("P3 picks 6+", 3, 6, 99)]
RNG = np.random.default_rng(20261206)


def zs(vals):
    sd = statistics.pstdev(vals)
    if sd <= 0:
        return [0.0] * len(vals)
    m = statistics.fmean(vals)
    return [(v - m) / sd for v in vals]


def load(root):
    sets = {}
    for p in sorted(glob.glob(os.path.join(root, "**", "*.json"), recursive=True)):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if "states" in d and d.get("set"):
            sets.setdefault(d["set"], []).extend(d["states"])
    return sets


def with_z(states):
    for s in states:
        for lv in LEVELS:
            for c, z in zip(s["cards"], zs([c[lv] for c in s["cards"]])):
                c["z_" + lv] = z
    return states


def boot(states, stat, n=500):
    by = {}
    for s in states:
        by.setdefault(s["draft"], []).append(s)
    keys = list(by)
    full = stat(states)
    reps = []
    for _ in range(n):
        idx = RNG.integers(0, len(keys), len(keys))
        v = stat([s for i in idx for s in by[keys[i]]])
        if not math.isnan(v):
            reps.append(v)
    return full, float(np.std(reps, ddof=1)) if len(reps) > 1 else float("nan")


def gap(level):
    def stat(states):
        v = [c["z_mean"] - c["z_" + level] for s in states for c in s["cards"] if c["off"]]
        return float(np.mean(v)) if v else float("nan")
    return stat


def combine(per):
    per = {k: v for k, v in per.items() if not math.isnan(v[0]) and not math.isnan(v[1])}
    ms, ses = [v[0] for v in per.values()], [v[1] for v in per.values()]
    return float(np.mean(ms)), float(math.sqrt(sum(s * s for s in ses)) / len(ses))


def pairwise(states, level):
    off = [c["gihwr"] for s in states for c in s["cards"] if c["off"] and c["gihwr"] > 0]
    on = [c["gihwr"] for s in states for c in s["cards"] if not c["off"] and c["gihwr"] > 0]
    if not off or not on:
        return float("nan")
    hi, lo = np.percentile(off, 75), np.percentile(on, 25)
    win = n = 0
    for s in states:
        strong = [c for c in s["cards"] if c["off"] and c["gihwr"] >= hi]
        weak = [c for c in s["cards"] if not c["off"] and 0 < c["gihwr"] <= lo]
        for a in strong:
            for b in weak:
                n += 1
                win += a[level] > b[level]
    return win / n if n else float("nan")


def top_off(states, level):
    hit = n = 0
    for s in states:
        vals = [c[level] for c in s["cards"]]
        if not any(c["off"] for c in s["cards"]) or max(vals) == min(vals):
            continue
        n += 1
        hit += s["cards"][int(np.argmax(vals))]["off"]
    return hit / n if n else float("nan")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    sets = {k: with_z(v) for k, v in sorted(load(args.results).items())}
    rep = {"sets": sorted(sets), "levels": {}}
    n_states = sum(len(v) for v in sets.values())
    print("# Filler quality and off-color deck value (QUALITY.md)\n")
    print(f"{len(sets)} sets, {n_states} pack states (packs 2-3, two-color lane). Gap = z(mean) - z(level) "
          "over off-color cards; positive means lower-rated fillers push off-color cards down. "
          "Draft-bootstrap SEs, sets weighted equally.\n")
    print("| level | gap, all P2-P3 | 95% interval | " + " | ".join(b[0] for b in BANDS)
          + " |\n|---|---|---|" + "---|" * len(BANDS))
    for lv in LEVELS[1:]:
        per = {code: boot(st, gap(lv)) for code, st in sets.items()}
        m, se = combine(per)
        bands = {}
        for name, pk, lo, hi in BANDS:
            bands[name] = combine({code: boot([s for s in st if s["pack"] == pk and lo <= s["pick"] <= hi],
                                              gap(lv), n=200) for code, st in sets.items()})
        rep["levels"][lv] = {"gap": (m, se), "per_set": per, "bands": bands}
        print(f"| {lv} | {m:+.3f} ({se:.3f}) | [{m - 1.96 * se:+.3f}, {m + 1.96 * se:+.3f}] | "
              + " | ".join(f"{b[0]:+.3f} ({b[1]:.3f})" for b in bands.values()) + " |")
    print()

    print("| level | strong off-color beats weak on-color (pairs, sets equal) | off-color card tops the pack | "
          "on-color cards worth > 0.05 | mean value on-color | mean value off-color |\n|---|---|---|---|---|---|")
    for lv in LEVELS:
        pw = float(np.nanmean([pairwise(st, lv) for st in sets.values()]))
        top = float(np.nanmean([top_off(st, lv) for st in sets.values()]))
        on_pos = float(np.mean([np.mean([c[lv] > 0.05 for s in st for c in s["cards"] if not c["off"]])
                                for st in sets.values()]))
        on_m = float(np.mean([np.mean([c[lv] for s in st for c in s["cards"] if not c["off"]]) for st in sets.values()]))
        off_m = float(np.mean([np.mean([c[lv] for s in st for c in s["cards"] if c["off"]]) for st in sets.values()]))
        rep["levels"].setdefault(lv, {}).update(pairwise=pw, top_off=top, on_pos=on_pos, on_mean=on_m, off_mean=off_m)
        print(f"| {lv} | {pw:.1%} | {top:.1%} | {on_pos:.1%} | {on_m:+.3f} | {off_m:+.3f} |")
    print()

    verdict, chosen = "mixed", None
    ok = []
    for lv in LEVELS[1:]:
        m, se = rep["levels"][lv]["gap"]
        if m >= 0.20 and m - 1.96 * se > 0 and rep["levels"][lv]["pairwise"] < rep["levels"]["mean"]["pairwise"]:
            ok.append((m, lv))
    if ok:
        verdict, chosen = "supported", max(ok)[1]
    elif all(rep["levels"][lv]["gap"][0] < 0.10 for lv in LEVELS[1:]):
        verdict = "not supported"
    rep["verdict"], rep["chosen"] = verdict, chosen
    print(f"**Registered reading: {verdict}**" + (f" (level for the head run: {chosen})." if chosen else ".") + "\n")

    print("## Gap per set\n\n| set | states | " + " | ".join(LEVELS[1:]) + " |\n|---|---|" + "---|" * 2)
    for code, st in sets.items():
        print(f"| {code} | {len(st)} | " + " | ".join(
            f"{rep['levels'][lv]['per_set'][code][0]:+.3f} ({rep['levels'][lv]['per_set'][code][1]:.3f})"
            for lv in LEVELS[1:]) + " |")
    print()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)


if __name__ == "__main__":
    main()
