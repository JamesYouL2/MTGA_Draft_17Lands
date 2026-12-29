"""What leaving the colors too easily costs, points a draft: leaves x what staying was worth at that gap. python pack1_size.py DIR

The worth comes from the other 18 sets. A rough size: picks aren't independent, and it is what players' choices were worth."""
import sys

import numpy as np

from pool import read

BINS = ["-1 to 1", "1 to 3", "3 to 5", "5 to 8"]
a, r = read(sys.argv[1], ""), read(sys.argv[1], ".robot")
for stages in (["P1 2-3", "P1 4-6", "P1 7-10"], ["P2 1-4", "P2 5-9"], ["P3 1-4", "P3 5-9"]):
    for who in ("player", "advisor"):
        cost, n = [], []
        for s in a:
            c = m = 0
            for st in stages:
                for b in BINS:
                    k = f"{st}: staying in when the outsider is {b} better, win"
                    v = np.mean([np.mean([h[0] for h in a[o][k] if h]) for o in a if o != s and k in a[o]])
                    x = r[s].get(f"{st}: {who} leaves a draft, outsider {b} better", 0)
                    c += x * v
                    m += x
            cost.append(c), n.append(m)
        print(stages[0][:2], who, "leaves %.2f a draft, costing %.2f (%.2f)" % (np.mean(n), np.mean(cost), np.std(cost, ddof=1) / len(cost) ** 0.5))
