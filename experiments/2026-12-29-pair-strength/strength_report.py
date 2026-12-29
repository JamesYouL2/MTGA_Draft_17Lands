"""The verdict (PROTOCOL.md).

    python strength_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
import pair_report  # noqa: E402

base, BY, GAIN = pair_report.base, pair_report.BY, pair_report.GAIN
MAIN, OTHERS = "fit-55", ("fit-35", "fit-75")
Z, Z_OTHERS = 1.96, 2.39  # 2.39: 95% over three arms
GOOD = ("WORKS", "REAL BUT SMALL")


def verdict(readings, z):
    """From an arm's [mean, SE] less shipped on the two graders that decide."""
    if all(m - z * se > 0 for m, se in readings):
        return "WORKS" if all(m >= GAIN for m, _ in readings) else "REAL BUT SMALL"
    if any(m + z * se < GAIN for m, se in readings):
        return "DROP IT"
    return "NOT SETTLED"


def choice(verdicts, less_main):
    """The strength to offer, or None. less_main: {other: its readings less fit-55}."""
    if verdicts[MAIN] in GOOD:
        better = [a for a in OTHERS if verdicts[a] in GOOD and all(m - Z_OTHERS * se > 0 for m, se in less_main[a])]
        return better[0] if len(better) == 1 else MAIN
    good = [a for a in OTHERS if verdicts[a] in GOOD]
    return max(good, key=lambda a: min(m for m, _ in less_main[a])) if good else None


def report(res, sets, drafts):
    lines, out = pair_report.TABLES(res, sets, drafts)
    lines[0] = "# How strongly the deck score should count a card's fit to the color pair"
    if out["r0"]:
        read = lambda pair: [base.over(out["sets"], "readings", g, pair) for g in BY]  # noqa: E731
        got = {a: verdict(read(f"{a} - shipped"), Z if a == MAIN else Z_OTHERS) for a in (MAIN, *OTHERS)}
        offer = choice(got, {a: read(f"{a} - {MAIN}") for a in OTHERS})
        out["verdict"], out["offer"] = got, offer
        at = lines.index("", 3)
        lines[at:at] = [""] + [f"**{k}: {v}**" for k, v in got.items()] + [f"**To offer: {offer or 'none of them'}** (on {' and '.join(BY)})"]
        lines += ["", "| arms | points of fit a deck gains | worth by luck |", "|---|---|---|"]
        for p in out["pooled"]:
            cells = [[r["fit share"].get(p, {}).get(k, 0.0) for r in out["sets"].values()] for k in ("points of fit", "fit")]
            lines.append(f"| {p} | " + " | ".join(f"{sum(c) / len(c):+.2f}" for c in cells) + " |")
        lines += ["", "What a point of fit is worth a copy, by set: "
                  + ", ".join(f"{s} {sum(b for b, _ in r['fit slope']) / 2:+.2f}" for s, r in out["sets"].items())]
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
