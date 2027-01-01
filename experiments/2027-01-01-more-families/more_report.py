"""The verdicts (PROTOCOL.md).

    python more_report.py read/ --sets BLB ... TMT --json out/report.json

Reads SET-player.json and SET-app.json. Exit 1 if a check fails: then no reading is shown.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
import splash_report as P  # noqa: E402

base, BY, ALL, cell = P.base, P.BY, P.ALL, P.cell
WHO, THREE = ("player", "app"), ("KTK", "SNC", "TDM")
TRIED = ("all", "frequent")
PAIRS = ("all - charges", "frequent - charges", "all - frequent", "builder - charges", "all - builder", "charges - shipped", "all - shipped",
         "frequent - shipped")
KINDS = ("two", "splash", "three", "more")
Z, Z_TWO, HARM = 1.96, 2.24, 0.10        # 2.24: 95% over two arms
LEAST = {"player": 1000, "app": 300}     # pools a set


def own(cells):
    """[mean, SE] of a few chosen sets, by their own SEs: three sets say little of how much sets differ."""
    return [sum(m for m, _ in cells) / len(cells), sum(s * s for _, s in cells) ** 0.5 / len(cells)]


def verdict(three, rest, app):
    """Each {grader: [points, SE]}: the three-color sets' players, the other sets' players, every set's own pools of the app."""
    gain = all(three[g][0] - Z_TWO * three[g][1] > 0 for g in BY) and three["facts"][0] + Z * three["facts"][1] > 0
    safe = all(x[g][0] - Z * x[g][1] > -HARM for x in (rest, app) for g in BY)
    if gain and safe:
        return "PASSES"
    return "GAINS, BUT MAY HARM OTHER SETS" if gain else "NO GAIN SHOWN"


def offer(verdicts, less):
    """less: {grader: [points, SE]} of all less frequent, over every set's players."""
    good = [a for a in TRIED if verdicts[a] == "PASSES"]
    if len(good) == 2:
        worse = all(less[g][0] + Z * less[g][1] < 0 for g in BY)
        return "frequent" if worse else "all"
    return good[0] if good else "nothing"


def report(res, sets):
    """res: {who: {set: reading}}."""
    r0 = []
    for who in WHO:
        r0 += [(f"{n} ({who})", ok, d) for n, ok, d in P.checks(res[who], sets)]
        if all(s in res[who] for s in sets):
            few = min(sets, key=lambda s: res[who][s]["read"])
            r0.append((f"at least {LEAST[who]} pools in every set ({who})", res[who][few]["read"] >= LEAST[who], f"{few} {res[who][few]['read']:,}"))
    lines = ["# More three-color families in Suggest Deck", ""]
    if any(r["smoke"] for x in res.values() for r in x.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"r0": False}
    at = lambda who, some, g, p: [res[who][s]["readings"][g][p] for s in some]  # noqa: E731
    three, rest = [s for s in sets if s in THREE], [s for s in sets if s not in THREE]
    said = {a: verdict({g: own(at("player", three, g, f"{a} - charges")) for g in ALL}, {g: base.pooled(at("player", rest, g, f"{a} - charges")) for g in ALL},
                       {g: base.pooled(at("app", sets, g, f"{a} - charges")) for g in ALL}) for a in TRIED}
    give = offer(said, {g: base.pooled(at("player", sets, g, "all - frequent")) for g in ALL})
    lines += [""] + [x for k, v in {**said, "offer": give}.items() for x in (f"**{k}: {v}**", "")]
    groups = {"KTK, SNC and TDM": (three, own), f"the other {len(rest)} sets": (rest, base.pooled), "all sets": (sets, base.pooled)}
    for name, (some, mean) in groups.items():
        lines += [f"## {name[0].upper()}{name[1:]}", "", "Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.", "",
                  "| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for p in PAIRS:
            for who in WHO:
                x = [res[who][s]["changed"][p][who] for s in some]
                n, of = sum(c["pools"] for c in x), sum(res[who][s]["pools"][who] for s in some)
                up = ", ".join(str(sum(m > 0 for m, _ in at(who, some, g, p))) for g in BY)
                lines.append(f"| {p} | {who}'s | {n / of:.1%} | " + " | ".join(cell(mean(at(who, some, g, p))) for g in ALL) + " | "
                             + " | ".join(f"{sum(c[g] for c in x) / max(1, n):+.2f}" for g in BY) + f" | {up} |")
        lines += ["", "| decks, players' pools | two colors | splash | three colors | four or five |", "|---|---|---|---|---|"]
        for arm in ("shipped", "charges", "frequent", "all", "builder"):
            k = [sum(res["player"][s]["what"][arm][x] for s in some) for x in KINDS]
            lines.append(f"| {arm} | " + " | ".join(f"{x / sum(k):.1%}" for x in k) + " |")
        lines.append("")
    lines += ["## By set, players' pools", "", "| set | pools | all changes | luck | names | frequent changes | luck | names | all less shipped: luck | names |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for s in sets:
        r = res["player"][s]
        lines.append(f"| {s} | {r['read']:,} | " + " | ".join(f"{r['changed'][p]['player']['pools'] / r['read']:.1%} | " + " | ".join(
            cell(r["readings"][g][p]) for g in BY) for p in PAIRS[:2]) + " | " + " | ".join(cell(r["readings"][g]["all - shipped"]) for g in BY) + " |")
    return lines, {"r0": True, "verdict": said, "offer": give}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    a = ap.parse_args(argv)
    res = {who: {} for who in WHO}
    for who in WHO:
        for s in a.sets:
            path = os.path.join(a.folder, f"{s}-{who}.json")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    res[who][s] = json.load(f)
    lines, out = report(res, a.sets)
    print("\n".join(lines))
    os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0 if out["r0"] else 1


if __name__ == "__main__":
    sys.exit(main())
