"""How often a head changes the first suggested deck, and decks' facts. No judging."""
import gzip, json, os, sys, time
src, prep, code, n, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, os.path.join(os.environ["TOOLS"], "Tools", "AdvisorReplay")); sys.path.insert(0, src)
import replay
app = replay.App(f"{prep}/{code}/{code}/ratings_a.json.gz")
drafts = json.load(gzip.open(f"{prep}/{code}/{code}/drafts.json.gz", "rt"))[:n]
rows, t = [], time.time()
for d in drafts:
    pool = app.cards([p[2] for p in d["picks"]])
    decks = app.suggest(pool)
    if not decks: rows.append(None); continue
    label, e = next(iter(decks.items()))
    cards = sorted((c["name"], c.get("count", 1)) for c in e["deck_cards"])
    spells = sum(c.get("count", 1) for c in e["deck_cards"] if "Land" not in c["types"])
    rows.append({"cards": cards, "label": label, "rating": e["rating"], "spells": spells, "colors": len(e["colors"]), "notes": e["breakdown"], "ctx": [list(e["build_context"].colors), list(e["build_context"].splash)]})
json.dump({"rows": rows, "seconds": time.time() - t}, open(out, "w"))
