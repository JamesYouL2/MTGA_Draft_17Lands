"""The verdicts (PROTOCOL.md).

    python splash_report.py read/ --sets BLB ... TMT --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_report as base  # noqa: E402

BY, ALL = ("luck", "names"), ("luck", "names", "facts")
Z, Z_TWO = 1.96, 2.24       # 2.24: 95% over two arms
BOMB, FIXERS = 1.5, 2       # SDs above the average card; fixing cards for the deck score to charge nothing for missing ones
CHEAP = 0.3                 # a count at the end of a game overstates stranded spells' cost: 0.7 of it is nearer the truth
LEAST = 200                 # decks for a group to be read
GOOD = ((1.5, 99, "bomb (1.5 SDs or more)"), (1.0, 1.5, "1.0 to 1.5"), (0.5, 1.0, "0.5 to 1.0"), (-9, 0.5, "under 0.5"))
SCORE = ((-99, -6), (-6, -4), (-4, -3), (-3, -2), (-2, -1), (-1, 0), (0, 99))
cell = base.cell


def mean(rows, key):
    """[mean over decks, SE from how much the sets' decks differ from it]. rows: [(set, splash deck)]."""
    sums, n = {}, len(rows)
    for s, r in rows:
        t = sums.setdefault(s, [0.0, 0])
        t[0] += key(r)
        t[1] += 1
    m, k = sum(t for t, _ in sums.values()) / n, len(sums)
    return [m, (sum((t - m * c) ** 2 for t, c in sums.values()) * k / max(1, k - 1)) ** 0.5 / n]


def group(rows):
    return {**{g: mean(rows, lambda r, g=g: r[g]) for g in ALL}, "cheap": mean(rows, lambda r: r["luck"] - CHEAP * r["stranded"])}


def does(got):
    """A group's verdict. To pay it must beat the high price for colors; to lose, lose at the low one."""
    if all(got[g][0] - Z * got[g][1] > 0 for g in BY):
        return "PAYS"
    if all(got[g][0] + Z * got[g][1] < 0 for g in ("cheap", "names")):
        return "LOSES"
    return "NOT SETTLED"


def gains(got):
    """A weaker penalty against the shipped one."""
    if all(got[g][0] - Z_TWO * got[g][1] > 0 for g in BY) and got["facts"][0] + Z * got["facts"][1] > 0:
        return "PASSES"
    return "HURTS" if any(got[g][0] + Z * got[g][1] < 0 for g in BY) else "NO GAIN SHOWN"


def checks(res, sets):
    missing = [s for s in sets if s not in res]
    out = [("every set is there", not missing, ", ".join(missing) or "ok")]
    if missing:
        return out
    worst = min(res, key=lambda s: res[s]["read"] / res[s]["sampled"])
    share = res[worst]["read"] / res[worst]["sampled"]
    out.append(("at least 90% of the pools are read in every set", share >= 0.9, f"{worst} {share:.1%}"))
    for g in ALL:
        z = [x for r in res.values() for x in r["deals"][g]]
        m, n = sum(z) / len(z), len(z)
        sd = (sum((x - m) ** 2 for x in z) / (n - 1)) ** 0.5
        out.append((f"random results read zero, with the right SE ({g})", abs(m) < 3 / n ** 0.5 and 0.6 < sd < 1 + 3 / (2 * n) ** 0.5,
                    f"mean z {m:+.2f}, spread {sd:.2f}, {n} deals"))
        m, se = base.over(res, "readings", g, "weaker - two")
        out.append((f"a deck without its three best spells reads worse by 3 SEs ({g})", m < -3 * se, f"{m:+.2f} ({se:.2f})"))
    gone = [(r["prices"][h]["mulligans"][1], s) for s, r in res.items() for h in ("1", "2")]
    out.append(("a mulligan costs 5 to 25 points", all(-25 < x < -5 for x, _ in gone), f"{min(gone)[0]:+.0f} to {max(gone)[0]:+.0f}"))
    price = [(r["prices"][h]["costs"]["seen"], s) for s, r in res.items() for h in ("1", "2")]
    out.append(("a stranded spell costs something in every half", max(price)[0] < 0, f"{min(price)[0]:+.1f} to {max(price)[0]:+.1f}"))
    return out


def report(res, sets, _=None):
    r0 = checks(res, sets)
    lines = ["# Splash or two colors, from the same pool", ""]
    if any(r["smoke"] for r in res.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"r0": False}
    res = {s: res[s] for s in sets}
    rows = [(s, r) for s, x in res.items() for r in x["splashes"]]
    main = [x for x in rows if x[1]["size"] == 1 and x[1]["best"] >= BOMB and x[1]["fixers"] >= FIXERS]
    out = {"r0": True, "verdict": {}, "groups": {}}
    enough = len(main) >= LEAST
    out["verdict"]["one bomb splashed, with two fixers or more"] = does(group(main)) if enough else f"NOT SETTLED (only {len(main)} decks)"
    arms = {a: {g: base.over(res, "readings", g, f"{a} - shipped") for g in ALL} for a in ("half", "none")}
    out["verdict"].update({f"{a} the splash penalty": gains(x) for a, x in arms.items()})
    lines += [""] + [x for k, v in out["verdict"].items() for x in (f"**{k}: {v}**", "")]
    head = ("| decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |", "|---|---|---|---|---|---|---|---|")
    pools = sum(r["read"] for r in res.values())

    def row(label, some):
        if len(some) < LEAST:
            return f"| {label} | {len(some):,} | | too few | | | | | |"
        got = out["groups"][label] = group(some)
        said = [r["score"] for _, r in some if r["score"] is not None]
        return (f"| {label} | {len(some):,} | {len(some) / pools:.1%} | " + " | ".join(cell(got[g]) for g in ("luck", "cheap", "names", "facts"))
                + f" | {sum(said) / len(said):+.1f} | {does(got)} |")

    lines += ["## A splash less the two-color deck", "", "Points of game win rate (SE) a deck. \"Deck score\" is the change the app sees, in its own"
              " points: one is about 1.2 points of win rate.", ""]
    for k in (1, 2, 3):
        mine = [x for x in rows if x[1]["size"] == k]
        lines += [f"**{k} splash card{'s' if k > 1 else ''}**, by the best of them and the deck's fixing cards:", "", "| splash " + head[0], "|---" + head[1]]
        for lo, hi, name in GOOD:
            for few, fix in ((lambda f: f < FIXERS, "0 or 1 fixer"), (lambda f: f >= FIXERS, "2 or more")):
                lines.append(row(f"{k}: {name}, {fix}", [x for x in mine if lo <= x[1]["best"] < hi and few(x[1]["fixers"])]))
        lines += [row(f"{k}: all", mine), ""]
    lines += ["**Does the deck score get it right?** All splash decks by the change it sees:", "", "| deck score " + head[0], "|---" + head[1]]
    for lo, hi in SCORE:
        label = f"over {lo}" if hi == 99 else f"under {hi}" if lo == -99 else f"{lo} to {hi}"
        lines.append(row(label, [x for x in rows if x[1]["score"] is not None and lo <= x[1]["score"] < hi]))
    lines += ["", "**One bomb, two or more fixers, by whose pool it is:**", "", "| pools " + head[0], "|---" + head[1]]
    lines += [row(f"the {who}'s", [x for x in main if x[1]["sample"] == who]) for who in ("app", "player")]
    lines += ["", "## Suggest Deck with a weaker penalty", "", "Mean of the sets, over every pool, and by changed deck.", "",
              "| arms | pools changed | luck | names | facts | a changed deck: luck | names |", "|---|---|---|---|---|---|---|"]
    for p in ("half - shipped", "none - shipped", "none - half"):
        for who in (("app", "player"), ("app",), ("player",)):
            n = sum(r["changed"][p][w]["pools"] for r in res.values() for w in who)
            of = sum(r["pools"][w] for r in res.values() for w in who)
            total = {g: sum(r["changed"][p][w][g] for r in res.values() for w in who) for g in ALL}
            a = [cell(base.over(res, "readings", g, p)) for g in ALL] if len(who) == 2 else [f"{total[g] / of:+.3f}" for g in ALL]
            label = p if len(who) == 2 else f"{p}, the {who[0]}'s pools"
            lines.append(f"| {label} | {n / of:.1%} | " + " | ".join(a) + " | " + " | ".join(f"{total[g] / max(1, n):+.2f}" for g in BY) + " |")
    out["arms"] = arms
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.argv += ["--drafts", "0"]
    sys.exit(base.main())
