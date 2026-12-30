"""The verdict (PROTOCOL.md).

    python combined_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-one-rating"))
import one_report  # noqa: E402

pair_report, base, BY, above = one_report.pair_report, one_report.base, one_report.BY, one_report.above
WEDGE, HARM, WORTH_IT = one_report.WEDGE, one_report.HARM, 0.10
STEPS = (("fit", "shipped"), ("fit-kinds", "fit"), ("fit-kinds-gaps", "fit-kinds"))


def step(readings, least=0.0):
    """Is what a step adds real, and at least this much, on both graders?"""
    return above(readings) and all(m >= least for m, _ in readings)


def trios(all_sets, wedge):
    return above(all_sets, -HARM) and (above(all_sets) or above(wedge))


def report(res, sets, drafts):
    lines, out = pair_report.TABLES(res, sets, drafts)
    lines[0] = "# Fit, color and rarity, and the drawn gap in one rating"
    if out["r0"]:
        wedge = {s: r for s, r in out["sets"].items() if s in WEDGE}
        read = lambda a, b, of=out["sets"]: [base.over(of, "readings", g, f"{a} - {b}") for g in BY]  # noqa: E731
        got = {"fit": step(read("fit", "shipped")), "color and rarity": step(read("fit-kinds", "fit")),
               "gaps": step(read("fit-kinds-gaps", "fit-kinds"), WORTH_IT),
               "fit from three-color decks": trios(read("fit-trios", "fit"), read("fit-trios", "fit", wedge) if wedge else [[0.0, 1.0]] * 2)}
        out["verdict"] = got
        at = lines.index("", 3)
        lines[at:at] = [""] + [f"**{k}: {'YES' if v else 'NO'}** (on {' and '.join(BY)})" for k, v in got.items()]
        lines += ["", f"The three-color sets ({', '.join(wedge)}):", "", "| arms | luck | names | facts |", "|---|---|---|---|"]
        for p in out["pooled"]:
            lines.append(f"| {p} | " + " | ".join(base.cell(base.over(wedge, "readings", g, p)) for g in ("luck", "names", "facts")) + " |") if wedge else None
    return lines, out


base.FACTS = base.FACTS + ("drawn_gap", "opening_gap")
base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
