"""Does the 5x5 shortlist bind? Auto-Optimize with 5 and with all candidates, on Suggest Deck's 1st and last decks."""
import gzip, json, os, sys
src, prep, code, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, os.path.join(os.environ["TOOLS"], "Tools", "AdvisorReplay")); sys.path.insert(0, src)
from src.advisor import deck_builder as db
side = db.get_sideboard
import replay
app = replay.App(f"{prep}/{code}/{code}/ratings_a.json.gz")
drafts = json.load(gzip.open(f"{prep}/{code}/{code}/drafts.json.gz", "rt"))[:n]
key = lambda deck: sorted((c["name"], c.get("count", 1)) for c in deck)
tot = {}
for d in drafts:
    pool = app.cards([p[2] for p in d["picks"]])
    decks = list(app.suggest(pool).values())
    if not decks: continue
    for name, e in (("first", decks[0]), ("last", decks[-1])):
        sb = side(pool, e["deck_cards"]); r = []
        for k in (5, 99):
            db.OPTIMIZE_CANDIDATES = k
            cols = e["colors"]; arch = app.scorer.normalize_color_string("".join(cols[:2]))
            out = db.optimize_deck(e["deck_cards"], sb, arch, cols, app.metrics, build_context=e["build_context"])
            r.append((key(out[0]), e["build_context"].score(out[0], app.metrics)[0]))
        t = tot.setdefault(name, [0, 0, 0.0]); t[0] += 1; t[1] += r[0][0] != r[1][0]; t[2] += r[1][1] - r[0][1]
print(code, {k: f"{v[1]}/{v[0]} differ, score {v[2]/v[0]:+.3f}" for k, v in tot.items()})
