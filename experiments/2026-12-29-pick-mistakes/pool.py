"""The sets' readings together. python pool.py OUT_DIR > reports/readings.md

SURE: both halves agree in sign and the mean is over 2.5 SEs, SEs over the sets."""
import glob
import json
import sys

import numpy as np

R = {p.split("/")[-1][:-5]: json.load(open(p))["read"] for p in sorted(glob.glob(sys.argv[1] + "/*.json"))}
names = list(dict.fromkeys(k for r in R.values() for k in r))
print(f"# Picks against the grain, {len(R)} sets\n\n| reading | mean (SE) | halves | sets above 0 | |\n|---|---|---|---|---|")
for k in names:
    x = np.array([[v[0] for v in r[k]] for r in R.values() if k in r and None not in r[k]])
    if len(x) < 8:
        continue
    m = x.mean(1)
    se = m.std(ddof=1) / len(m) ** 0.5
    if k.endswith(("win", "placebo")):
        sure = "sure" if (np.sign(x.mean(0)) == np.sign(m.mean())).all() and abs(m.mean()) > 2.5 * se else ""
        print(f"| {k} | {m.mean():+.3f} ({se:.3f}) | {x[:,0].mean():+.3f} / {x[:,1].mean():+.3f} | {(m>0).sum()}/{len(m)} | {sure} |")
    else:
        print(f"| {k} | {m.mean():.3f} ({se:.3f}) | {x[:,0].mean():.3f} / {x[:,1].mean():.3f} | | |")
