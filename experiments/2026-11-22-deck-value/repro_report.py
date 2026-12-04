"""Reproduction check for wiring/REPRO.md.

    python repro_report.py RESULTS OLD

RESULTS and OLD hold p3_decomp.py's results per set (this run, run 46734820138).
Prints, per head, how many drafts graded in both runs got the same half-B grade
and deck win, and lists up to ten that differ.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from p3_report import load  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results")
    ap.add_argument("old")
    args = ap.parse_args(argv)
    new, _ = load(args.results)
    old, _ = load(args.old)
    print("## Reproduction of run 46734820138\n")
    print("| head | same | graded in both |\n|---|---:|---:|")
    diffs = []
    for head in ("main", "wiring", "gihwr-only"):
        same = total = 0
        for code, lab in sorted(new.items()):
            for i, d in lab.get(head, {}).items():
                o = old.get(code, {}).get(head, {}).get(i)
                if not (o and o.get("sim") and d.get("sim")):
                    continue
                total += 1
                a = ((d["sim"].get("parts") or {}).get("judge_win"), d["sim"]["win"])
                b = ((o["sim"].get("parts") or {}).get("judge_win"), o["sim"]["win"])
                if a == b:
                    same += 1
                else:
                    diffs.append((head, code, i, b, a))
        print(f"| {head} | {same} | {total} |")
    if diffs:
        print("\nFirst differences (head, set, draft, old, new):\n")
        for row in diffs[:10]:
            print(f"- {row}")
    print("\nVerdict:", "reproduces" if not diffs else f"{len(diffs)} drafts differ")


if __name__ == "__main__":
    main()
