"""Ablation report for wiring/ABLATE.md.

    python abl_report.py RESULTS BASE [--json out.json]

RESULTS holds p3_decomp.py's results for the ablation heads; BASE holds run
47402320882's (main, wiring, gihwr-only) on the same drafts. Every reading is
head minus the wiring, paired by draft, on the drafts the head ran.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from p3_report import combine, fmt, load  # noqa: E402
from p3_decomp_report import DESCRIBE  # noqa: E402
import p3_checks  # noqa: E402

BASE = "wiring"
HEADS = ["no-offcolor", "no-offcolor-w2", "no-onlane", "no-offcolor-onlane", "no-power"]


def paired(sets, head, get, base=BASE):
    out = {}
    for code, lab in sorted(sets.items()):
        if head not in lab or base not in lab:
            continue
        vals = []
        for i, h in lab[head].items():
            b = lab[base].get(i)
            if not b or not h.get("sim") or not b.get("sim"):
                continue
            x, y = get(h), get(b)
            if x is not None and y is not None:
                vals.append(x - y)
        out[code] = np.array(vals, dtype=float)
    return out


def judge_win(d):
    return (d["sim"].get("parts") or {}).get("judge_win")


def win_where_judged(d):
    return None if judge_win(d) is None else d["sim"]["win"]


def part(key):
    return lambda d: (d["sim"].get("parts") or {}).get(key)


def top_changed(sets, head, base=BASE):
    same = total = 0
    for lab in sets.values():
        if head not in lab:
            continue
        for i, h in lab[head].items():
            b = lab[base].get(i)
            if not b or not b.get("picks") or not h.get("picks"):
                continue
            hp = {(p[0], p[1]): p[5] for p in h["picks"]}
            for p in b["picks"]:
                if (p[0], p[1]) in hp:
                    total += 1
                    same += hp[(p[0], p[1])] == p[5]
    return (total - same) / total if total else float("nan"), total


def restrict(sets, heads):
    """Keep base labels only on drafts some ablation head ran, so the power check
    uses the same drafts."""
    out = {}
    for code, lab in sets.items():
        ids = set().union(*(lab[h].keys() for h in heads if h in lab))
        out[code] = {k: ({i: d for i, d in v.items() if i in ids} if k not in heads else v)
                     for k, v in lab.items()}
    return out


def guard(sets, head, base=BASE):
    res, n, picks = p3_checks.read(sets, head, {}, lambda p, q, code: True, True, base=base)
    return res, n, picks


def z(m, se):
    return m / se if se else 0.0


def decide(primary, rank):
    (p, pse), (r, rse) = primary, rank
    return "remove" if p >= -2 * pse and r < 2 * rse else "keep"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results")
    ap.add_argument("base")
    ap.add_argument("--json")
    ap.add_argument("--heads", nargs="+", default=HEADS, help="Heads to read (default: ABLATE.md's)")
    ap.add_argument("--title", default="Deck value wiring ablations (ABLATE.md)")
    ap.add_argument("--base-name", default="run 47402320882", help="What BASE is, for the input check line")
    args = ap.parse_args(argv)
    new, seconds = load(args.results)
    old, _ = load(args.base)
    sets = {}
    for code in set(new) | set(old):
        sets[code] = {**old.get(code, {}), **new.get(code, {})}
    heads = [h for h in args.heads if any(h in lab for lab in sets.values())]
    sets = restrict(sets, heads + [k for lab in sets.values() for k in lab if k.startswith("check-")])
    rep = {"sets": sorted(sets), "heads": {}}

    print(f"# {args.title}\n")
    print(f"{len(sets)} sets; every reading is head minus the wiring, paired by draft. "
          "Process hours: " + ", ".join(f"{h} {s / 3600:.1f}" for h, s in sorted(seconds.items())) + "\n")
    print("| head | primary: judged on half B | half A, same drafts | rank regret (guard) | "
          "missed top | top card changed | reading |\n|---|---|---|---|---|---|---|")
    for head in heads:
        e = rep["heads"][head] = {}
        e["primary_B"] = combine(paired(sets, head, judge_win))
        e["A_same"] = combine(paired(sets, head, win_where_judged))
        res, n, picks = guard(sets, head)
        e["regret"], e["events"], e["picks"] = res, n, picks
        e["top_changed"] = top_changed(sets, head)
        e["reading"] = decide(e["primary_B"], res["rank regret"])
        r, rse = res["rank regret"]
        mt, mtse = res["missed top"]
        print(f"| {head} | {fmt(*e['primary_B'])} | {fmt(*e['A_same'])} | "
              f"{r:+.4f} ({rse:.4f}), {z(r, rse):+.1f} | {mt:+.4f} ({mtse:.4f}), {z(mt, mtse):+.1f} | "
              f"{e['top_changed'][0]:.2%} | **{e['reading']}** |")
    print()

    # Weight 2 against weight 1, both without the off-color rules.
    if {"no-offcolor", "no-offcolor-w2"} <= set(heads):
        p = combine(paired(sets, "no-offcolor-w2", judge_win, base="no-offcolor"))
        res, _, _ = guard(sets, "no-offcolor-w2", base="no-offcolor")
        rep["w2_vs_w1"] = {"primary_B": p, "regret": res}
        r, rse = res["rank regret"]
        print(f"no-offcolor-w2 minus no-offcolor: primary {fmt(*p)}; rank regret {r:+.4f} ({rse:.4f}), "
              f"{z(r, rse):+.1f}.\n")

    # Inputs: main replayed in every job must match run 47402320882's main.
    same = total = 0
    for code, lab in sets.items():
        for label, drafts in lab.items():
            if not label.startswith("check-"):
                continue
            for i, d in drafts.items():
                b = lab.get("main", {}).get(i)
                if not (b and b.get("sim") and d.get("sim")):
                    continue
                total += 1
                same += (judge_win(d), d["sim"]["win"]) == (judge_win(b), b["sim"]["win"])
    rep["input_check"] = (same, total)
    print(f"Input check: main replayed in each job matches {args.base_name} on {same} of {total} drafts"
          f"{'' if same == total and total else ' -- INPUTS CHANGED, the pairing with the base is not valid'}.\n")

    # Power: the guard against a known-worse head on the same drafts.
    res, _, _ = guard(sets, "gihwr-only", base=BASE)
    g, gse = res["rank regret"]
    rep["power"] = res
    print(f"Power check: gihwr-only minus the wiring, rank regret {g:+.4f} ({gse:.4f}), {z(g, gse):+.1f} SE "
          f"({'has power' if g >= 2 * gse else 'under +2: the guard is weak here'}).\n")

    print("## Deck facts, head minus the wiring\n")
    print("| fact | " + " | ".join(heads) + " |\n|---|" + "---|" * len(heads))
    for k in DESCRIBE:
        row = []
        for head in heads:
            d = paired(sets, head, part(k))
            m, se = combine({c: v[~np.isnan(v)] for c, v in d.items()})
            rep["heads"][head].setdefault("describe", {})[k] = (m, se)
            row.append(f"{m:+.3f} ({se:.3f})")
        print(f"| {k} | " + " | ".join(row) + " |")
    print()

    print("## Primary per set (half B, win-rate points)\n")
    print("| set | " + " | ".join(heads) + " |\n|---|" + "---|" * len(heads))
    per = {h: paired(sets, h, judge_win) for h in heads}
    for code in sorted(sets):
        print(f"| {code} | " + " | ".join(
            f"{per[h][code].mean():+.3f}" if code in per[h] and len(per[h][code]) else "" for h in heads) + " |")
    print()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
