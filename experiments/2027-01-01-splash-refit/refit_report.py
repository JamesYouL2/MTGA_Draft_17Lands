"""The verdict (PROTOCOL.md).

    python refit_report.py read/ --sets BLB ... TMT --json out/report.json

Reads SET-player.json and SET-app.json. Exit 1 if a check fails: then no reading is shown.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
import splash_report as P  # noqa: E402

base, BY, ALL, Z = P.base, P.BY, P.ALL, P.Z
Z_PASS = 2.39                            # 95% over three tries
THREE = ("KTK", "SNC", "TDM")            # where most games are won with three colors or more
WHO = ("player", "app")
PAIRS = ("refit - shipped", "everywhere - shipped", "everywhere - refit", "fixers - shipped", "refit - fixers")
LEAST = {"player": 1000, "app": 300}   # pools a set


def verdict(got):
    """got: {who: {grader: [points, SE]}} of an arm less shipped."""
    low = lambda x: x[0] + Z * x[1] < 0  # noqa: E731
    if any(low(got[w][g]) for w in WHO for g in BY):
        return "HURTS"
    if all(got["player"][g][0] - Z_PASS * got["player"][g][1] > 0 for g in BY) and not any(low(got[w]["facts"]) for w in WHO):
        return "PASSES"
    return "NO GAIN SHOWN"


def report(res, sets):
    """res: {who: {set: reading}}."""
    r0 = []
    for who in WHO:
        r0 += [(f"{n} ({who})", ok, d) for n, ok, d in P.checks(res[who], sets)]
        if all(s in res[who] for s in sets):
            few = min(sets, key=lambda s: res[who][s]["read"])
            r0.append((f"at least {LEAST[who]} pools in every set ({who})", res[who][few]["read"] >= LEAST[who], f"{few} {res[who][few]['read']:,}"))
    lines = ["# The refitted splash charges, on new pools", ""]
    if any(r["smoke"] for x in res.values() for r in x.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"r0": False}
    three = [s for s in sets if s in THREE]
    groups = {"all sets": sets, **({"three-color sets": three} if three else {})}
    got, said = {}, {}
    for name, some in groups.items():
        part = {who: {s: res[who][s] for s in some} for who in WHO}
        x = got[name] = {p: {who: {g: base.over(part[who], "readings", g, p) for g in ALL} for who in WHO} for p in PAIRS}
        said[name] = {a: verdict(x[f"{a} - shipped"]) for a in ("refit", "everywhere")}
    said = {"refit": said["all sets"]["refit"], "everywhere": said["all sets"]["everywhere"],
            "everywhere, three-color sets": said.get("three-color sets", {}).get("everywhere", "NO SUCH SETS")}
    lines += [""] + [x for k, v in said.items() for x in (f"**{k}: {v}**", "")]
    for name, some in groups.items():
        lines += [f"## {name[0].upper()}{name[1:]}", "", "Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.", "",
                  "| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for p in PAIRS:
            for who in WHO:
                rs = [res[who][s] for s in some]
                x = [r["changed"][p][who] for r in rs]
                n, of = sum(c["pools"] for c in x), sum(r["pools"][who] for r in rs)
                up = ", ".join(str(sum(r["readings"][g][p][0] > 0 for r in rs)) for g in BY)
                lines.append(f"| {p} | {who}'s | {n / of:.1%} | " + " | ".join(P.cell(got[name][p][who][g]) for g in ALL) + " | "
                             + " | ".join(f"{sum(c[g] for c in x) / max(1, n):+.2f}" for g in BY) + f" | {up} |")
        lines.append("")
    lines += ["", "**Decks by spells outside the top two colors:**", "", "| arm | pools | 1 to 3 | 4 or more |", "|---|---|---|---|"]
    for arm in ("shipped", "fixers", "refit", "everywhere"):
        for who in WHO:
            x = [r["off"][arm] for r in res[who].values()]
            n = sum(c["decks"] for c in x)
            lines.append(f"| {arm} | {who}'s | {sum(c['splash'] for c in x) / n:.1%} | {sum(c['more'] for c in x) / n:.1%} |")
    lines += ["", "**By set, players' pools** (fixers: fixing cards in a whole pool, and in its shipped deck):", "",
              "| set | pools | fixers, pool | fixers, deck | refit changes | luck | names | everywhere changes | luck | names |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for s in sets:
        r = res["player"][s]
        lines.append(f"| {s} | {r['read']:,} | {r['fixing']['pool']:.1f} | {r['fixing']['cards']:.1f} | " + " | ".join(
            f"{r['changed'][p]['player']['pools'] / r['read']:.1%} | " + " | ".join(P.cell(r["readings"][g][p]) for g in BY) for p in PAIRS[:2]) + " |")
    return lines, {"r0": True, "verdict": said, "readings": got}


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
