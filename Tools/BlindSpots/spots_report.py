"""Every set together: which leads are blind spots, and how big.

    python spots_report.py read/ --sets BLB ... TMT --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import argparse
import glob
import json
import math
import os
import sys

from read_set import APP_ONLY, PLAYERS_ONLY

LEAST_SETS, SURE = 8, 3.5     # about 50 kinds are looked at
WORK, NOTE = 0.5, 0.2         # win-rate points a draft


def pooled(cells):
    """[mean, SE], equal weight a set; the larger of the sets' own error and their spread."""
    n = len(cells)
    m = sum(x for x, _ in cells) / n
    own = math.sqrt(sum(s * s for _, s in cells)) / n
    apart = math.sqrt(sum((x - m) ** 2 for x, _ in cells) / (n - 1) / n) if n > 1 else 0.0
    return [m, max(own, apart)]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def verdict(size, sure):
    return ("WORK" if abs(size) >= WORK else "note" if abs(size) >= NOTE else "small") if sure else "not shown"


def kinds(res):
    """One row a kind of card seen in enough sets, biggest first."""
    rows = []
    for k in sorted({k for r in res.values() for k in r["groups"]}):
        e = [r["groups"][k] for r in res.values() if "gap" in r["groups"].get(k, {})]
        if len(e) < LEAST_SETS:
            continue
        gap = pooled([x["gap"] for x in e])
        app, players = mean(x["app"] for x in e), mean(x["players"] for x in e)
        # Overrated: what the advisor's own picks of it lose. Underrated: what taking them as often as players would add.
        uses = app if gap[0] < 0 else max(0.0, players - app)
        size = uses * mean(x["share"] for x in e) * gap[0]
        rows.append({"kind": k, "sets": len(e), "app": app, "players": players, "share": mean(x["share"] for x in e), "gap": gap, "size": size,
                     "app took": pooled([x["app took"] for x in e]), "players took": pooled([x["players took"] for x in e]),
                     "verdict": verdict(size, abs(gap[0]) >= SURE * gap[1])})
    return sorted(rows, key=lambda r: -abs(r["size"]))


def checks(res, sets):
    missing = [s for s in sets if s not in res]
    out = [("every set is there", not missing, ", ".join(missing) or "ok")]
    if not missing:
        slope = pooled([[mean(r["slope"]), 0.0] for r in res.values()])
        out.append(("card values rise with GIH WR in every set", all(min(r["slope"]) > 0 for r in res.values()), f"{slope[0]:+.3f} points a copy per GIH WR point"))
        thin = min(res, key=lambda s: res[s]["read_cards"])
        out.append(("at least 40 cards read in every set", res[thin]["read_cards"] >= 40, f"{thin} {res[thin]['read_cards']}"))
        few = min(res, key=lambda s: res[s]["drafts"])
        out.append(("at least 100 strong drafts in every set", res[few]["drafts"] >= 100, f"{few} {res[few]['drafts']}"))
    return out


def cell(r):
    return f"{r[0]:+.2f} ({r[1]:.2f})"


def table(head, rows):
    return ["", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


def report(res, sets):
    r0 = checks(res, sets)
    lines = ["# Blind spots"]
    if any(r["dealt"] for r in res.values()):
        lines += ["", "**TRIAL: wins dealt at random. Nothing here is a finding.**"]
    lines += table(("check", "passed", ""), [(n, "yes" if ok else "**NO**", d) for n, ok, d in r0])
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**A check failed: no reading.**"], {"ok": False}
    res = {s: res[s] for s in sets}
    total = pooled([r["all picks"] for r in res.values()])
    ks = kinds(res)
    lines += ["", "## Who is right when they differ?", "",
              f"The advisor's card less the strong player's, by draw luck: **{cell(total)} win-rate points a draft**, over "
              f"{mean(r['differ'] for r in res.values()):.1f} picks a draft where both took spells. They agree on {mean(r['agree'] for r in res.values()):.0%} of picks."]
    lines += ["", "## Kinds of card", "", "Gap: points a copy adds over what its GIH WR says. Size: points a draft at stake.",
              f"Sure: {SURE} SEs. Work: {WORK} a draft or more; note: {NOTE}."]
    lines += table(("kind", "sets", "advisor takes a draft", "players take", "made the deck", "gap", "size a draft", "advisor's choice of it over the player's", "player's choice of it", "verdict"),
                   [(r["kind"], str(r["sets"]), f"{r['app']:.2f}", f"{r['players']:.2f}", f"{r['share']:.0%}", cell(r["gap"]), f"{r['size']:+.2f}",
                     cell(r["app took"]), cell(r["players took"]), r["verdict"]) for r in ks])
    cards = [{**c, "set": s} for s, r in res.items() for c in r["cards"]]
    for c in cards:
        c["at stake"] = (c["app"] if c["gap"] < 0 else max(0.0, c["players"] - c["app"])) * (c["share"] or 0) * c["gap"]
    sure = sorted((c for c in cards if abs(c["gap"]) >= 4 * c["se"]), key=lambda c: -abs(c["at stake"]))[:40]
    lines += ["", f"## Cards (4 SEs or more from their GIH WR, biggest first; {len(cards)} read)"]
    lines += table(("set", "card", "GIH WR", "value", "gap", "advisor takes a draft", "players take", "made the deck"),
                   [(c["set"], c["card"], f"{c['gihwr']:.1f}", f"{c['value']:+.2f}", cell([c["gap"], c["se"]]), f"{c['app']:.2f}", f"{c['players']:.2f}", f"{c['share'] or 0:.0%}") for c in sure])
    lines += ["", "## Lands taken a draft (picks 1 to 9)"]
    lines += table(("set", "version", "advisor", "players", "biggest differences"),
                   [(s, v, f"{x['app']:.2f}", f"{x['players']:.2f}", "; ".join(f"{c} {t:.2f} / {p:.2f}" for c, t, p in x["top"][:3])) for s, r in res.items() for v, x in r["lands"].items()])
    lines += ["", "## By set"]
    lines += table(("set", "games", "strong drafts", "cards read", "agree", "advisor less player a draft", APP_ONLY + ", gap", PLAYERS_ONLY + ", gap"),
                   [(s, f"{r['games']:,}", str(r["drafts"]), str(r["read_cards"]), f"{r['agree']:.0%}", cell(r["all picks"]),
                     *(cell(r["groups"][k]["gap"]) if "gap" in r["groups"].get(k, {}) else "-" for k in (APP_ONLY, PLAYERS_ONLY))) for s, r in res.items()])
    return lines, {"ok": True, "total": total, "kinds": ks, "cards": sure, "sets": {s: {k: v for k, v in r.items() if k != "cards"} for s, r in res.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    a = ap.parse_args(argv)
    res = {}
    for path in glob.glob(os.path.join(a.folder, "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        res[r["set"]] = r
    lines, out = report(res, a.sets)
    print("\n".join(lines))
    os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
