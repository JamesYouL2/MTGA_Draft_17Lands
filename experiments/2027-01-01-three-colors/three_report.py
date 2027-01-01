"""The verdicts (PROTOCOL.md).

    python three_report.py read/ --sets KTK SNC TDM --drafts 1500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_report as base  # noqa: E402

Z_SETS, Z = 2.39, 1.96      # 2.39: 95% over three sets
BY = ("luck", "names")
REAL = 4                    # spells outside the top two colors, on average, for decks to count as three colors
MISS = 1.0                  # points a grader may misjudge three colors against two on players' decks
CHECKS = base.checks


def trusted(r, grader):
    """Does a grader, fit on one half of players' decks, get the gap between three colors and two right on the other?"""
    two, three = (r["misses"][grader][k] for k in ("two colors", "three colors"))
    return abs(three[0] - two[0]) <= MISS or abs(three[0] - two[0]) <= Z * (two[1] ** 2 + three[1] ** 2) ** 0.5


def in_a_set(r, pair="three - two"):
    """One set's verdict on three colors against two."""
    if not trusted(r, "names"):
        return "NOT SETTLED (the deck model misjudges three colors here)"
    if r["facts"]["three"]["off2_spells"] < REAL:
        return "NOT SETTLED (its three-color decks fall short of three colors)"
    got = {g: r["readings"][g][pair] for g in (*BY, "facts")}
    if all(got[g][0] - Z_SETS * got[g][1] > 0 for g in BY) and got["facts"][0] + Z * got["facts"][1] > 0:
        if any(r["readings"][g]["three - shipped"][0] <= 0 for g in BY):
            return "NOT SETTLED (three beats the two-color drafter, but not the app)"
        return "THREE COLORS WIN MORE"
    if all(got[g][0] + Z_SETS * got[g][1] < 0 for g in BY):
        return "TWO COLORS WIN MORE"
    return "NOT SETTLED"


def free(res):
    """The drafter that may choose, against the one kept to two: on the mean of the sets."""
    got = {g: base.over(res, "readings", g, "free - two") for g in (*BY, "facts")}
    if all(got[g][0] - Z * got[g][1] > 0 for g in BY) and got["facts"][0] + Z * got["facts"][1] > 0:
        return "PASSES"
    return "HURTS" if any(got[g][0] + Z * got[g][1] < 0 for g in BY) else "NO GAIN SHOWN"


def checks(res, sets, drafts):
    """lean_report's checks, with limits that suit three sets in place of nineteen, and this experiment's own."""
    out = CHECKS(res, sets, drafts)
    if len(out) == 1:
        return out
    out = [x for x in out if "random results" not in x[0] and "win rate alone" not in x[0]]
    for g in base.ALL:
        z = [x for r in res.values() for x in r["deals"][g]]
        m, n = sum(z) / len(z), len(z)
        sd = (sum((x - m) ** 2 for x in z) / (n - 1)) ** 0.5
        out.append((f"random results read zero, with the right SE ({g})", abs(m) < 3 / n ** 0.5 and 0.6 < sd < 1 + 3 / (2 * n) ** 0.5,
                    f"mean z {m:+.2f}, spread {sd:.2f}, {n} deals"))
    for g in ("facts", "names"):
        cells = [r["readings"][g][base.POWER] for r in res.values()]
        m, se = sum(x for x, _ in cells) / len(cells), sum(s * s for _, s in cells) ** 0.5 / len(cells)
        out.append((f"win rate alone reads worse by 3 SEs over the sets ({g})", m < -3 * se, f"{m:+.2f} ({se:.2f})"))
    off = lambda a: {s: r["facts"][a]["off2_spells"] for s, r in res.items()}  # noqa: E731
    show = lambda x: ", ".join(f"{s} {v:.1f}" for s, v in x.items())  # noqa: E731
    out.append(("the two-color drafter's decks are two colors", max(off("two").values()) < 0.3, show(off("two"))))
    out.append((f"the three-color drafter's decks are three colors in some set (a set under {REAL} gets no verdict)",
                max(off("three").values()) >= REAL, show(off("three"))))
    price = {(s, h): (r["prices"][h]["costs"]["seen"], r["prices"][h]["SE"]["seen"]) for s, r in res.items() for h in ("1", "2")}
    worst = max(price, key=lambda k: price[k][0] + 3 * price[k][1])
    out.append(("a stranded spell costs something in every half (3 SEs)", price[worst][0] + 3 * price[worst][1] < 0,
                f"weakest {worst[0]} {price[worst][0]:+.1f} ({price[worst][1]:.1f})"))
    gone = [r["prices"][h]["mulligans"] for r in res.values() for h in ("1", "2")]
    out.append(("a mulligan costs 5 to 25 points", all(-25 < x < -5 for _, x in gone), ", ".join(f"{x:+.0f}" for _, x in gone)))
    return out


def report(res, sets, drafts):
    r0 = checks(res, sets, drafts)
    lines = ["# Three colors or two", ""]
    if any(r["smoke"] for r in res.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"r0": False}
    res = {s: res[s] for s in sets}
    pairs, cell = list(res[sets[0]]["readings"]["facts"]), base.cell
    out = {"r0": True, "verdict": {s: in_a_set(r) for s, r in res.items()}, "sets": res}
    out["verdict"]["free to choose"] = free(res)
    lines += [""] + [x for k, v in out["verdict"].items() for x in (f"**{k}: {v}**", "")]
    lines += ["Points of game win rate (SE). Luck and names decide.", "",
              "| set | arms | decks differ | luck | names | facts | names, without player controls |", "|---|---|---|---|---|---|---|"]
    for p in pairs:
        for s, r in res.items():
            row = [r["readings"][g][p] for g in (*BY, "facts")] + [r["without players"]["names"][p]]
            lines.append(f"| {s} | {p} | {r['differ'][p]:.0%} | " + " | ".join(map(cell, row)) + " |")
        row = [base.over(res, "readings", g, p) for g in (*BY, "facts")] + [base.over(res, "without players", "names", p)]
        lines.append(f"| **mean** | {p} | | " + " | ".join(map(cell, row)) + " |")
    lines += ["", "Luck in parts. \"At 0.7\" charges stranded spells at 0.7 of the measured price, nearer the true cost (PROTOCOL.md).", "",
              "| set | arms | spells | fit | stranded | tapped lands | mulligans | total at 0.7 |", "|---|---|---|---|---|---|---|---|"]
    for p in pairs[:2] + ["two - shipped"]:
        for s, r in res.items():
            x = r["luck parts"].get(p)
            if x:
                lines.append(f"| {s} | {p} | " + " | ".join(f"{x[k]:+.2f}" for k in ("spells", "fit", "stranded", "tapped", "mulligans"))
                             + f" | {r['readings']['luck'][p][0] - 0.3 * x['stranded']:+.2f} |")
    lines += ["", "What stranding costs, in points, by half of the drafts:", "",
              "| set | half | in the opening hand | seen by the end | a tapped land | extra mulligans a stranded spell | points a mulligan |",
              "|---|---|---|---|---|---|---|"]
    for s, r in res.items():
        for h in ("1", "2"):
            x = r["prices"][h]
            lines.append(f"| {s} | {h} | " + " | ".join(cell([x["costs"][k], x["SE"][k]]) for k in ("hand", "seen", "tapped"))
                         + f" | {x['mulligans'][0]:+.3f} | {x['mulligans'][1]:+.1f} |")
    lines += ["", "Players' decks: points won beyond what a grader predicts from the other half's games.", "",
              "| set | grader | two colors | three colors | games, two / three | trusted |", "|---|---|---|---|---|---|"]
    for s, r in res.items():
        for g, x in r["misses"].items():
            two, three = x["two colors"], x["three colors"]
            lines.append(f"| {s} | {g} | {cell(two)} | {cell(three)} | {two[2]:,} / {three[2]:,} | {'yes' if trusted(r, g) else '**no**'} |")
    judges, arms = list(res[sets[0]]["judges"][pairs[0]]), list(res[sets[0]]["facts"])
    lines += ["", "By the general judges (they decide nothing):", ""]
    lines += ["| set | arms | " + " | ".join(judges) + " |", "|---|---|" + "---|" * len(judges)]
    lines += [f"| {s} | {p} | " + " | ".join(cell(r["judges"][p][j]) for j in judges) + " |" for p in pairs[:2] for s, r in res.items()]
    lines += ["", "Mean facts of the decks:", "", "| set | fact | " + " | ".join(arms) + " |", "|---|---|" + "---|" * len(arms)]
    for s, r in res.items():
        lines += [f"| {s} | {f} | " + " | ".join(f"{r['facts'][a][f]:.2f}" for a in arms) + " |"
                  for f in ("q_mean", "off2_spells", "n_colors", "duals", "lands", "src_short", "creatures", "removal", "cmc_mean")]
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
