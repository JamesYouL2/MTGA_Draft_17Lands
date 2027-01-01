"""The verdicts (PROTOCOL.md).

    python picks_report.py read/ --sets BLB ... TMT --drafts 1000 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("splash_drafts_report", os.path.join(HERE, "..", "2027-01-01-splash-drafts", "drafts_report.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
base, TABLES = P.base, P.TABLES
BY, Z, HARM, THREE = ("luck", "names"), 1.96, 0.10, ("KTK", "SNC", "TDM")
STEPS = (("builds", "shipped"), ("modeled", "builds"), ("cheap", "modeled"))


def own(cells):
    """[mean, SE] of a few chosen sets, by their own SEs: three sets say little of how much sets differ."""
    return [sum(m for m, _ in cells) / len(cells), sum(s * s for _, s in cells) ** 0.5 / len(cells)]


def harmless(cells):
    """cells: [points, SE] by luck and by names."""
    return all(m - Z * s > -HARM for m, s in cells)


def verdict(three, facts, rest):
    """three, rest: [points, SE] by luck and by names, in the three-color sets and in the others. facts: of the three-color sets."""
    if all(m - Z * s > 0 for m, s in three) and facts[0] + Z * facts[1] > 0:
        return "PASSES" if harmless(rest) else "GAINS, BUT MAY HARM OTHER SETS"
    if any(m + Z * s < 0 for m, s in (*three, *rest)):
        return "HURTS"
    return "NO HARM, NO GAIN SHOWN" if harmless(three) and harmless(rest) else "NOT SETTLED"


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# Three-color decks for the advisor, in simulated drafts"
    if not out["r0"]:
        return lines, out
    at = lambda some, g, p: [res[s]["readings"][g][p] for s in some]  # noqa: E731
    three, rest = [s for s in sets if s in THREE], [s for s in sets if s not in THREE]
    groups = {"KTK, SNC and TDM": (three, own), f"the other {len(rest)} sets": (rest, base.pooled)}
    out["verdict"], extra = {}, []
    everywhere = [base.pooled(at(sets, g, "builds - shipped")) for g in BY]
    out["verdict"]["builds"] = "NO HARM" if harmless(everywhere) else "HURTS" if any(m + Z * s < 0 for m, s in everywhere) else "NOT SETTLED"
    for a, b in STEPS[1:]:
        p = f"{a} - {b}"
        out["verdict"][a] = verdict([own(at(three, g, p)) for g in BY], own(at(three, "facts", p)), [base.pooled(at(rest, g, p)) for g in BY])
    for a, b in STEPS:
        extra += ["", f"**{a}, less {b}: {out['verdict'][a]}**"]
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
    extra += ["", "How likely a card was said to be castable in the final deck of a player's draft, by a fit on the other sets, and how often it was:", "",
              "| sets | " + " | ".join(f"said {i * 20} to {i * 20 + 20}%" for i in range(5)) + " |", "|---|" + "---|" * 5]
    for name, (some, _) in groups.items():
        bins = [[sum(res[s]["lanes"]["tried"]["bins"][i][j] for s in some) for j in range(3)] for i in range(5)]
        extra.append(f"| {name} | " + " | ".join(f"{x / n:.0%}, was {y / n:.0%}" if n else "" for x, y, n in bins) + " |")
    i = lines.index("", 3)
    lines[i:i] = extra
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
