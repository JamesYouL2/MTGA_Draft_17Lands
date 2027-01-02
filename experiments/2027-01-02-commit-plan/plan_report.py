"""The verdicts (PROTOCOL.md).

    python plan_report.py read/ --sets BLB ... TMT --drafts 2000 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import importlib.util
import os
import sys

_spec = importlib.util.spec_from_file_location("third_color_value_report", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2027-01-01-third-color-value", "value_report.py"))
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
base, BY, THREE, own, HARM = V.base, V.BY, V.THREE, V.own, V.P.HARM
JUDGED = {"x0.4 - shipped": 2.24, "x0.5 - shipped": 2.24, "settled - builds": 1.96, "settled - shipped": 1.96}   # two multipliers are tried: 97.5%
V.JUDGED = ()
TABLES = V.report


def verdict(z, everywhere, facts, groups):
    """everywhere: [points, SE] over all sets by luck and by names, facts: the same by facts, groups: by luck and names in each group of sets."""
    low, high = (lambda c: c[0] - z * c[1]), (lambda c: c[0] + z * c[1])
    safe = all(low(c) > -HARM for g in groups for c in g)
    if all(low(c) > 0 for c in everywhere) and high(facts) > 0:
        return "PASSES" if safe else "GAINS, BUT MAY HARM A GROUP OF SETS"
    if any(high(c) < 0 for c in (*everywhere, *(c for g in groups for c in g))):
        return "HURTS"
    return "NO HARM, NO GAIN SHOWN" if safe else "NOT SETTLED"


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# A higher off-color multiplier, and a plan for the deck ahead, in simulated drafts"
    if not out["r0"]:
        return lines, out
    at = lambda some, g, p: [res[s]["readings"][g][p] for s in some]  # noqa: E731
    three, rest = [s for s in sets if s in THREE], [s for s in sets if s not in THREE]
    out["verdict"] = {p: verdict(z, [base.pooled(at(sets, g, p)) for g in BY], base.pooled(at(sets, "facts", p)),
                                 [[own(at(three, g, p)) for g in BY], [base.pooled(at(rest, g, p)) for g in BY]]) for p, z in JUDGED.items()}
    i = lines.index("", 3)
    lines[i:i] = [x for p in JUDGED for x in ("", f"**{p.replace(' - ', ', less ')}: {out['verdict'][p]}**")]
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
