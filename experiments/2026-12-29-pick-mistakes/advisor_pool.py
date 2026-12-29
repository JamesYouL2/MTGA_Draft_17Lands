"""The advisor's and the players' picks against the grain, a draft. python advisor_pool.py ADV_DIR > reports/advisor.md"""
import glob
import json
import sys

import numpy as np

R = [json.load(open(p)) for p in sorted(glob.glob(sys.argv[1] + "/*.json"))]
keys = list(dict.fromkeys(k.split(": ", 1)[1] for r in R for k in r["count"] if ": " in k))
print(f"# Picks against the grain on the same packs and pools, {len(R)} sets, {sum(r['drafts'] for r in R):,} drafts\n\n| a draft | player | advisor |\n|---|---|---|")
for k in keys:
    v = [np.array([r["count"].get(f"{w}: {k}", 0) for r in R]) for w in ("player", "advisor")]
    print(f"| {k} | " + " | ".join(f"{x.mean():.3f} ({x.std(ddof=1) / len(x) ** 0.5:.3f})" for x in v) + " |")
