"""Pooled over sets. python pool.py OUT_DIR"""
import glob, json, os, sys
import numpy as np
D = sys.argv[1]
def m(x):
    x = np.array(x, float); own = (x[:, 1] ** 2).sum() ** .5 / len(x); se = max(own, x[:, 0].std(ddof=1) / len(x) ** .5); return x[:, 0].mean(), se, int((x[:, 0] > 0).sum())
T = {}
for head in ("strong", "fix"):
    R = {os.path.basename(p)[len(head) + 1:-5]: json.load(open(p)) for p in sorted(glob.glob(f"{D}/{head}-*.json"))}
    for r in R.values(): r["spells + lands"] = [r["spells"][0] + r["lands"][0], (r["spells"][1] ** 2 + r["lands"][1] ** 2) ** .5]
    T[head] = R; print(f"\n**{head} less base**, {len(R)} sets, {sum(r['n'] for r in R.values()):,} drafts, {np.mean([r['differ'] for r in R.values()]):.0%} of decks differ, {np.mean([r['nonbasics'] for r in R.values()]):+.2f} nonbasic lands\n\n| | points (SE) | sets above 0 |\n|---|---|---|")
    for k in ("spells", "lands", "spells + lands", "facts", "facts*", "names", "names*"): a, s, n = m([r[k] for r in R.values()]); print(f"| {k} | {a:+.3f} ({s:.3f}) | {n} |")
print("\n**strong plus fix less base (the PR as it is now)**\n\n| | points (SE) | sets above 0 |\n|---|---|---|")
for k in ("spells", "lands", "spells + lands", "facts", "facts*", "names", "names*"):
    x = [[T["strong"][s][k][0] + T["fix"][s][k][0], np.hypot(T["strong"][s][k][1], T["fix"][s][k][1])] for s in T["strong"]]; a, s, n = m(x); print(f"| {k} | {a:+.3f} ({s:.3f}) | {n} |")
print("\n| set | spells + lands | facts | names | fix: spells + lands |\n|---|---|---|---|---|")
for s, r in T["strong"].items(): print(f"| {s} | " + " | ".join(f"{q[0]:+.2f} ({q[1]:.2f})" for q in (r["spells + lands"], r["facts"], r["names"], T["fix"][s]["spells + lands"])) + " |")
