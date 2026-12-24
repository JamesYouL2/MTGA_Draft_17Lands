"""The pair-rate shrink on whole-format ratings: checks, readings, rules (PROTOCOL.md).

    python shrink_report.py --results RESULTS --prep PREP --src APP_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 960 --json out.json

RESULTS holds SET-f{rotation}-{part}/LABEL.json. Readings are the early run's:
paired by draft, equal weight for each set, errors from the spread between sets.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-24-early-ratings"))
import early_report as early  # noqa: E402
from early_report import FACTS, GUARD_JUDGES, RULE_JUDGES, cell, grade, reading, win  # noqa: E402

FOLDS = 4
SIZES = ("most", "quarter")
CELLS = [f"{s}-{h}" for s in SIZES for h in ("base", "shrink")] + ["most-gihwr-only"]
BASE, AGAIN = "most-base", "most-shrink"
MARGIN, GUARD = 0.02, 0.05
LEFT_OUT = 0.02


def check(sets, expected, drafts):
    fails = [f"{c}: no results" for c in expected if c not in sets]
    for code, lab in sorted(sets.items()):
        base = lab.get(BASE, {})
        if len(base) != drafts:
            fails.append(f"{code}: {len(base)} drafts, not {drafts}")
        for name in CELLS:
            c = lab.get(name, {})
            if set(c) != set(base) or any(c[i]["sim"] != base[i]["sim"] for i in c):
                fails.append(f"{code} {name}: not the same drafts as {BASE}")
                continue
            sims = [r for r in c.values() if r["sim"]]
            lost = sum(r["win"] is None for r in sims)
            if not sims or lost > LEFT_OUT * len(sims):
                fails.append(f"{code} {name}: {lost} of {len(sims)} decks not graded")
        again = lab.get(f"check-{AGAIN}", {})
        if not again or any(again[i] != lab.get(AGAIN, {}).get(i) for i in again):
            fails.append(f"{code} {AGAIN}: missing or different when repeated")
    return fails


def verdict(most):
    rules = {
        "1. deck score and C": all(most[j]["low"] > -MARGIN for j in RULE_JUDGES),
        "2. C+ and D": all(most[j]["low"] > -GUARD for j in GUARD_JUDGES),
    }
    if all(rules.values()):
        return rules, "passes: the port leaves the shrink on always"
    if any(most[j]["high"] < 0 for j in RULE_JUDGES):
        return rules, "fails, does harm late: a port needs a tested cutoff"
    return rules, "undecided: no always-on port without a larger run"


def load(args, app_cls, judges):
    """({set: {label: {draft: record}}}, seconds, notes), the rotations put together."""
    sets, seconds, notes = {}, {}, {}
    for code in args.sets:
        for f in range(FOLDS):
            name = f"{code}-f{f}"
            judge = app_cls(os.path.join(args.prep, name, "judge.json.gz"))
            lab, s, n = early.load_set(args.results, args.prep, name, app_cls, judges, judge)
            for label, rows in lab.items():
                got = sets.setdefault(code, {}).setdefault(label, {})
                if got.keys() & rows.keys():
                    raise SystemExit(f"{code} {label}: a draft in two rotations")
                got.update({i: dict(r, rotation=f) for i, r in rows.items()})
            for k, v in s.items():
                seconds[k] = seconds.get(k, 0) + v
            if n:
                notes[name] = n
    return sets, seconds, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--results", "--prep", "--src", "--json"):
        ap.add_argument(name, required=True)
    ap.add_argument("--judges", nargs="+", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--smoke", action="store_true", help="Say that no number is a result")
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    from features import App

    judges = [grade.Judge(p) for p in args.judges]
    names = ["deck score"] + [j.name for j in judges]
    sets, seconds, notes = load(args, App, judges)
    fails = check(sets, args.sets, args.drafts)
    rep = {"failures": fails, "notes": notes, "seconds": seconds}

    def save():
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)

    print("# The pair-rate shrink on whole-format ratings\n")
    if args.smoke:
        print("**Smoke run: no number here is a result.**\n")
    print(f"Process hours: {sum(seconds.values()) / 3600:.1f}. Decks left out or noted: {notes or 'none'}.\n")
    print("## R0, checks\n")
    if fails:
        print(f"**FAILED** ({len(fails)}):\n\n" + "\n".join(f"- {x}" for x in fails[:60]))
        save()
        raise SystemExit(1)
    print("Passed.\n")

    power = {j: reading(sets, [("most-gihwr-only", BASE)], win(j)) for j in names}
    has_power = all(power[j]["high"] < 0 and power[j]["mean"] <= -3 * power[j]["se"] for j in RULE_JUDGES)
    print("## Power (win rate alone, known worse)\n")
    print("; ".join(f"{j} {cell(power[j])}" for j in names) + f": {'has power' if has_power else '**no power**'}.\n")

    print("## Readings: shrink minus base on the same ratings\n")
    print("Win-rate points (SE between sets) [95% interval].\n")
    print("| ratings | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 1))
    read = {s: {j: reading(sets, [(f"{s}-shrink", f"{s}-base")], win(j)) for j in names} for s in SIZES}
    for s in SIZES:
        print(f"| {s} | " + " | ".join(
            f"{cell(r)} [{r['low']:+.3f}, {r['high']:+.3f}]" for r in read[s].values()) + " |")
    rules, result = verdict(read["most"])
    print("\n## Rules, on most\n")
    print("; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in rules.items()) + ".")
    result = "smoke" if args.smoke else result if has_power else "void: no power"
    print(f"\n**Verdict:** {result}\n")

    print("## Deck facts, shrink minus base (descriptive)\n")
    print("| ratings | " + " | ".join(FACTS) + " |\n|" + "---|" * (len(FACTS) + 1))
    facts = {s: {k: reading(sets, [(f"{s}-shrink", f"{s}-base")], lambda r, k=k: r["facts"][k]) for k in FACTS}
             for s in SIZES}
    for s in SIZES:
        print(f"| {s} | " + " | ".join(cell(r) for r in facts[s].values()) + " |")

    print("\n## By rotation, most (descriptive)\n")
    print("| rotation | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 1))
    turns = {}
    for f in range(FOLDS):
        part = {c: {k: {i: r for i, r in v.items() if r["rotation"] == f} for k, v in lab.items()}
                for c, lab in sets.items()}
        turns[f] = {j: reading(part, [("most-shrink", BASE)], win(j)) for j in names}
        print(f"| {f} | " + " | ".join(cell(r) for r in turns[f].values()) + " |")

    print("\n## By set (deck score; C)\n")
    print("| set | " + " | ".join(SIZES) + " |\n|" + "---|" * (len(SIZES) + 1))
    for code in sorted(sets):
        print(f"| {code} | " + " | ".join(
            "; ".join(f"{read[s][j]['sets'][code]:+.3f}" for j in RULE_JUDGES) for s in SIZES) + " |")
    rep.update(power={"readings": power, "has power": has_power}, readings=read, rules=rules, verdict=result,
               facts=facts, rotations=turns)
    save()


if __name__ == "__main__":
    main()
