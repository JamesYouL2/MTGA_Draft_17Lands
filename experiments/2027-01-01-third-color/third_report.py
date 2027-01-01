"""The verdicts (PROTOCOL.md).

    python third_report.py --first first/ --read read/ --rules rules.json --sets BLB ... TMT --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
sys.path.insert(0, HERE)
import splash_report as P  # noqa: E402
import third_rule  # noqa: E402

base, BY, ALL, cell = P.base, P.BY, P.ALL, P.cell
DESIGN, CONFIRM, MILD = "SNC", ("KTK", "TDM"), ("FRA",)
WHO, RULES = ("player", "app"), ("design", "others")
Z, Z_TWO, HARM = 1.96, 2.24, 0.10   # 2.24: 95% over two rules
LEAST = {"player": 1000, "app": 300}
FEW = 50                            # three-color decks for a family to be shown


def within(cells):
    """[mean, SE] of a few chosen sets: their own SEs, since two sets can't say how much sets differ."""
    return [sum(m for m, _ in cells) / len(cells), sum(s * s for _, s in cells) ** 0.5 / len(cells)]


def confirms(cells):
    """cells: {grader: [reading of each confirming set]}."""
    mean = {g: within(x) for g, x in cells.items()}
    if all(mean[g][0] - Z_TWO * mean[g][1] > 0 and all(m > 0 for m, _ in cells[g]) for g in BY) and mean["facts"][0] + Z * mean["facts"][1] > 0:
        return "CONFIRMED"
    return "HURTS" if any(mean[g][0] + Z * mean[g][1] < 0 for g in BY) else "NOT CONFIRMED"


def harmless(readings):
    return all(m - Z * se > -HARM for m, se in readings)


def checks(first, read, sets):
    out = []
    for who in WHO:
        res = {s: read[s, who] for s in sets if (s, who) in read and (s, who) in first}
        out += [(f"{n} ({who})", ok, d) for n, ok, d in P.checks(res, sets)]
        if len(res) == len(sets):
            few = min(sets, key=lambda s: res[s]["read"])
            out.append((f"at least {LEAST[who]} pools in every set ({who})", res[few]["read"] >= LEAST[who], f"{few} {res[few]['read']:,}"))
    return out


def families(rows):
    """{family: rows} of the sets' players' pools, most common first, each pool's best deck of that family."""
    by = {}
    for r in rows:
        by.setdefault(r["family"], []).append(r)
    return dict(sorted(by.items(), key=lambda x: -len(x[1])))


def report(first, read, rules, sets):
    r0 = checks(first, read, sets)
    lines = ["# When does a third color pay?", ""]
    if any(r["smoke"] for r in (*first.values(), *read.values())):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"r0": False}
    rest = [s for s in sets if s not in (DESIGN, *CONFIRM)]
    at = lambda s, who, g, c: read[s, who]["readings"][g][f"{c} - shipped"]  # noqa: E731
    out = {"r0": True, "verdict": {}}
    for c in RULES:
        out["verdict"][f"{c}, in {' and '.join(CONFIRM)}"] = confirms({g: [at(s, "player", g, c) for s in CONFIRM] for g in ALL})
        out["verdict"][f"{c}, no harm in the other {len(rest)} sets"] = "YES" if all(
            harmless([base.pooled([at(s, who, g, c) for s in rest]) for g in BY]) for who in WHO) else "NO"
    lines += [""] + [x for k, v in out["verdict"].items() for x in (f"**{k}: {v}**", "")]
    lines += ["## The rules' decks less Suggest Deck's", "", "Points of game win rate (SE) over every pool, then for each deck the rule changes.", "",
              "| rule | set | pools | changed | luck | names | facts | a changed deck: luck | names |", "|---|---|---|---|---|---|---|---|---|"]
    groups = [(DESIGN, [DESIGN]), *((s, [s]) for s in CONFIRM), *((s, [s]) for s in MILD), (f"the other {len(rest)}", rest)]
    for c in RULES:
        for name, some in groups:
            for who in WHO:
                x = [read[s, who]["changed"][f"{c} - shipped"] for s in some]
                n, of = sum(k["pools"] for k in x), sum(read[s, who]["read"] for s in some)
                lines.append(f"| {c} | {name} | {who}'s | {n / of:.1%} | " + " | ".join(
                    cell(base.pooled([at(s, who, g, c) for s in some])) for g in ALL)
                    + " | " + " | ".join(f"{sum(k[g] for k in x) / max(1, n):+.2f}" for g in BY) + " |")
    both = {name: {g: base.pooled([read[s, "player"]["readings"][g]["design - others"] for s in some]) for g in ALL} for name, some in groups}
    lines += ["", "Design less others, players' pools:", "", "| set | luck | names | facts |", "|---|---|---|---|"]
    lines += [f"| {name} | " + " | ".join(cell(x[g]) for g in ALL) + " |" for name, x in both.items()]
    lines += ["", "## The price of a third color", "", "Points of game win rate. \"Needed\" is the GIH WR that a family as strong as the pair must add,"
              " summed over its cards.", "", "| fitted on | grader | " + " | ".join(third_rule.TERMS) + " | needed with "
              + " | with ".join(t for t in third_rule.TERMS if t.startswith("fixers")) + " |", "|---|---|" + "---|" * (len(third_rule.TERMS) + 3)]
    everywhere = third_rule.fit({s: [r for r in first[s, "player"]["rows"]] for s in sets})
    for name, rule in ((DESIGN, rules[sets[0]]["design"]), ("all sets", everywhere)):
        for g in third_rule.GRADERS:
            b = dict(zip(third_rule.TERMS, rule[g]))
            lines.append(f"| {name} | {g} | " + " | ".join(f"{b[t]:+.3f}" for t in third_rule.TERMS) + " | "
                         + " | ".join(f"{-b[t] / b['gain']:+.1f}" for t in third_rule.TERMS if t.startswith("fixers")) + " |")
    for s in (DESIGN, *CONFIRM, *MILD, "DMU", "EOE"):
        if s not in sets:
            continue
        rows = [r for r in first[s, "player"]["rows"] if third_rule.usable(r)]
        lines += ["", f"## {s}: three-color decks less Suggest Deck's, by family (players' pools)", "",
                  "| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for f, x in families(rows).items():
            if len(x) >= FEW:
                m = lambda key: float(np.mean([key(r) for r in x]))  # noqa: E731, B023
                lines.append(f"| {f} | {len(x):,} | {m(lambda r: r['strength']):+.1f} | {m(lambda r: r['gain']):+.1f} | {m(lambda r: r['fixers']):.1f} | "
                             + " | ".join(f"{m(k):+.2f}" for k in (lambda r: r["luck"], lambda r: third_rule.points(r, "luck at 0.7"),
                                                                    lambda r: r["names"], lambda r: r["facts"])) + " |")
    lines += ["", "## When Suggest Deck already has three colors or more", "", "Players' pools. The rules leave these decks alone.", "",
              "| set | pools | share | the best two-color deck less it: luck | names | facts |", "|---|---|---|---|---|---|"]
    for name, some in groups:
        x = [r for s in some for r in first[s, "player"]["already"]]
        if x:
            lines.append(f"| {name} | {len(x):,} | {len(x) / sum(read[s, 'player']['read'] for s in some):.1%} | "
                         + " | ".join(f"{float(np.mean([r[g] for r in x])):+.2f}" for g in ALL) + " |")
    out["prices"] = {"design": rules[sets[0]]["design"], "all sets": everywhere}
    return lines, out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--first", "--read", "--rules", "--json"):
        ap.add_argument(k, required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    a = ap.parse_args(argv)
    got = []
    for folder in (a.first, a.read):
        got.append({})
        for s in a.sets:
            for who in WHO:
                path = os.path.join(folder, f"{s}-{who}.json")
                if os.path.exists(path):
                    with open(path, encoding="utf-8") as f:
                        got[-1][s, who] = json.load(f)
    with open(a.rules, encoding="utf-8") as f:
        rules = json.load(f)["rules"]
    lines, out = report(*got, rules, a.sets)
    print("\n".join(lines))
    os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0 if out["r0"] else 1


if __name__ == "__main__":
    sys.exit(main())
