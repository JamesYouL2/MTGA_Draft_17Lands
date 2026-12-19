"""Off-color rules on 4.36: checks, readings and the decision (PROTOCOL.md).

    python offcolor_report.py --results RESULTS --prep PREP --src BASE_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 500 --json out.json

Head minus base (4.36), paired by draft, win-rate points, equal weight over
sets. Files are read one set at a time and slimmed.
"""

import argparse
import glob
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-measurement"))
import grade  # noqa: E402  (puts the deck-value and Tools folders on the path)
import p3_checks  # noqa: E402
from p3_report import combine, fmt  # noqa: E402

BASE, POWER = "base", "gihwr-only"
CANDIDATES = ("flat", "flat-guard")  # in order of preference
HEADS = CANDIDATES + ("noguard", POWER)
RULE_JUDGES = ("deck score", "C")
MARGIN = 0.05      # points a simplification may cost at most (95% bound)
LEFT_OUT = 0.02    # largest share of a set's drafts without a graded deck
FACTS = ("score", "creatures", "removal", "n_colors", "off2_spells", "off2_pips", "lands", "duals", "q_mean")
OFF = ("1", "2+", "2+ unfixed")


def slim(d, graded):
    """What the readings use of one draft. All heads score the same drafter picks
    (checked), so mean rank per draft is all the rank-regret slope reads."""
    p = d["picks"]
    return {**{k: d[k] for k in ("id", "skill", "games", "wins", "losses")},
            "keys": [(x[0], x[1]) for x in p], "tops": [x[5] for x in p],
            "picks": [[0, 0, float(np.mean([x[2] for x in p])), float(np.mean([x[3] for x in p]))]] if p else [],
            "off": d["off"], "sim": d["sim"] is not None, "graded": graded,
            "short": bool(d["sim"] and d["sim"]["pool_size"] < 42)}


def load_set(results, code, grader, judges):
    """{label: {draft id: slim record}} of one set, its failures and seconds."""
    out, fails, seconds = defaultdict(dict), [], Counter()
    for path in sorted(glob.glob(os.path.join(results, "**", f"{code}-*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        label = data["label"]
        seconds[label] += data["seconds"]
        rows, facts = [], []
        for d in data["drafts"]:
            g = grader.facts(code, d) if d["sim"] else None
            rows.append((d, g))
            facts += [g[0]] if g else []
        wins = {j.name: iter(j.win(facts)) for j in judges} if facts else {}
        for d, g in rows:
            graded = None
            if g:
                # Rounded: a judge's last digit changes with how many decks it reads at once.
                graded = {"win": {"deck score": round(g[1], 9), **{k: round(float(next(v)), 9) for k, v in wins.items()}},
                          "facts": {k: float(g[0][k]) for k in FACTS}}
            if d["id"] in out[label]:
                fails.append(f"{code} {label}: draft {d['id']} twice")
            out[label][d["id"]] = slim(d, graded)
    return dict(out), fails, seconds


def check(sets, expected, drafts):
    """R0's failures. Readings are shown only if there are none."""
    fails = [f"{c}: no results" for c in expected if c not in sets]
    for code, lab in sorted(sets.items()):
        base = lab.get(BASE, {})
        if len(base) != drafts:
            fails.append(f"{code}: base has {len(base)} drafts, not {drafts}")
        for head in HEADS:
            h = lab.get(head, {})
            if set(h) != set(base):
                fails.append(f"{code} {head}: drafts differ from base's ({len(set(h) ^ set(base))})")
                continue
            bad = [i for i in h if h[i]["keys"] != base[i]["keys"]]
            if bad:
                fails.append(f"{code} {head}: different picks scored in {len(bad)} drafts")
            if any(h[i]["sim"] != base[i]["sim"] for i in h):
                fails.append(f"{code} {head}: simulated different drafts from base")
            again = lab.get(f"check-{head}", {})
            if not again:
                fails.append(f"{code} {head}: base was not repeated in this job")
            elif any(i not in base or again[i] != base[i] for i in again):
                fails.append(f"{code} {head}: base repeated in this job differs from the base job")
        for label in (BASE,) + HEADS:
            x = [d for d in lab.get(label, {}).values() if d["sim"]]
            lost = sum(d["graded"] is None for d in x)
            if x and lost > LEFT_OUT * len(x):
                fails.append(f"{code} {label}: {lost} of {len(x)} simulated decks not graded")
    return fails


def paired(sets, head, get, base=BASE):
    out = {}
    for code, lab in sorted(sets.items()):
        h, b = lab[head], lab[base]
        out[code] = np.array([get(h[i]) - get(b[i]) for i in b if h[i]["graded"] and b[i]["graded"]], dtype=float)
    return out


def win(judge):
    return lambda d: d["graded"]["win"][judge]


def low(r):
    return r[0] - 1.96 * r[1]


def high(r):
    return r[0] + 1.96 * r[1]


def z(r):
    return r[0] / r[1] if r[1] else float(np.sign(r[0]) * np.inf) if r[0] else 0.0


def verdict(all_sets, per_set, rank):
    """(rule results, passes) of one head's readings."""
    worse = sorted(c for c in per_set["C"] if all(high(per_set[j][c]) < -MARGIN for j in RULE_JUDGES))
    out = {"1. not worse": all(low(all_sets[j]) > -MARGIN for j in RULE_JUDGES),
           "2. rank regret": rank[0] < 2 * rank[1] or rank[0] <= 0,
           "3. no set worse": not worse}
    return out, all(out.values()), worse


def choose(passes, flat_vs_guard):
    """The head to port, or None. flat-guard is preferred over a passing flat only
    if flat is worse than it by 3 SEs on both rule judges."""
    if passes["flat"] and not (passes["flat-guard"] and all(z(flat_vs_guard[j]) <= -3 for j in RULE_JUDGES)):
        return "flat"
    return "flat-guard" if passes["flat-guard"] else None


def top_changed(sets, head):
    n = changed = 0
    for lab in sets.values():
        for i, b in lab[BASE].items():
            n += len(b["tops"])
            changed += sum(x != y for x, y in zip(b["tops"], lab[head][i]["tops"]))
    return changed / n if n else float("nan")


def off_share(sets, label, phase, what):
    per = []
    for lab in sets.values():
        tot = Counter()
        for d in lab[label].values():
            tot.update(d["off"])
        per.append(tot[f"{phase} {what}"] / max(1, tot[f"{phase} picks"]))
    return float(np.mean(per))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--prep", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--judges", nargs="+", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--smoke", action="store_true", help="Show readings but apply no rule")
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    from features import App

    judges = [grade.Judge(p) for p in args.judges]
    names = ["deck score"] + [j.name for j in judges]
    sets, fails, seconds = {}, [], Counter()
    notes = {}
    for code in args.sets:
        grader = grade.Grader(args.prep, App)
        lab, f, s = load_set(args.results, code, grader, judges)
        fails += f
        seconds += s
        if lab:
            sets[code] = lab
        if grader.counts:
            notes[code] = grader.counts.get(code)
    fails += check(sets, args.sets, args.drafts)
    rep = {"sets": sorted(sets), "failures": fails, "notes": notes, "seconds": dict(seconds)}

    def save():
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1, default=float)

    print("# Off-color rules on 4.36\n")
    if args.smoke:
        print("**Smoke run: no number here is a result.**\n")
    print("Process hours: " + ", ".join(f"{k} {v / 3600:.1f}" for k, v in sorted(seconds.items())) + "\n")
    print("## R0, checks\n")
    if fails:
        print(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:60]:
            print(f"- {x}")
        save()
        raise SystemExit(1)
    print(f"Passed: {len(sets)} sets, {args.drafts} drafts each; every head has the same drafts and scored the same "
          "drafter picks; base repeated in every head's job matches the base job; nearly every deck was graded.\n")
    print(f"Decks left out or noted: {notes or 'none'}.\n")

    print("## Readings, head minus 4.36\n")
    print("Win-rate points (SE), z. Rank regret: change in the wins slope, positive is worse.\n")
    print("| head | drafts | " + " | ".join(names) + " | rank regret | top card changed |\n|"
          + "---|" * (len(names) + 4))
    rep["heads"], passes = {}, {}
    for head in HEADS:
        per = {j: {c: combine({c: v}) for c, v in paired(sets, head, win(j)).items()} for j in names}
        al = {j: combine(paired(sets, head, win(j))) for j in names}
        reg, _, _ = p3_checks.read(sets, head, {}, lambda p, q, code: True, True, base=BASE)
        rank = reg["rank regret"]
        n = sum(len(v) for v in paired(sets, head, win("C")).values())
        e = rep["heads"][head] = {"readings": al, "per set": per, "rank regret": rank, "drafts": n,
                                  "top changed": top_changed(sets, head)}
        e["rules"], e["passes"], e["worse sets"] = verdict(al, per, rank)
        passes[head] = e["passes"]
        print(f"| {head} | {n} | " + " | ".join(fmt(*al[j]) for j in names)
              + f" | {rank[0]:+.4f} ({rank[1]:.4f}), {z(rank):+.1f} | {e['top changed']:.2%} |")
    fg = {j: combine({c: v for c, v in paired(sets, "flat", win(j), base="flat-guard").items()}) for j in names}
    rep["flat - flat-guard"] = fg
    print(f"| flat − flat-guard | | " + " | ".join(fmt(*fg[j]) for j in names) + " | | |\n")

    p = rep["heads"][POWER]
    power = {"judges": all(z(p["readings"][j]) <= -3 for j in RULE_JUDGES),
             "rank regret": p["rank regret"][0] >= 2 * p["rank regret"][1]}
    rep["power"] = power
    print("## Power (gihwr-only, known worse)\n")
    print("; ".join(f"{k}: {'has power' if v else '**no power**'}" for k, v in power.items()) + ".\n")

    print("## Rules\n")
    cols = ("1. not worse", "2. rank regret", "3. no set worse")
    print("| head | " + " | ".join(cols) + " | passes |\n|---|---|---|---|---|")
    for head in CANDIDATES:
        e = rep["heads"][head]
        print(f"| {head} | " + " | ".join("yes" if e["rules"][c] else "no" for c in cols)
              + f" | {'**yes**' if e['passes'] else 'no'} |")
    old = {h: all(z(rep["heads"][h]["readings"][j]) >= -2 for j in RULE_JUDGES) and rep["heads"][h]["rules"][
        "2. rank regret"] for h in CANDIDATES}
    rep["OFFCOLOR2 rule"] = old
    print("\nOFFCOLOR2's rule, for comparison (Amendment 1; decides nothing): "
          + ", ".join(f"{h} {'passes' if ok else 'fails'}" for h, ok in old.items()) + ".")
    worse = {h: rep["heads"][h]["worse sets"] for h in CANDIDATES if rep["heads"][h]["worse sets"]}
    print(f"\nSets worse on both rule judges: {worse or 'none'}.\n")
    if args.smoke:
        rep["verdict"] = "smoke"
    elif not all(power.values()):
        rep["verdict"] = "void: no power"
    else:
        rep["verdict"] = choose(passes, fg) or "keep 4.36's rules"
    print(f"**Verdict:** {rep['verdict']}\n")

    print("## Off-color cards from pack 2 (share of picks where the top card is one; equal weight over sets)\n")
    print("| run | " + " | ".join(f"{ph}: {w} pip{'s' if w != '1' else ''}" for ph in ("drafter's picks", "own draft")
                                  for w in OFF) + " |\n|" + "---|" * 7)
    rep["off"] = {}
    for label in (BASE,) + HEADS:
        row = [off_share(sets, label, ph, w) for ph in ("replay", "sim") for w in OFF]
        rep["off"][label] = row
        print(f"| {label} | " + " | ".join(f"{x:.2%}" for x in row) + " |")

    print("\n## Deck facts, head minus 4.36\n")
    print("| head | " + " | ".join(FACTS) + " |\n|" + "---|" * (len(FACTS) + 1))
    rep["facts"] = {}
    for head in HEADS:
        row = {k: combine(paired(sets, head, lambda d, k=k: d["graded"]["facts"][k])) for k in FACTS}
        rep["facts"][head] = row
        print(f"| {head} | " + " | ".join(f"{m:+.3f} ({se:.3f})" for m, se in row.values()) + " |")

    print("\n## By set (deck score judge; C)\n")
    print("| set | pools under 42 cards | " + " | ".join(HEADS[:3]) + " |\n|---|---|" + "---|" * 3)
    for code, lab in sorted(sets.items()):
        short = np.mean([d["short"] for d in lab[BASE].values()])
        print(f"| {code} | {short:.0%} | " + " | ".join(
            "; ".join(f"{m:+.3f} ({se:.3f})" for m, se in
                      (rep["heads"][h]["per set"][j][code] for j in RULE_JUDGES)) for h in HEADS[:3]) + " |")
    save()


if __name__ == "__main__":
    main()
