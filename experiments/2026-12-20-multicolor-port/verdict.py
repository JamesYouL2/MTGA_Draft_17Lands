"""The verdict from the three reports (PROTOCOL.md, Choosing).

    python verdict.py --primary primary.json --cast cast.json --guard guard.json > verdict.md

An arm passes if every part of all three rules holds. The port is the first
passing arm in arms.ARMS, which lists them in order of simplicity. Standard
library only; exits 1 if a report is missing, which means a check failed.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "Experiments"))
from arms import ARMS  # noqa: E402

PARTS = ("primary", "cast", "guard")


def verdict(reports):
    """(rows, the arm to port or None): rows are (arm, {part: passes}, passes)."""
    rows = []
    for arm in ARMS[1:]:
        by = {p: bool(reports[p][arm.name]["passes"]) for p in PARTS}
        rows.append((arm.name, by, all(by.values())))
    port = next((name for name, _, ok in rows if ok), None)
    return rows, port


def failed_parts(report, arm):
    """The rule parts an arm misses, with the sets where it misses them."""
    out = []
    for text, by in report[arm]["rules"]:
        missed = [s for s, (_, ok) in by.items() if not ok]
        if missed:
            out.append(f"{text} in {', '.join(missed)}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for p in PARTS:
        ap.add_argument(f"--{p}", required=True)
    args = ap.parse_args(argv)
    reports = {}
    for p in PARTS:
        path = getattr(args, p)
        if not os.path.exists(path):
            print(f"No {p} report ({path}): a check failed, so there is no verdict.")
            return 1
        with open(path, encoding="utf-8") as f:
            reports[p] = json.load(f)
    rows, port = verdict(reports)
    print("# Verdict\n")
    print("| arm | TDM and SNC, judges | TDM and SNC, simulator | other 17 sets | passes |")
    print("|---|---|---|---|---|")
    for name, by, ok in rows:
        print(f"| {name} | " + " | ".join("yes" if by[p] else "**no**" for p in PARTS) + f" | {'**yes**' if ok else 'no'} |")
    print()
    print(f"**Port: {port}.**" if port else "**No arm passes: the ranking stays.**")
    for name, _, ok in rows:
        if not ok:
            missed = [x for p in PARTS for x in failed_parts(reports[p], name)]
            print(f"\n- {name} misses: " + "; ".join(missed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
