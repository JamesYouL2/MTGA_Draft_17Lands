"""Report for wiring/LANDTERM.md: the wiring with a land credit in deck value.

    python landterm_report.py RESULTS LANDS_BASE REPRO_BASE [--json out.json]

RESULTS holds this run's land_decomp.py results ("landterm", replayed, and
"check-main"), fold_ratings.py's land-counts-B.json.gz per set and
landterm_consts.py's consts.json. LANDS_BASE holds run 46782062870's results
(main and wiring with their lands, same drafts and halves); REPRO_BASE holds run
47402320882's (main, wiring and gihwr-only, replayed, same drafts and halves).
Every reading is paired by draft, on the drafts the land head ran.
"""

import argparse
import glob
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from p3_report import combine, fmt, load  # noqa: E402
from land_report import Lands, land_credit, load_counts  # noqa: E402
from abl_report import guard, paired, top_changed, z  # noqa: E402

HEAD = "landterm"


def lands_of(d):
    return Counter({e.split(" ", 1)[1]: int(e.split(" ", 1)[0])
                    for e in (d["sim"].get("parts") or {}).get("lands", [])})


def judged(d):
    return bool(d and d.get("sim") and (d["sim"].get("parts") or {}).get("judge_win") is not None)


def decide(primary, rank):
    (p, pse), (r, rse) = primary, rank
    if z(p, pse) < 2:
        return "drop"
    if z(p, pse) >= 3 and r < 2 * rse:
        return "adopt"
    return "mixed"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results")
    ap.add_argument("lands_base")
    ap.add_argument("repro_base")
    ap.add_argument("--json")
    args = ap.parse_args(argv)

    new, seconds = load(args.results)
    lbase, _ = load(args.lands_base)
    rbase, _ = load(args.repro_base)
    counts = load_counts(args.results)
    consts_path = next(iter(glob.glob(os.path.join(args.results, "**", "consts.json"), recursive=True)), None)
    consts = json.load(open(consts_path, encoding="utf-8")) if consts_path else {}

    # Labels: this run's; run 46782062870's main and wiring (with lands); run
    # 47402320882's, renamed, for the guard (it replayed the drafter's picks).
    sets = {}
    for code, lab in new.items():
        if HEAD not in lab:
            continue
        ids = set(lab[HEAD])
        keep = lambda drafts: {i: d for i, d in drafts.items() if i in ids}
        s = {k: v for k, v in lab.items()}
        for k in ("main", "wiring"):
            s[k] = keep(lbase.get(code, {}).get(k, {}))
        for k, to in (("main", "main-r"), ("wiring", "wiring-r"), ("gihwr-only", "gihwr-only")):
            s[to] = keep(rbase.get(code, {}).get(k, {}))
        sets[code] = s
    lands = {code: Lands(counts.get(code, {})) for code in sets}
    missing = sorted(c for c in sets if c not in counts or not sets[c]["wiring"] or not sets[c]["wiring-r"])
    sets = {c: s for c, s in sets.items() if c not in missing}
    if not sets:
        raise SystemExit("No set has the land head, both bases and land counts: no reading.")

    def jw(d):
        return d["sim"]["parts"]["judge_win"] if judged(d) else None

    def credit(code):
        return lambda d: land_credit(d, lands[code], 2)[0] if judged(d) else None

    def by_set(head, base, get):
        """paired(), with a per-set getter."""
        out = {}
        for code in sets:
            g = get(code)
            out.update(paired({code: sets[code]}, head, g, base=base))
        return out

    total = lambda code: (lambda d: None if not judged(d) else jw(d) + credit(code)(d))
    rep = {"sets": sorted(sets), "consts": {k: consts.get(k) for k in ("basic_iwd", "seen")}}
    rep["primary"] = combine(by_set(HEAD, "wiring", total))
    rep["deck_win"] = combine(by_set(HEAD, "wiring", lambda code: jw))
    rep["credit"] = combine(by_set(HEAD, "wiring", credit))
    rep["vs_main_primary"] = combine(by_set(HEAD, "main", total))
    rep["wiring_land_cost"] = combine(by_set("wiring", "main", credit))
    res, n, picks = guard(sets, HEAD, base="wiring-r")
    rep["regret"], rep["events"], rep["picks"] = res, n, picks
    rep["top_changed"] = top_changed(sets, HEAD, base="wiring-r")
    rep["reading"] = decide(rep["primary"], res["rank regret"])
    power, _, _ = guard(sets, "gihwr-only", base="wiring-r")
    rep["power"] = power

    print("# Deck value wiring with a land credit (LANDTERM.md)\n")
    print(f"{len(sets)} sets, {sum(len(s[HEAD]) for s in sets.values())} drafts. Constants from half A: "
          f"basic IWD {consts.get('basic_iwd', float('nan')):+.3f} points, "
          f"seen share {consts.get('seen', float('nan')):.4f}. Process hours: "
          + ", ".join(f"{h} {s / 3600:.1f}" for h, s in sorted(seconds.items())) + ".")
    if missing:
        print(f"Sets left out (no base or no land counts): {', '.join(missing)}.")
    print()
    print("| reading | land head minus wiring, win-rate points (SE) |\n|---|---|")
    print(f"| **primary: deck win rate on half B plus land credit** | **{fmt(*rep['primary'])}** |")
    print(f"| deck win rate on half B alone | {fmt(*rep['deck_win'])} |")
    print(f"| land credit alone, decks of one or two colors | {fmt(*rep['credit'])} |")
    r, rse = res["rank regret"]
    mt, mtse = res["missed top"]
    print(f"| rank regret (guard; positive is worse) | {r:+.4f} ({rse:.4f}), {z(r, rse):+.1f} SE |")
    print(f"| missed top | {mt:+.4f} ({mtse:.4f}), {z(mt, mtse):+.1f} SE |")
    print(f"| top card changed | {rep['top_changed'][0]:.2%} of {rep['top_changed'][1]} picks |")
    print()
    print(f"**Reading: {rep['reading']}.**\n")
    cost = rep["wiring_land_cost"][0]
    print(f"On these drafts the wiring's land credit is {fmt(*rep['wiring_land_cost'])} against main's; "
          f"the land head recovers {(rep['credit'][0] / -cost if cost else float('nan')):.0%} of it. "
          "Land head minus main on the "
          f"primary: {fmt(*rep['vs_main_primary'])}.\n")
    g, gse = power["rank regret"]
    print(f"Power check: gihwr-only minus the wiring, rank regret {g:+.4f} ({gse:.4f}), {z(g, gse):+.1f} SE "
          f"({'has power' if gse and g >= 2 * gse else 'under +2: the guard is weak here'}).\n")

    # Inputs: main replayed here must match run 46782062870's main, lands included.
    same = tot = 0
    for code, s in sets.items():
        for i, d in s.get("check-main", {}).items():
            b = s["main"].get(i)
            if not (b and b.get("sim") and d.get("sim")):
                continue
            tot += 1
            same += (jw(d), d["sim"]["win"], lands_of(d)) == (jw(b), b["sim"]["win"], lands_of(b))
    rep["input_check"] = (same, tot)
    print(f"Input check: main here matches run 46782062870 (grade, deck win rate, lands) on {same} of {tot} drafts"
          f"{'' if same == tot and tot else ' -- INPUTS CHANGED, the pairing with the base is not valid'}.\n")

    rows = {}
    for label in ("main", "wiring", HEAD):
        vals = {"pool nonbasic lands": [], "deck nonbasic lands (copies)": [], "land credit, 1-2 colors": []}
        for code, s in sets.items():
            for i, d in s[HEAD].items():
                x = s[label].get(i)
                if not (judged(d) and judged(x)):
                    continue
                vals["pool nonbasic lands"].append(len(x["sim"]["parts"].get("pool_lands", [])))
                vals["deck nonbasic lands (copies)"].append(sum(lands_of(x).values()))
                vals["land credit, 1-2 colors"].append(credit(code)(x))
        rows[label] = {k: float(np.mean(v)) if v else float("nan") for k, v in vals.items()}
    rep["rows"] = rows
    print("| per draft (mean) | main | wiring | land head |\n|---|---|---|---|")
    for k in rows["main"]:
        print(f"| {k} | {rows['main'][k]:.3f} | {rows['wiring'][k]:.3f} | {rows[HEAD][k]:.3f} |")
    print()

    print("## Primary per set (win-rate points)\n")
    per = by_set(HEAD, "wiring", total)
    print("| set | land head minus wiring | drafts |\n|---|---|---|")
    for code in sorted(per):
        v = per[code]
        print(f"| {code} | {v.mean():+.3f} | {len(v)} |")
    print()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()
