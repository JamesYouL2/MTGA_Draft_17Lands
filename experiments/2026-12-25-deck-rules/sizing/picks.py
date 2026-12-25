"""The advisor's top card at a few mid-draft picks, for one head and set. No judging."""
import gzip, json, os, sys
src, prep, code, n, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, os.path.join(os.environ["TOOLS"], "Tools", "AdvisorReplay")); sys.path.insert(0, src)
import replay
app = replay.App(f"{prep}/{code}/{code}/ratings_a.json.gz")
drafts = json.load(gzip.open(f"{prep}/{code}/{code}/drafts.json.gz", "rt"))[:n]
got = []
for d in drafts:
    pool = []
    for i, (pk, no, taken, pack, _) in enumerate(d["picks"]):
        if i in (8, 17, 24, 31):
            s = app.advise(app.cards(pack), app.cards(pool), pk, no)
            got.append(max(s, key=s.get) if s else None)
        pool.append(taken)
json.dump(got, open(out, "w"))
