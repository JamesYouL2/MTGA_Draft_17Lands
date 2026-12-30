"""The verdict (PROTOCOL.md).

    python one_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
import pair_report  # noqa: E402

base, BY, Z = pair_report.base, pair_report.BY, pair_report.Z
ARMS = ("deck-score", "one-rating", "one-rating-trios")
WEDGE = ("KTK", "SNC", "TDM")
HARM = 0.10
GOOD = ("WORKS", "REAL BUT SMALL")


def above(readings, bar=0.0):
    return all(m - Z * se > bar for m, se in readings)


def choice(verdicts, one_less_deck, trios_less_one, trios_less_one_wedge):
    """The arm to offer, or None. Each reading is [mean, SE] on the two graders that decide."""
    pick = "one-rating" if verdicts["one-rating"] in GOOD and above(one_less_deck, -HARM) else "deck-score" if verdicts["deck-score"] in GOOD else None
    if pick == "one-rating" and verdicts["one-rating-trios"] in GOOD and above(trios_less_one, -HARM) and (
            above(trios_less_one) or above(trios_less_one_wedge)):
        return "one-rating-trios"
    return pick


def report(res, sets, drafts):
    lines, out = pair_report.TABLES(res, sets, drafts)
    lines[0] = "# One card rating in every step"
    if out["r0"]:
        wedge = {s: r for s, r in out["sets"].items() if s in WEDGE}
        read = lambda pair, of=out["sets"]: [base.over(of, "readings", g, pair) for g in BY]  # noqa: E731
        got = {a: pair_report.verdict(read(f"{a} - shipped")) for a in ARMS}
        trios = "one-rating-trios - one-rating"
        three = read(trios, wedge) if wedge else [[0.0, 1.0]] * 2
        offer = choice(got, read("one-rating - deck-score"), read(trios), three)
        out["verdict"], out["offer"] = got, offer
        at = lines.index("", 3)
        lines[at:at] = [""] + [f"**{k}: {v}**" for k, v in got.items()] + [f"**To offer: {offer or 'none of them'}** (on {' and '.join(BY)})"]
        lines += ["", f"The three-color sets ({', '.join(wedge)}):", "", "| arms | luck | names | facts |", "|---|---|---|---|"]
        for p in out["pooled"]:
            lines.append(f"| {p} | " + " | ".join(base.cell(base.over(wedge, "readings", g, p)) for g in ("luck", "names", "facts")) + " |") if wedge else None
        lines += ["", "| arms | points of pair fit a deck gains | of trio fit | worth by luck |", "|---|---|---|---|"]
        for p in out["pooled"]:
            cells = [[r["fit share"].get(p, {}).get(k, 0.0) for r in out["sets"].values()] for k in ("pair_fit", "trio_fit", "worth")]
            lines.append(f"| {p} | " + " | ".join(f"{sum(c) / len(c):+.2f}" for c in cells) + " |")
        for k, what in (("fit slope", "pair"), ("trio slope", "trio")):
            lines += ["", f"What a point of {what} fit is worth a copy, by itself: "
                      + ", ".join(f"{s} {sum(b for b, _ in r[k]) / 2:+.2f} ({sum(e * e for _, e in r[k]) ** 0.5 / 2:.2f})" for s, r in out["sets"].items())]
    return lines, out


base.FACTS = base.FACTS + ("trio_fit",)
base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
