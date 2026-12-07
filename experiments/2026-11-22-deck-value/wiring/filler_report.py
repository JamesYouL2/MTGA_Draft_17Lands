"""Report for wiring/FILLERS.md.

    python filler_report.py TMT.json DSK.json LTR.json [--json out.json]

Each input is filler_check.py's output for one set (named SET.json).
"""

import argparse
import json
import math
import os
import statistics

import numpy as np

BANDS = [("P2 picks 1-5", 2, 1, 5), ("P2 picks 6+", 2, 6, 99),
         ("P3 picks 1-5", 3, 1, 5), ("P3 picks 6+", 3, 6, 99)]
RNG = np.random.default_rng(20261206)


def zs(vals):
    """z over the pack's distinct cards; all 0 when they don't differ (the wiring
    then leaves the scores alone)."""
    sd = statistics.pstdev(vals)
    if sd <= 0:
        return [0.0] * len(vals)
    m = statistics.fmean(vals)
    return [(v - m) / sd for v in vals]


def rows(states):
    """One row per card: draft, pack, pick, fillers, off, zA, zB, switch, fill."""
    out = []
    for s in states:
        za = zs([c["a"] for c in s["cards"]])
        zb = zs([c["b"] for c in s["cards"]])
        for c, a, b in zip(s["cards"], za, zb):
            out.append((s["draft"], s["pack"], s["pick"], s["fillers"], c["off"], a, b,
                        c["switch_a"], c["fill_a"]))
    return out


def boot(rs, stat, n=1000):
    """(stat, draft-bootstrap SE)."""
    by = {}
    for r in rs:
        by.setdefault(r[0], []).append(r)
    keys = list(by)
    if not keys:
        return float("nan"), float("nan")
    full = stat(rs)
    reps = []
    for _ in range(n):
        pick = RNG.integers(0, len(keys), len(keys))
        sample = [r for k in pick for r in by[keys[k]]]
        v = stat(sample)
        if not math.isnan(v):
            reps.append(v)
    return full, float(np.std(reps, ddof=1)) if len(reps) > 1 else float("nan")


def gap(rs):
    vals = [r[5] - r[6] for r in rs if r[4]]
    return float(np.mean(vals)) if vals else float("nan")


def combine(per_set):
    ms = [m for m, _ in per_set.values()]
    ses = [s for _, s in per_set.values()]
    return float(np.mean(ms)), float(math.sqrt(sum(s * s for s in ses)) / len(ses))


def top_off_share(states, key):
    hit = n = 0
    for s in states:
        if not any(c["off"] for c in s["cards"]):
            continue
        vals = [c[key] for c in s["cards"]]
        if max(vals) == min(vals):
            continue
        n += 1
        hit += s["cards"][int(np.argmax(vals))]["off"]
    return hit / n if n else float("nan"), n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    data = {}
    for p in args.inputs:
        with open(p, encoding="utf-8") as f:
            data[os.path.basename(p).split(".")[0]] = json.load(f)["states"]
    rep = {"sets": {}, "bands": {}}
    print("# Fillers and off-color deck value (FILLERS.md)\n")
    print("z(A) - z(B) over off-color cards: A = colorless fillers (shipped), B = lane-colored "
          "fillers, same count. Draft-bootstrap SEs.\n")
    print("| set | states | off-color cards | gap, all P2-P3 | on-lane cards' gap |\n|---|---|---|---|---|")
    per_set, per_band = {}, {b[0]: {} for b in BANDS}
    for code, states in data.items():
        rs = rows(states)
        per_set[code] = boot(rs, gap)
        on_gap = float(np.mean([r[5] - r[6] for r in rs if not r[4]]))
        rep["sets"][code] = {"gap": per_set[code], "on_gap": on_gap,
                             "states": len(states), "off_cards": sum(r[4] for r in rs)}
        m, se = per_set[code]
        print(f"| {code} | {len(states)} | {sum(r[4] for r in rs)} | {m:+.3f} ({se:.3f}) | {on_gap:+.3f} |")
        for name, pack, lo, hi in BANDS:
            sub = [r for r in rs if r[1] == pack and lo <= r[2] <= hi]
            per_band[name][code] = boot(sub, gap) + (float(np.mean([r[3] for r in sub])) if sub else float("nan"),)
    m, se = combine(per_set)
    rep["primary"] = (m, se)
    print(f"\n**Primary (sets weighted equally): {m:+.3f} SD (SE {se:.3f}), 95% interval "
          f"[{m - 1.96 * se:+.3f}, {m + 1.96 * se:+.3f}].**\n")

    print("| pick band | mean fillers | " + " | ".join(data) + " | sets equal |\n|---|---|"
          + "---|" * (len(data) + 1))
    for name, *_ in BANDS:
        cells = per_band[name]
        bm, bse = combine({c: v[:2] for c, v in cells.items()})
        rep["bands"][name] = {"gap": (bm, bse), "fillers": float(np.mean([v[2] for v in cells.values()]))}
        print(f"| {name} | {rep['bands'][name]['fillers']:.1f} | "
              + " | ".join(f"{v[0]:+.3f} ({v[1]:.3f})" for v in cells.values())
              + f" | {bm:+.3f} ({bse:.3f}) |")
    early = rep["bands"]["P2 picks 1-5"]["gap"][0]
    late = rep["bands"]["P3 picks 6+"]["gap"][0]
    fades = late < 0.5 * early
    if m >= 0.20 and m - 1.96 * se > 0 and fades:
        verdict = "supported"
    elif m < 0.10 or m + 1.96 * se < 0.20:
        verdict = "not supported"
    else:
        verdict = "mixed"
    rep["verdict"] = verdict
    print(f"\nFades with the fillers (P3 6+ under half of P2 1-5): {fades} "
          f"({late:+.3f} vs {early:+.3f}).\n\n**Registered reading: {verdict}.**\n")

    print("## Secondary (no rule)\n")
    print("| set | off-color card tops the pack's value, A | same, B | packs | "
          "off cards with z(A)>0: best build switches pair | fillers in that build | "
          "same, cards that don't switch |\n|---|---|---|---|---|---|---|")
    for code, states in data.items():
        ta, n = top_off_share(states, "a")
        tb, _ = top_off_share(states, "b")
        pos = [c for s in states for c, z in zip(s["cards"], zs([c["a"] for c in s["cards"]]))
               if c["off"] and z > 0]
        sw = [c for c in pos if c["switch_a"]]
        nsw = [c for c in pos if not c["switch_a"]]
        share = len(sw) / len(pos) if pos else float("nan")
        f_sw = float(np.mean([c["fill_a"] for c in sw])) if sw else float("nan")
        f_nsw = float(np.mean([c["fill_a"] for c in nsw])) if nsw else float("nan")
        rep["sets"][code].update(top_a=ta, top_b=tb, switch_share=share, fill_switch=f_sw, fill_stay=f_nsw)
        print(f"| {code} | {ta:.1%} | {tb:.1%} | {n} | {share:.1%} | {f_sw:.1f} | {f_nsw:.1f} |")
    print()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)


if __name__ == "__main__":
    main()
