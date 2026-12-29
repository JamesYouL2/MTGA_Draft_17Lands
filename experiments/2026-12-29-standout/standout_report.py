"""The verdict (PROTOCOL.md).

    python standout_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_report as base  # noqa: E402

HARM, Z = 0.15, base.Z
TABLES = base.report


def removal(readings):
    """From no-bonus less shipped on the three graders, [mean, SE] each."""
    if all(m - Z * se > -HARM for m, se in readings):
        return "REMOVE IT"
    if sum(m + Z * se < 0 for m, se in readings) >= 2:
        return "KEEP IT"
    return "NOT SETTLED, SO KEEP IT"


def report(res, sets, drafts):
    lines, out = TABLES(res, sets, drafts)
    lines[0] = "# The bonus for standing out in the pack"
    if out["r0"]:
        read = lambda pair: [base.over(out["sets"], "readings", g, pair) for g in base.ALL]  # noqa: E731
        out["verdict"] = {"the bonus": removal(read("no-bonus - shipped")), "doubling it": base.verdict(read("double-bonus - shipped"))}
        at = lines.index("", 3)
        lines[at:at] = [""] + [f"**{k}: {v}**" for k, v in out["verdict"].items()]
    return lines, out


base.DECIDE = {}
base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
