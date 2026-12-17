"""The bake-off (PROTOCOL.md, M2) and the leakage check (M0), from fold_fit.py's outputs.

    python report.py FOLDS --json report.json > report.md
"""

import argparse
import glob
import json
import math
import os

import numpy as np

MIN_SETS_BETTER = 14
SLOPE_RANGE = (0.85, 1.15)
PAIRS = [("C", "B"), ("D", "B"), ("D", "C"), ("C+", "C"), ("D+", "D"), ("B", "A"), ("A", "controls"),
         ("A_own", "A"), ("B_own", "B")]


def load(folds):
    s1, s2 = {}, None
    for path in sorted(glob.glob(os.path.join(folds, "**", "fold-*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            js = json.load(f)
        z = np.load(path[:-5] + ".npz")
        entry = {"json": js, "names": [str(x) for x in z["names"]], "ll": z["ll"], "draft": z["draft"],
                 "games": z["games"], "set": z["set"]}
        if js["fold"] == "chrono":
            s2 = entry
        else:
            s1[js["fold"]] = entry
    return s1, s2


def paired(entries, x, y):
    """Pooled per-game log loss of x less y over the entries, SE clustered by draft."""
    deltas, drafts, games = [], [], 0.0
    for e in entries:
        if x not in e["names"] or y not in e["names"]:
            return None
        i, j = e["names"].index(x), e["names"].index(y)
        deltas.append(e["ll"][:, i] - e["ll"][:, j])
        drafts.append(np.char.add(e["json"]["fold"] + "|", e["draft"].astype(str)))
        games += e["games"].sum()
    d, g = np.concatenate(deltas), np.concatenate(drafts)
    _, inv = np.unique(g, return_inverse=True)
    per = np.bincount(inv, weights=d)
    n = len(per)
    return float(per.sum() / games), float(math.sqrt(n * per.var(ddof=1)) / games)


def per_set(entries, name):
    out = {}
    for e in entries:
        m = e["json"]["models"].get(name)
        if m:
            out.update(m["per_set"])
    return out


def slope(ps):
    v = [(r["slope"], r["slope_se"]) for r in ps.values() if r["slope_se"] and not math.isnan(r["slope_se"])]
    if not v:
        return float("nan"), float("nan")
    w = np.array([1 / se ** 2 for _, se in v])
    b = np.array([b for b, _ in v])
    return float((w * b).sum() / w.sum()), float(1 / math.sqrt(w.sum()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folds")
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    s1, s2 = load(args.folds)
    E1 = list(s1.values())
    E2 = [s2] if s2 else []
    models = E1[0]["names"]
    out = {"sets": sorted(s1), "models": {}, "pairs": {}}

    for m in models:
        ps1, ps2 = per_set(E1, m), per_set(E2, m)
        g1 = paired(E1, m, "controls")
        g2 = paired(E2, m, "controls") if E2 else None
        out["models"][m] = {
            "s1_gain": g1, "s2_gain": g2, "s1_slope": slope(ps1), "s2_slope": slope(ps2),
            "s1_spread": float(np.mean([r["spread"] for r in ps1.values()])),
            "s1_ll": sum(r["ll"] * r["games"] for r in ps1.values()) / sum(r["games"] for r in ps1.values()),
            "rounds": [e["json"]["models"][m].get("best_iteration") for e in E1
                       if "best_iteration" in e["json"]["models"].get(m, {})],
        }
    for x, y in PAIRS:
        if x not in models or y not in models:
            continue
        a, b = per_set(E1, x), per_set(E1, y)
        better = sum(a[s]["ll"] < b[s]["ll"] for s in a if s in b)
        out["pairs"][f"{x} - {y}"] = {"s1": paired(E1, x, y), "s2": paired(E2, x, y) if E2 else None,
                                      "s1_sets_better": better, "s1_sets": len(a)}

    def qualifies(x):
        p = out["pairs"].get(f"{x} - B")
        if not p or not p["s2"]:
            return False
        sl = out["models"][x]["s1_slope"][0]
        return (p["s1"][0] <= -2 * p["s1"][1] and p["s2"][0] <= -2 * p["s2"][1]
                and p["s1_sets_better"] >= MIN_SETS_BETTER and SLOPE_RANGE[0] <= sl <= SLOPE_RANGE[1])

    q = {x: qualifies(x) for x in ("C", "D") if x in models}
    if q.get("C") and q.get("D"):
        p = out["pairs"]["D - C"]
        choice = "D" if (p["s1"][0] <= -2 * p["s1"][1] and p["s2"][0] <= -2 * p["s2"][1]) else "C"
    else:
        choice = next((x for x in ("C", "D") if q.get(x)), "B")
    leak = {}
    for own, clean in (("A_own", "A"), ("B_own", "B")):
        p = out["pairs"].get(f"{own} - {clean}")
        leak[own] = bool(p and p["s1"][0] <= -2 * p["s1"][1])
    out["verdict"] = {"qualifies": q, "judge": choice, "contaminated": leak}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)

    fm = lambda v, k=1e4: "" if v is None else f"{v[0] * k:+.2f} ({v[1] * k:.2f})"
    print("# The bake-off (M2) and leakage (M0)\n")
    print(f"S1: {len(E1)} held-out sets; S2: {'later weeks' if E2 else 'missing'}. "
          "Log loss in units of 1e-4 per game (negative is better).\n")
    print("| model | S1 gain over controls | S2 gain over controls | S1 calibration slope | "
          "S2 calibration slope | S1 spread, pts | LightGBM rounds |\n|---|---|---|---|---|---|---|")
    for m, r in out["models"].items():
        rounds = r["rounds"]
        rr = f"median {int(np.median(rounds))}" if rounds else ""
        print(f"| {m} | {fm(r['s1_gain'])} | {fm(r['s2_gain'])} | {r['s1_slope'][0]:.3f} ({r['s1_slope'][1]:.3f}) | "
              f"{r['s2_slope'][0]:.3f} ({r['s2_slope'][1]:.3f}) | {100 * r['s1_spread']:.2f} | {rr} |")
    print("\n| comparison | S1 | S2 | S1 sets better |\n|---|---|---|---|")
    for k, p in out["pairs"].items():
        z1 = p["s1"][0] / p["s1"][1] if p["s1"] and p["s1"][1] else 0.0
        z2 = p["s2"][0] / p["s2"][1] if p["s2"] and p["s2"][1] else 0.0
        print(f"| {k} | {fm(p['s1'])}, {z1:+.1f} SE | {fm(p['s2'])}, {z2:+.1f} SE | "
              f"{p['s1_sets_better']} of {p['s1_sets']} |")
    print("\n## Per set, S1 log loss less B's (1e-4 per game)\n")
    cols = [m for m in ("A", "C", "D", "C+", "D+") if m in models]
    print("| set | " + " | ".join(cols) + " |\n|---|" + "---|" * len(cols))
    b = per_set(E1, "B")
    for s in sorted(b):
        print(f"| {s} | " + " | ".join(f"{(per_set(E1, m)[s]['ll'] - b[s]['ll']) * 1e4:+.2f}" for m in cols) + " |")
    print("\n## Verdict (rules in PROTOCOL.md)\n")
    for x, ok in q.items():
        print(f"- {x} {'qualifies' if ok else 'does not qualify'} as the new judge.")
    print(f"- Judge for later readings: **{choice}**.")
    for own, bad in leak.items():
        print(f"- {own}: {'beats its clean model by 2 SEs: the own-half check is contaminated' if bad else 'no leak at 2 SEs'}.")


if __name__ == "__main__":
    main()
