"""The verdicts (PROTOCOL.md).

    python value_report.py read/ --sets BLB ... TMT --drafts 2000 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import importlib.util
import os
import sys

_spec = importlib.util.spec_from_file_location("three_color_picks_report", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2027-01-01-three-color-picks", "picks_report.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
base, TABLES, BY, THREE, own, harmless, verdict = P.base, P.TABLES, P.BY, P.THREE, P.own, P.harmless, P.verdict
JUDGED = ("priced - builds", "priced - shipped")


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# A third color at its fitted price, in simulated drafts"
    if not out["r0"]:
        return lines, out
    at = lambda some, g, p: [res[s]["readings"][g][p] for s in some]  # noqa: E731
    three, rest = [s for s in sets if s in THREE], [s for s in sets if s not in THREE]
    groups = {"KTK, SNC and TDM": (three, own), f"the other {len(rest)} sets": (rest, base.pooled), f"all {len(sets)} sets": (sets, base.pooled)}
    out["verdict"] = {p: verdict([own(at(three, g, p)) for g in BY], own(at(three, "facts", p)), [base.pooled(at(rest, g, p)) for g in BY]) for p in JUDGED}
    extra = [x for p in JUDGED for x in ("", f"**{p.replace(' - ', ', less ')}: {out['verdict'][p]}**")]
    extra += ["", "| arms | sets | drafts that differ | luck | names | facts |", "|---|---|---|---|---|---|"]
    for p in res[sets[0]]["readings"]["luck"]:
        for name, (some, mean) in groups.items():
            differ = sum(res[s]["differ"][p] for s in some) / len(some)
            extra.append(f"| {p} | {name} | {differ:.0%} | " + " | ".join(base.cell(mean(at(some, g, p))) for g in (*BY, "facts")) + " |")
    extra += ["", "Decks by spells outside the top two colors:", "", "| decks | sets | none | 1 to 3 | 4 or more |", "|---|---|---|---|---|"]
    for arm in res[sets[0]]["off"]:
        for name, (some, _) in groups.items():
            n, k, m = (sum(res[s]["off"][arm][x] / res[s]["off"][arm]["decks"] for s in some) / len(some) for x in ("decks", "splash", "more"))
            extra.append(f"| {arm} | {name} | {1 - k - m:.1%} | {k:.1%} | {m:.1%} |")
    i = lines.index("", 3)
    lines[i:i] = extra
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
