"""The verdict (PROTOCOL.md).

    python pair_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_report as base  # noqa: E402

BY = ("luck", "names")
GAIN, Z = base.GAIN, base.Z
TABLES, CHECKS = base.report, base.checks


def checks(res, sets, drafts):
    out = CHECKS(res, sets, drafts)
    if len(out) > 1:
        m, se = base.pooled([[sum(b for b, _ in r["fit slope"]) / 2, (sum(s * s for _, s in r["fit slope"])) ** 0.5 / 2] for r in res.values()])
        out.append(("a point of fit to the pair is worth something (luck)", m > 3 * se, f"{m:+.3f} ({se:.3f}) a copy"))
    return out


def verdict(readings):
    """From an arm's [mean, SE] less shipped on the two graders that decide."""
    if all(m - Z * se > 0 for m, se in readings):
        return "WORKS" if all(m >= GAIN for m, _ in readings) else "REAL BUT SMALL"
    if any(m + Z * se < GAIN for m, se in readings):
        return "DROP IT"
    return "NOT SETTLED"


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# Value to the deck by each card's fit to the color pair"
    if out["r0"]:
        out["verdict"] = {a: verdict([base.over(out["sets"], "readings", g, f"{a} - shipped") for g in BY])
                          for a in ("pair-picks", "pair-picks-and-deck")}
        at = lines.index("", 3)
        lines[at:at] = [""] + [f"**{k}: {v}** (on {' and '.join(BY)})" for k, v in out["verdict"].items()]
        lines += ["", "Fit to the pair: points of fit an arm's deck gains, summed over its spells, and what luck says they win.", "",
                  "| arms | points of fit | worth |", "|---|---|---|"]
        for p in out["pooled"]:
            cells = [[r["fit share"].get(p, {}).get(k, 0.0) for r in out["sets"].values()] for k in ("points of fit", "fit")]
            lines.append(f"| {p} | " + " | ".join(f"{sum(c) / len(c):+.2f}" for c in cells) + " |")
        lines += ["", "What a point of fit is worth a copy, by set: "
                  + ", ".join(f"{s} {sum(b for b, _ in r['fit slope']) / 2:+.2f}" for s, r in out["sets"].items())]
    return lines, out


base.DECIDE, base.FACTS = {}, base.FACTS + ("pair_fit",)
base.report, base.checks = report, checks

if __name__ == "__main__":
    sys.exit(base.main())
