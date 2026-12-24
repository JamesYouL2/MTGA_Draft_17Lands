"""Early ratings and two corrections: checks, readings, rules (PROTOCOL.md).

    python early_report.py --results RESULTS --prep PREP --src APP_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 400 --json out.json

Correction minus base on the same day's ratings, paired by draft, win-rate
points, equal weight for each set. Every head of a set shares one draw of early
ratings, so errors come from the spread between sets, not between drafts.
"""

import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-measurement"))
import grade  # noqa: E402

DAYS = (1, 2, 3, 7, 14)
MATURE = 14
SINGLES = ("shrink", "fill")
HEADS = SINGLES + ("both",)
# The days each head is judged on. Few cards are unrated after day 2.
EARLY = {"shrink": (1, 2, 3, 7), "fill": (1, 2), "both": (1, 2, 3, 7)}
CELLS = [f"d{d}-{h}" for d in DAYS for h in ("base",) + HEADS]
POWER, POWER_BASE = "d3-gihwr-only", "d3-base"
AGAIN = "d1-both"
RULE_JUDGES, GUARD_JUDGES = ("deck score", "C"), ("C+", "D")
GAIN = 0.05
MARGIN, GUARD = 0.05, 0.10
LEFT_OUT = 0.02
FACTS = ("score", "creatures", "removal", "n_colors", "off2_spells", "lands", "q_mean", "q_unrated")
# Two-sided 95% points of Student's t, by degrees of freedom.
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23,
       11: 2.20, 12: 2.18, 13: 2.16, 14: 2.145, 15: 2.13, 16: 2.12, 17: 2.11, 18: 2.10}


def ratings_of(label):
    """The ratings a cell's advisor and deck builder read."""
    label = label.removeprefix("check-")
    return POWER_BASE if label == POWER else label


def load_set(results, prep, code, app_cls, judges, late):
    """{label: {draft id: None or {"win": {judge: x}, "facts": {...}}}}, seconds, notes."""
    out, seconds, notes = {}, {}, {}
    apps = {}
    for path in sorted(glob.glob(os.path.join(results, "**", f"{code}-*", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        label, name = data["label"], ratings_of(data["label"])
        if name not in apps:
            grader = apps[name] = grade.Grader(prep, app_cls)
            grader.apps = {(code, "a"): app_cls(os.path.join(prep, code, f"{name}.json.gz")), (code, "b"): late}
        grader = apps[name]
        seconds[label] = seconds.get(label, 0) + data["seconds"]
        rows = [(d["id"], bool(d["sim"]), grader.facts(code, d) if d["sim"] else None) for d in data["drafts"]]
        facts = [g[0] for _, _, g in rows if g]
        wins = {j.name: iter(j.win(facts)) for j in judges} if facts else {}
        lab = out.setdefault(label, {})
        for i, sim, g in rows:
            if i in lab:
                raise SystemExit(f"{code} {label}: draft {i} twice")
            rec = {"sim": sim, "win": None}
            if g:
                rec["win"] = {"deck score": round(g[1], 9), **{k: round(float(next(v)), 9) for k, v in wins.items()}}
                rec["facts"] = {k: float(g[0][k]) for k in FACTS}
            lab[i] = rec
        if grader.counts.get(code):
            notes[name] = grader.counts[code]
    return out, seconds, notes


def check(sets, expected, drafts):
    fails = [f"{c}: no results" for c in expected if c not in sets]
    for code, lab in sorted(sets.items()):
        base = lab.get("d1-base", {})
        if len(base) != drafts:
            fails.append(f"{code}: {len(base)} drafts, not {drafts}")
        for cell in CELLS + [POWER]:
            c = lab.get(cell, {})
            if set(c) != set(base) or any(c[i]["sim"] != base[i]["sim"] for i in c):
                fails.append(f"{code} {cell}: not the same drafts as d1-base")
                continue
            sims = [r for r in c.values() if r["sim"]]
            lost = sum(r["win"] is None for r in sims)
            if lost > LEFT_OUT * len(sims):
                fails.append(f"{code} {cell}: {lost} of {len(sims)} decks not graded")
        again = lab.get(f"check-{AGAIN}", {})
        if not again or any(again[i] != lab.get(AGAIN, {}).get(i) for i in again):
            fails.append(f"{code} {AGAIN}: missing or different when repeated")
    return fails


def reading(sets, pairs, get):
    """{"mean", "se", "low", "high", "sets"}: over the (head cell, base cell) pairs, the
    mean difference for each draft, then for each set, then over sets."""
    per = {}
    for code, lab in sorted(sets.items()):
        ids = [i for i in lab[pairs[0][0]] if all(lab[c][i]["win"] for p in pairs for c in p)]
        per[code] = float(np.mean([[get(lab[h][i]) - get(lab[b][i]) for h, b in pairs] for i in ids]))
    x = np.array(list(per.values()))
    n = len(x)
    se = float(x.std(ddof=1) / np.sqrt(n)) if n > 1 else float("inf")
    half = T95.get(n - 1, 1.96) * se if n > 1 else float("inf")
    return {"mean": float(x.mean()), "se": se, "low": float(x.mean()) - half, "high": float(x.mean()) + half,
            "sets": per}


def win(judge):
    return lambda r: r["win"][judge]


def verdict(e):
    """Rules on one head's readings: e["early"][judge] and e["days"][day][judge]."""
    rules = {
        "1. early gain": all(e["early"][j]["mean"] >= GAIN and e["early"][j]["low"] > 0 for j in RULE_JUDGES),
        "2. C+ and D early": all(e["early"][j]["low"] > -MARGIN for j in GUARD_JUDGES),
        "3. day 14": all(e["days"][MATURE][j]["low"] > -MARGIN for j in RULE_JUDGES)
        and all(e["days"][MATURE][j]["low"] > -GUARD for j in GUARD_JUDGES),
        "4. no day worse": not any(e["days"][d][j]["high"] < 0 for d in DAYS for j in RULE_JUDGES),
    }
    return rules, all(rules.values())


def choose(passes, early_c):
    ok = [h for h in SINGLES if passes[h]]
    if not ok:
        return "no change" + (" (both passes only together: a lead, not a port)" if passes["both"] else "")
    if len(ok) == 2 and passes["both"]:
        return "port shrink and fill"
    best = max(ok, key=lambda h: early_c[h])
    return f"port {best} alone"


def cell(r):
    return f"{r['mean']:+.3f} ({r['se']:.3f})"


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
    sets, seconds, notes = {}, {}, {}
    for code in args.sets:
        late = App(os.path.join(args.prep, code, "late.json.gz"))
        lab, s, n = load_set(args.results, args.prep, code, App, judges, late)
        if lab:
            sets[code] = lab
        for k, v in s.items():
            seconds[k] = seconds.get(k, 0) + v
        if n:
            notes[code] = n
    fails = check(sets, args.sets, args.drafts)
    rep = {"failures": fails, "notes": notes, "seconds": seconds}

    def save():
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)

    print("# The advisor on early ratings\n")
    if args.smoke:
        print("**Smoke run: no number here is a result.**\n")
    print(f"Process hours: {sum(seconds.values()) / 3600:.1f}. Decks left out or noted: {notes or 'none'}.\n")
    print("## R0, checks\n")
    if fails:
        print(f"**FAILED** ({len(fails)}):\n\n" + "\n".join(f"- {x}" for x in fails[:60]))
        save()
        raise SystemExit(1)
    print("Passed.\n")

    power = {j: reading(sets, [(POWER, POWER_BASE)], win(j)) for j in names}
    has_power = all(power[j]["high"] < 0 and power[j]["mean"] <= -3 * power[j]["se"] for j in RULE_JUDGES)
    rep["power"] = {"readings": power, "has power": has_power}
    print("## Power (win rate alone on day 3 ratings, known worse)\n")
    print("; ".join(f"{j} {cell(power[j])}" for j in names) + f": {'has power' if has_power else '**no power**'}.\n")

    print("## Readings: correction minus base on the same ratings\n")
    print("Win-rate points (SE between sets).\n")
    print("| head | days | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 2))
    rep["heads"], passes = {}, {}
    for h in HEADS:
        e = {"early": {j: reading(sets, [(f"d{d}-{h}", f"d{d}-base") for d in EARLY[h]], win(j)) for j in names},
             "days": {d: {j: reading(sets, [(f"d{d}-{h}", f"d{d}-base")], win(j)) for j in names} for d in DAYS}}
        e["rules"], passes[h] = verdict(e)
        rep["heads"][h] = e
        print(f"| **{h}** | {', '.join(map(str, EARLY[h]))} | " + " | ".join(cell(e['early'][j]) for j in names) + " |")
        for d in DAYS:
            print(f"| {h} | {d} | " + " | ".join(cell(e["days"][d][j]) for j in names) + " |")
    print("\n## Rules\n")
    rules = list(rep["heads"]["both"]["rules"])
    print("| head | " + " | ".join(rules) + " | passes |\n|" + "---|" * (len(rules) + 2))
    for h in HEADS:
        r = rep["heads"][h]["rules"]
        print(f"| {h} | " + " | ".join("yes" if r[k] else "no" for k in rules) + f" | {'**yes**' if passes[h] else 'no'} |")
    rep["verdict"] = ("smoke" if args.smoke else "void: no power" if not has_power
                      else choose(passes, {h: rep["heads"][h]["early"]["C"]["mean"] for h in HEADS}))
    print(f"\n**Verdict:** {rep['verdict']}\n")

    print("## What early ratings cost (descriptive): each day's base minus day 14's\n")
    print("| day | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 1))
    rep["cost"] = {}
    for d in DAYS[:-1]:
        row = rep["cost"][d] = {j: reading(sets, [(f"d{d}-base", f"d{MATURE}-base")], win(j)) for j in names}
        print(f"| {d} | " + " | ".join(cell(row[j]) for j in names) + " |")

    print("\n## Deck facts, correction minus base, early days (descriptive)\n")
    print("| head | " + " | ".join(FACTS) + " |\n|" + "---|" * (len(FACTS) + 1))
    for h in HEADS:
        row = {k: reading(sets, [(f"d{d}-{h}", f"d{d}-base") for d in EARLY[h]], lambda r, k=k: r["facts"][k])
               for k in FACTS}
        rep["heads"][h]["facts"] = row
        print(f"| {h} | " + " | ".join(cell(row[k]) for k in FACTS) + " |")

    print("\n## By set, early days (deck score; C)\n")
    print("| set | " + " | ".join(HEADS) + " |\n|" + "---|" * (len(HEADS) + 1))
    for code in sorted(sets):
        print(f"| {code} | " + " | ".join("; ".join(
            f"{rep['heads'][h]['early'][j]['sets'][code]:+.3f}" for j in RULE_JUDGES) for h in HEADS) + " |")
    save()


if __name__ == "__main__":
    main()
