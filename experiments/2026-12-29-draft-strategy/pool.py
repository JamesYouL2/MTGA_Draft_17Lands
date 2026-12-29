"""All sets together: python pool.py DIR > readings.md

Each reading is the mean over sets, with an SE from how the sets differ. "halves" gives it for each half of the
drafts; "sets up" counts sets above zero. sure: 2.5 SEs and both halves on one side.
"""

import glob
import json
import os
import sys

import numpy as np


def read(folder, kind):
    return {os.path.basename(p)[:3]: json.load(open(p)) for p in sorted(glob.glob(f"{folder}/???{kind}.json"))}


def main(folder):
    sets = read(folder, "")
    names = []
    for s in sets.values():
        names += [k for k in s if k not in names]
    print(f"{len(sets)} sets\n\n| reading | value (SE) | halves | sets up | |\n|---|---|---|---|---|")
    for k in names:
        v = [[h[0] for h in s[k] if h] for s in sets.values() if k in s]
        m = np.array([np.mean(x) for x in v])
        se = m.std(ddof=1) / len(m) ** 0.5 if len(m) > 1 else 0
        two = [np.mean([x[i] for x in v if len(x) > i]) if any(len(x) > i for x in v) else np.nan for i in (0, 1)]
        win = "win" in k
        sure = "sure" if win and abs(m.mean()) > 2.5 * se and two[0] * two[1] > 0 else ""
        print(f"| {k} | {m.mean():+.3f} ({se:.3f}) | {two[0]:+.3f} / {two[1]:+.3f} | {(m > 0).sum()}/{len(m)} | {sure} |" if win else f"| {k} | {m.mean():.3f} ({se:.3f}) | {two[0]:.3f} / {two[1]:.3f} | | |")
    for kind in (".robot", ".agree"):
        r = read(folder, kind)
        keys = []
        for s in r.values():
            keys += [k for k in s if k not in keys]
        print(f"\n## {kind[1:]}, {len(r)} sets\n\n| | value (SE) |\n|---|---|")
        for k in keys:
            m = np.array([s[k] for s in r.values() if k in s])
            print(f"| {k} | {m.mean():.3f} ({m.std(ddof=1) / max(1, len(m)) ** 0.5:.3f}) |")


if __name__ == "__main__":
    main(sys.argv[1])
