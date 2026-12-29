"""Two saved heads' decks on results the advisor didn't see. python regrade.py SET SIM_DIR HEAD BASE OUT
Reads the graders fit by headroom's fit.py (facts and names, each half) and split_values.py's lands."""
import glob, json, os, pickle, sys
ROOT = os.path.expanduser("~/.cache/headroom"); HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT, HERE]
os.chdir(ROOT)
from best import *                      # noqa: E402,F403
import value as v                       # noqa: E402
sys.path.insert(0, W + "/experiments/2026-12-29-lean-and-rarity")
import lean_read                        # noqa: E402
from src.advisor.deck_builder import active_deck_colors
PRIOR = {"dual": (.177, .114, .74), "fetch": (.132, 0, 0), "one": (.279, .215, .96), "none": (.222, .251, .38)}
SD = 0.45                               # lands' spread around the prior beyond chance (land value run: 0.3 to 0.6)

def packed(cards):                      # a basic is saved with its details after the count
    t = Counter()
    for c in cards:
        n, k = (c["name"], c.get("count", 1)) if isinstance(c, dict) else c
        t[n] += k
    return dict(sorted(t.items()))

def main(s, sim, head, base, out):
    P = f"{DL}/prep-{s}/{s}"; F = pickle.load(open(f"fit/{s}.pkl", "rb"))
    apps = {h: lab.App(f"{P}/ratings_{x}.json.gz").reader for h, x in ((1, "a"), (2, "b"))}
    for a in apps.values(): a.full_names = lab.DumpNames(a.full_names); remember(a)
    raw = {h: list(json.load(gzip.open(f"{P}/ratings_{x}.json.gz"))["card_ratings"].values()) for h, x in ((1, "a"), (2, "b"))}
    M = {h: Model(F, apps[h], h) for h in (1, 2)}; lands = json.load(open(f"{HERE}/../../../values/{s}.json")); own = {}
    for h in (1, 2):
        for r in lands[str(h)]:
            m, b, u = PRIOR[r["kind"]]; pr = m + (b * (r["iwd"] - u) if r["iwd"] is not None else 0); k = SD ** 2 / (SD ** 2 + r["se"] ** 2)
            own[h, r["land"].split(" // ")[0], r["kind"]] = pr + k * (r["value"] - pr)
    decks = {}
    for a in (head, base):
        if sim.endswith("fetch"):       # lab.py's builds, and the standout run's shipped decks for "base"
            for p in glob.glob(f"{DL}/graded-{s}-*/*.gz" if a == "base" else f"{sim}/{a}-*.gz"):
                for u, d in lab.read(p)["units"].items(): decks.setdefault(u, {})[a] = d["shipped" if a == "base" else a]
            continue
        for p in glob.glob(f"{sim}/sim-{s}-*/{s}-{a}-[0-9]*.json"):
            for d in json.load(open(p))["drafts"]:
                if d.get("sim"): decks.setdefault(d["id"], {})[a] = {"cards": packed(d["sim"]["cards"])}
    units = {u: d for u, d in decks.items() if len(d) == 2}
    def land(h, cards):                 # on half h's games
        app = apps[h]; deck = app.deck(cards); spells = [c for c in deck if "Land" not in c["types"]]
        act = active_deck_colors(mana_color_demand(spells)); t = [0.0, 0.0]
        if not 1 <= len(act) <= 2: return t
        for c in deck:
            if "Land" not in c["types"] or "Basic" in c["types"] or c["name"] in v.BASIC: continue
            kind = v.kinds([c["name"]], {c["name"]: c}, "".join(act), "")[0]; q = c["deck_colors"].get("All Decks") or {}
            m, b, u = PRIOR[kind]; pr = m + (b * (float(q["iwd"]) - u) if q.get("gihwr") and q.get("iwd") is not None else 0)
            t[0] += c["count"] * own.get((h, c["name"].split(" // ")[0], kind), pr); t[1] += c["count"]
        return t
    zero, dl, dn, X, bad = None, {}, {}, {}, 0
    for u, d in list(units.items()):
        g = 3 - lab.half(u)
        if d[head]["cards"] == d[base]["cards"]: X[u] = None; dl[u] = dn[u] = 0.0; continue
        a, b = M[g].row(d[head]["cards"]), M[g].row(d[base]["cards"])
        if a is None or b is None: del units[u]; bad += 1; continue
        X[u] = [a[i] - b[i] for i in (0, 1)]; zero = X[u]; la, lb = land(g, d[head]["cards"]), land(g, d[base]["cards"]); dl[u], dn[u] = la[0] - lb[0], la[1] - lb[1]
    lean_read.PAIRS = ((head, base),); us = list(units)
    luck = lean_read.luck_reading(list(units.items()), P, raw)[0][f"{head} - {base}"]
    L = np.array([dl[u] for u in us]); res = {"n": len(us), "bad": bad, "differ": float(np.mean([X[u] is not None for u in us])),
        "spells": luck, "lands": [float(L.mean()), float(L.std(ddof=1) / len(L) ** .5)], "nonbasics": float(np.mean([dn[u] for u in us]))}
    for i, k in enumerate(("facts", "names")):
        for t in ("full", "bare"):
            Z = lambda h: np.array([X[u][i] if X[u] is not None else np.zeros_like(zero[i]) for u in us if lab.half(u) == h])  # noqa: E731
            res[k if t == "full" else k + "*"] = lean_read.set_read.reading([(Z(h), *F[k][t, 3 - h]) for h in (1, 2)]) if zero is not None else [0, 0]
    os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(res, open(out, "w")); print(s, {k: (round(x, 3) if isinstance(x, float) else [round(y, 3) for y in x] if isinstance(x, list) else x) for k, x in res.items()}, flush=True)
main(*sys.argv[1:])
