"""The best deck in a draft's packs, all known in advance: python best.py SET FIRST N
Best = highest win rate predicted by the mean of the facts and names graders fit on the draft's own half; graded on the other."""
import pickle
from plan import *
from judges import deck_facts, split, spell_colors
from src.mana_cost import mana_color_demand
import src.mana_cost as MC
SLOW, SYM, CMC = MC._colored_symbols, {}, {}
def _sym(c):                                                  # the same answers, remembered
    k = (c.get("mana_cost", ""), tuple(c.get("colors") or ()))
    if k not in SYM: SYM[k] = SLOW(c)
    return SYM[k]
MC._colored_symbols = _sym
def remember(app):
    slow = app.get_functional_cmc
    app.get_functional_cmc = lambda c: CMC[c["name"]] if c["name"] in CMC else CMC.setdefault(c["name"], slow(c))
BASIC = dict(zip("WUBRG", ("Plains", "Island", "Swamp", "Mountain", "Forest")))

class Model:
    """A set's saved graders on one rating half. points(cards) is the log-odds the graders give, facts and names."""
    def __init__(self, F, app, h, tag="full"):
        self.F, self.app, self.h, self.memo = F, app, h, {}
        self.at = {n: j for j, n in enumerate(F["card_names"])}
        self.b = {k: F[k][tag, h][0] for k in ("facts", "names")}
    def row(self, cards, pool=45):
        f = deck_facts(self.app, cards, pool)
        if f is None: return None
        f = np.array([f[n] for n in self.F["fact_names"]]); o = self.F["names"]
        c = "".join(sorted(spell_colors(self.app, split(self.app.deck(cards))[0])[:2]))
        r = np.zeros(len(self.at))
        for n, k in cards.items():
            j = self.at.get(n, self.at.get(n.split(" // ")[0]))
            if j is not None: r[j] += k
        z = lambda q: (f - q["mu"]) / q["sd"]  # noqa: E731
        q = self.F["facts"]
        return z(q), np.concatenate([z(o), [c == p for p in o["pairs"]], r[o["cols"]], r @ o["K"]])
    def points(self, cards):
        key = tuple(sorted(cards.items()))
        if key not in self.memo:
            x = self.row(cards); self.memo[key] = -99 if x is None else float((x[0] @ self.b["facts"] + x[1] @ self.b["names"]) / 2)
        return self.memo[key]

def search(model, V, app, d, starts=3):
    full = lambda n: app.full_names.get(n, n)  # noqa: E731
    views = {(p, k): [full(x) for x in m] for p, k, _, m, _ in d["picks"]}
    for (p, k), n in (simulate.forced_picks(d) or {}).items(): views[p, k] = [full(n)]
    def legal(deck, slot, n):
        p, k = slot
        first, second = (p, k) if k <= 8 else (p, k - 8), (p, k + 8) if k <= 8 else (p, k)
        mate = second if slot == first else first
        return mate == slot or deck.get(mate) != n or views.get(first, []).count(n) >= 2
    def cards(deck, lane, duals=()):
        c = Counter(deck.values()); sp = app.reader.deck(dict(c))
        need = mana_color_demand(sp); a, b = sorted(lane)
        x, y = need.get(a, 0), need.get(b, 0); land = 17 - len(duals)
        i = min(max(round(land * x / max(1e-9, x + y)), 4), land - 4)
        out = dict(c); out[BASIC[a]], out[BASIC[b]] = i, land - i
        for n in duals: out[n] = out.get(n, 0) + 1
        return dict(sorted(out.items()))
    runs = []
    for l, lane in enumerate(PAIRS):                       # start: the highest GIH WR in each pair of colors
        deck, val = {}, {}
        for slot in sorted(views, key=lambda x: -x[1]):
            v = V(views[slot])[:, l]
            for i in np.argsort(-v):
                if v[i] > NONE and legal(deck, slot, views[slot][i]): deck[slot], val[slot] = views[slot][i], v[i]; break
        keep = sorted(deck, key=lambda x: -val[x])[:23]
        if len(keep) == 23:
            deck = {x: deck[x] for x in keep}; runs.append((model.points(cards(deck, lane)), l, deck))
    runs.sort(key=lambda r: -r[0]); start, best = runs[0][0], None
    for now, l, deck in runs[:starts]:
        lane = PAIRS[l]; ok = {s: sorted({n for n, v in zip(m, V(m)[:, l]) if v > NONE}) for s, m in views.items()}
        for _ in range(40):
            f = lambda out, slot, n: model.points(cards({**{k: v for k, v in deck.items() if k != out}, slot: n}, lane))  # noqa: E731
            free = [(s, n) for s in ok if s not in deck for n in ok[s]]
            moves = []
            worst = min(deck, key=lambda s: V([deck[s]])[0, l])
            into = {(s, n): f(worst, s, n) - now for s, n in free if legal({k: v for k, v in deck.items() if k != worst}, s, n)}
            if into:
                ref = max(into, key=into.get)
                gone = {o: f(o, *ref) - into[ref] for o in deck if legal({k: v for k, v in deck.items() if k != o}, *ref)}
                top = sorted(into, key=into.get)[-6:]; low = sorted(gone, key=gone.get)[-6:]
                moves += [(o, *x) for o in low for x in top]
            moves += [(s, s, n) for s in deck for n in ok[s] if n != deck[s]]
            moves = [(f(o, s, n), o, s, n) for o, s, n in moves if legal({k: v for k, v in deck.items() if k != o}, s, n)]
            m = max(moves, default=(now,), key=lambda m: m[0])
            if m[0] <= now + 1e-9: break
            now = m[0]; deck = {**{k: v for k, v in deck.items() if k != m[1]}, m[2]: m[3]}
        duals = []
        for s in views:                                    # two-color lands from picks the deck doesn't use
            for n in sorted(set(views[s])) if s not in deck and len(duals) < 6 else ():
                c = app.cards([n])
                if c and "Land" in c[0]["types"] and set(c[0]["colors"] or []) == lane:
                    p = model.points(cards(deck, lane, duals + [n]))
                    if p > now: now = p; duals.append(n); break
        if best is None or now > best[0]: best = (now, cards(deck, lane, duals), start)
    return best

def main(s, first, n):
    first, n = int(first), int(n); P = f"{DL}/prep-{s}/{s}"
    apps = {h: lab.App(f"{P}/ratings_{x}.json.gz") for h, x in ((1, "a"), (2, "b"))}; V = {h: Values(a) for h, a in apps.items()}
    F = pickle.load(open(os.path.expanduser(f"~/.cache/headroom/fit/{s}.pkl"), "rb"))
    M = {}
    for h in (1, 2): apps[h].reader.full_names = lab.DumpNames(apps[h].reader.full_names); remember(apps[h].reader); M[h] = Model(F, apps[h].reader, h)
    g = lab.read(f"graded/{s}.json.gz"); ids = list(g["units"])[first:first + n]; by = {d["id"]: d for d in lab.read(f"{P}/drafts.json.gz")}
    out, t, gain = {}, time.time(), []
    for u in ids:
        h = lab.half(u); M[h].memo.clear(); r = search(M[h], V[h], apps[h], by[u])
        out[u] = {**g["units"][u], "best": {"cards": r[1], "pool": g["units"][u]["shipped"]["pool"]}}
        gain.append((r[0] - r[2], r[0] - M[h].points(g["units"][u]["shipped"]["cards"])))
    lab.write(f"best/{s}-{first}.json.gz", {**g, "units": out, "sampled": len(ids)})
    print(s, len(out), f"{time.time() - t:.0f}s; on its own half, points over its start and over shipped:", (25 * np.array(gain)).mean(0).round(2), flush=True)

if __name__ == "__main__": main(*sys.argv[1:])
