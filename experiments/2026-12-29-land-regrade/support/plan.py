"""How much is left in drafting for GIH WR? python plan.py SET FIRST N OUT
Arms, on the same packs: shipped (from run 52583737717), human (the player's own pool), plan-late and plan-now (draft for the
best 23 spells of two colors by GIH WR, future packs drawn from other drafts), know-all (the same, but knows this draft's packs)."""
import glob, gzip, json, os, sys, time
from collections import Counter
W = os.path.expanduser("~/.cache/standout/wt"); DL = os.path.expanduser("~/.cache/standout/dl")
sys.path[:0] = [W, W + "/Tools/Experiments"]
import numpy as np
import lab, simulate
from src.card_utils import overall_win_rate
PAIRS = [set(a + b) for i, a in enumerate("WUBRG") for b in "WUBRG"[i + 1:]]
K, NONE = 150, -12.0

class Values:
    def __init__(self, app):
        self.app, self.v, self.on = app, {}, {}
        self.mean = app.metrics.get_metrics("All Decks", "gihwr")[0]
    def __call__(self, names):
        for n in names:
            if n not in self.v:
                c = self.app.cards([n]); c = c[0] if c else None
                r = overall_win_rate(c) if c else 0
                spell = bool(c) and "Land" not in c["types"] and r
                self.v[n] = r - self.mean if spell else NONE
                self.on[n] = np.array([spell and set(c["colors"] or []) <= p for p in PAIRS], bool)
        v = np.array([self.v[n] for n in names]); on = np.array([self.on[n] for n in names])
        return np.where(on, v[:, None], NONE)          # (cards, lanes)

def future(V, d):
    """(45 slots, lanes): the best card each pack gives a lane, a card seen twice counted once."""
    packs = {(p - 1, k - 1): n for p, k, _, n, _ in d["picks"]}
    out = np.full((3, 15, 10), NONE)
    for (p, k), names in packs.items():
        x = V(names)
        back = packs.get((p, k + 8))
        if back:
            y = V(back); best = y.argmax(0)
            for l in range(10):
                if back[best[l]] in names: x[names.index(back[best[l]]), l] = NONE
        out[p, k] = x.max(0)
    return out.reshape(45, 10)

def planner(V, draws, late, own=None):
    def advise(app, pack, pool, pack_no, pick_no):
        t = (pack_no - 1) * 15 + pick_no - 1
        names = [c["name"] for c in pack]
        v = V(names)
        have = V([c["name"] for c in pool]) if pool else np.zeros((0, 10))
        f = draws[:, t + 1:]                             # (draws, slots, lanes)
        def total(f):
            a = np.concatenate([f, np.broadcast_to(have, (len(f), *have.shape)), np.full((len(f), 23, 10), NONE)], 1)
            top = -np.partition(-a, 22, 1)[:, :23]
            return top.sum(1), top.min(1)
        if own is not None and pick_no + 8 <= 15 and (pack_no, pick_no + 8) in own:
            back, s = own[pack_no, pick_no + 8], []
            for i, n in enumerate(names):
                g = f.copy(); left = list(back)
                if n in left: left.remove(n)
                g[0, 7] = V(left).max(0) if left else NONE
                S, low = total(g); s.append(S + np.maximum(0, v[i] - low))
            s = np.array(s)
        else:
            S, low = total(f)
            s = S[None] + np.maximum(0, v[:, None] - low[None])   # (cards, draws, lanes)
        s = s.max(2).mean(1) if late else s.mean(1).max(1)
        return dict(zip(names, (s + 1e-4 * v.max(1)).tolist()))
    return advise

def main(s, first, n, out):
    first, n = int(first), int(n)
    P = f"{DL}/prep-{s}/{s}"
    R = [f"{P}/ratings_{x}.json.gz" for x in "ab"]
    apps = {h: lab.App(p) for h, p in zip((1, 2), R)}
    ship = {}
    for p in glob.glob(f"{DL}/graded-{s}-*/*.json.gz"):
        ship.update({u: a["shipped"] for u, a in lab.read(p)["units"].items()})
    drafts = [d for d in lab.read(f"{P}/drafts.json.gz") if d["id"] in ship]
    V = {h: Values(a) for h, a in apps.items()}
    rng = np.random.default_rng(5)
    others = [drafts[i] for i in rng.permutation(np.arange(300, len(drafts)))[:K]]   # never the drafts drafted here
    draws = {h: np.array([future(V[h], d) for d in others]) for h in (1, 2)}
    units, left, c, t0, tb = {}, Counter(), Counter(), time.time(), 0
    for d in drafts[first:first + n]:
        h = lab.half(d["id"]); app, v = apps[h], V[h]
        full = lambda n: app.full_names.get(n, n)  # noqa: E731
        own = {(p, k): [full(n) for n in m] for p, k, _, m, _ in d["picks"]}
        me = future(v, d)[None]
        u = {"shipped": {k: ship[d["id"]][k] for k in ("cards", "pool")}}
        for arm, call in (("plan-late", planner(v, draws[h], True)), ("plan-now", planner(v, draws[h], False)),
                          ("know-all", planner(v, me, True, own)), ("human", None)):
            lab.forget(app)
            if call is None:
                pool = app.cards([x[2] for x in d["picks"]])
            else:
                pool = simulate.draft_pool(lab.Drafter(app, lab.ex.Variant(call=call)), d, c)
            if not pool: break
            named = lab.named(pool); t = time.time(); lab.forget(app); deck = app.build(pool); tb += time.time() - t
            if not deck: break
            u[arm] = {"cards": lab.named(deck), "pool": named}
        if len(u) == 5: units[d["id"]] = u
        else: left["no pool or deck"] += 1
    lab.write(out, {"set": s, "sampled": n, "left_out": dict(left), "ratings": lab.rating_hashes(R), "order": lab.HALVES, "simulation": dict(c), "unmatched": {}, "units": units})
    print(s, len(units), dict(left), f"{time.time() - t0:.0f}s, decks {tb:.0f}s", flush=True)
if __name__ == "__main__": main(*sys.argv[1:])
