"""Which of the three builder changes to port (PROTOCOL.md).

    python verdict.py --pools graded/*-pools-*.json.gz --drafts graded/*-drafts-*.json.gz --json verdict.json > verdict.md

Exit 1 if a check fails; then no reading is shown.
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", "Experiments")]
spec = importlib.util.spec_from_file_location("first_verdict", os.path.join(HERE, "..", "2026-12-25-deck-rules", "verdict.py"))
first = importlib.util.module_from_spec(spec)
spec.loader.exec_module(first)
compare, ex = first.compare, first.ex

DRAFT_LOSS = 0.05
BASE, SPLASH, SOUP, ALL, RARE = "base", "splash", "splash+soup", "splash+soup+rare", "splash+rare"


def holds(r):
    """Simulated drafts: the change may cost no more than DRAFT_LOSS."""
    return all(first.low(r[j]) > -DRAFT_LOSS for j in first.JUDGES)


def decide(pools, drafts):
    """[(change, on pools, in drafts, ported)] from {(arm, against): reading}."""
    rows = []
    splash = first.change(pools[SPLASH, BASE]) == "**change**", holds(drafts[SPLASH, BASE])
    rows.append(("splash", *splash, all(splash)))
    remove = lambda key: first.removal(pools[key]) == "**remove**"  # noqa: E731
    soup = remove((SOUP, SPLASH)), holds(drafts[SOUP, SPLASH]) and holds(drafts[SOUP, BASE])
    rows.append(("soup", *soup, all(splash) and all(soup)))
    key = (ALL, SOUP) if all(soup) else (RARE, SPLASH)
    rare = remove(key), holds(drafts[ALL, SOUP]) and holds(drafts[ALL, BASE])
    rows.append(("rare", *rare, all(splash) and all(rare)))
    return rows


PAIRS = ((SPLASH, BASE), (SOUP, SPLASH), (SOUP, BASE), (ALL, SOUP), (ALL, BASE))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pools", nargs="+", required=True)
    ap.add_argument("--drafts", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    got, fails = {}, []
    for name, paths in (("pools", args.pools), ("drafts", args.drafts)):
        got[name], bad = compare.gather([compare.read(p) for p in paths], ex.load(os.path.join(HERE, f"on_{name}.py")))
        fails += [f"{name}: {x}" for x in bad]
    print("# The three deck builder changes, one on top of the other\n")
    if not fails:
        bad = first.read(got["pools"], "best-card-out", BASE)
        fails = [f"no power on {j}" for j in first.JUDGES if not bad[j][0] < -3 * bad[j][1]]
    if fails:
        print("**A check failed: no reading.**\n\n" + "\n".join(f"- {x}" for x in fails[:40]))
        return 1
    read = {"pools": {p: first.read(got["pools"], *p) for p in (*PAIRS, (RARE, SPLASH))},
            "drafts": {p: first.read(got["drafts"], *p) for p in PAIRS}}
    print("All checks passed. Points of game win rate (SE, sets as a sample).\n")
    yes = lambda x: "yes" if x else "**no**"  # noqa: E731
    print("| change | passes on pools | holds in drafts | port |\n|---|---|---|---|")
    rows = decide(read["pools"], read["drafts"])
    for name, a, b, port in rows:
        print(f"| {name} | {yes(a)} | {yes(b)} | {'**yes**' if port else 'no'} |")
    for name, by in read.items():
        print(f"\n## On {name}\n\n" + "\n".join(first.table([(f"{a} less {b}", r, "") for (a, b), r in by.items()])))
    print("\n## By set, C, on pools; in drafts\n\n| set | " + " | ".join(f"{a} less {b}" for a, b in PAIRS) + " |\n|---|" + "---|" * len(PAIRS))
    for s in sorted(got["pools"]):
        print(f"| {s} | " + " | ".join("; ".join(f"{read[n][p]['sets']['C'][s][0]:+.3f}" for n in read) for p in PAIRS) + " |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"port": {n: p for n, _, _, p in rows}, **{n: {f"{a} less {b}": r for (a, b), r in by.items()} for n, by in read.items()}}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
