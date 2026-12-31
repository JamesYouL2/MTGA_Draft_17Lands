"""The verdict (PROTOCOL.md).

    python combined_version_report.py read/ --sets BLB ... TMT --drafts 1000 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-30-open-questions"))
import open_report as last  # noqa: E402

base = last.base


def verdicts(read):
    """read(pair) -> [[mean, SE] by luck, [mean, SE] by names]."""
    combined, half = last.above(read("combined - shipped")), last.above(read("half - shipped"), z=last.Z_TWO)
    on_top, alone = last.removal(read("combined - half")), last.removal(read("lean - shipped"))
    if combined and on_top == "CAN GO":
        offer = "all three changes" + ("" if alone == "CAN GO" else ", the removals only together with the correction")
    elif half:
        offer = "the correction alone"
    else:
        offer = "the removals alone" if alone == "CAN GO" else "nothing"
    return {"combined": "PASSES" if combined else "NO", "recency and standout out, on top of the correction": on_top,
            "recency and standout out, without it": alone, "half the correction": "PASSES" if half else "NO", "offer": offer}


def report(res, sets, drafts):
    lines, out = last.pair_report.TABLES(res, sets, drafts)
    lines[0] = "# Half the color and rarity correction in, recency and standout out"
    if not out["r0"]:
        return lines, out
    out["verdict"] = verdicts(lambda pair: [base.over(out["sets"], "readings", g, pair) for g in last.BY])
    at = lines.index("", 3)
    lines[at:at] = [""] + [f"**{k}: {v}**" for k, v in out["verdict"].items()]
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())
