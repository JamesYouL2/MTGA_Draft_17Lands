"""Check src/advisor/deck_value.py against the Phase 3-lite prototype (p3_heads.py).

1. Port: the helper's builds, scored the prototype's way (no splash colors,
   minus 0.229 per splash spell), give exactly the prototype's V.
2. Form: how the helper's V (today's deck score, as Suggest Deck scores a build)
   differs from the prototype's in picks: marginal top card and blend-1 top card.
3. Cost: seconds per pick for marginal_values.
"""
import gzip, json, statistics, sys, time
from collections import Counter
from unittest.mock import patch

repo, dataset, drafts_path, limit = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path[:0] = [repo, f"{repo}/Tools/AdvisorReplay", __file__.rsplit("/", 1)[0]]
import replay, p3_heads
from src.advisor import deck_value
from src.advisor.deck_scorer import calculate_holistic_score

app = p3_heads.HeadApp(dataset)
app.set_head("blend-1")
proto = app

def blend_top(main, marg):
    sd_m = statistics.pstdev(marg.values()) if len(marg) > 1 else 0.0
    mean_m = statistics.fmean(marg.values())
    sd_main = statistics.pstdev(main.values()) or 1.0
    z = {n: (marg[n] - mean_m) / sd_m if sd_m > 0 else 0.0 for n in marg}
    return max(main, key=lambda n: main[n] + sd_main * z.get(n, 0.0))

with gzip.open(drafts_path, "rt") as f:
    drafts = json.load(f)[:limit]
c = Counter(); worst = 0.0; secs = []
for d in drafts:
    pool_names = []
    for pack_no, pick_no, taken, pack_names, by_card in d["picks"]:
        pool_names = replay.in_pick_order(pool_names, by_card)
        pack, pool = app.cards(pack_names), app.cards(pool_names)
        names = list(dict.fromkeys(x["name"] for x in pack))
        if len(names) < 2:
            continue
        app.cache = {}
        pv = proto.marginal(pack, pool, names)  # V(pool + card), prototype form
        t = time.time()
        new = deck_value.marginal_values(pack, pool, app.metrics)
        secs.append(time.time() - t)
        main = replay.App.advise(app, pack, pool, pack_no, pick_no)
        c["picks"] += 1
        c["marginal top same"] += max(pv, key=pv.get) == max(new, key=new.get)
        c["blend-1 top same"] += blend_top(main, pv) == blend_top(main, new)
        c["blend-1 differs from main (proto)"] += blend_top(main, pv) != max(main, key=main.get)
        c["blend-1 differs from main (new)"] += blend_top(main, new) != max(main, key=main.get)
print(f"drafts {len(drafts)}, picks {c['picks']}")
for k in ("marginal top same", "blend-1 top same", "blend-1 differs from main (proto)", "blend-1 differs from main (new)"):
    print(f"2. {k}: {c[k]} ({c[k] / c['picks']:.1%})")
secs.sort()
print(f"3. marginal_values seconds per pick: mean {statistics.fmean(secs):.3f}, median {secs[len(secs)//2]:.3f}, p95 {secs[int(len(secs)*0.95)]:.3f}, max {secs[-1]:.3f}")
