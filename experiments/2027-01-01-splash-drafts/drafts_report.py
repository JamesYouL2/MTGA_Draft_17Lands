"""The verdict (PROTOCOL.md).

    python drafts_report.py read/ --sets BLB ... TMT --drafts 1000 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_report as base  # noqa: E402

BY, Z, HARM = ("luck", "names"), 1.96, 0.10
PAIR = "everywhere - shipped"
TABLES, CHECKS = base.report, base.checks
base.DECIDE = {}


def verdict(readings):
    """readings: [points, SE] by luck and by names."""
    if all(m - Z * se > -HARM for m, se in readings):
        return "NO HARM"
    return "HURTS" if any(m + Z * se < 0 for m, se in readings) else "NOT SETTLED"


def checks(res, sets, drafts):
    out = CHECKS(res, sets, drafts)
    if len(out) > 1:
        half = [r["prices"][h] for r in res.values() for h in ("1", "2")]
        gone, seen = [x["mulligans"][1] for x in half], [x["costs"]["seen"] for x in half]
        out.append(("a mulligan costs 5 to 25 points", all(-25 < x < -5 for x in gone), f"{min(gone):+.0f} to {max(gone):+.0f}"))
        out.append(("a stranded spell costs something in every half", max(seen) < 0, f"{min(seen):+.1f} to {max(seen):+.1f}"))
    return out


base.checks = checks


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# The lower splash charges, in simulated drafts"
    if not out["r0"]:
        return lines, out
    got = [base.over(out["sets"], "readings", g, PAIR) for g in BY]
    out["verdict"] = {"everywhere": verdict(got)}
    at = lines.index("", 3)
    extra = ["", f"**The lower charges: {out['verdict']['everywhere']}** (luck {base.cell(got[0])}, names {base.cell(got[1])})", "",
             "Decks by spells outside the top two colors:", "", "| arm | none | 1 to 3 | 4 or more |", "|---|---|---|---|"]
    for arm in res[sets[0]]["off"]:
        n, k, m = (sum(r["off"][arm][x] for r in out["sets"].values()) for x in ("decks", "splash", "more"))
        extra.append(f"| {arm} | {(n - k - m) / n:.1%} | {k / n:.1%} | {m / n:.1%} |")
    lines[at:at] = extra
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
