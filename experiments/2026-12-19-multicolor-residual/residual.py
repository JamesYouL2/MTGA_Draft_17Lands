"""What ranking could still gain against the top-rated deck, by set (PROTOCOL.md).

    python residual.py set --sp sp-TDM.json.gz --prep PREP --src APP --out out/TDM.json
    python residual.py report --results out --json report.json
"""

import argparse
import glob
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("2026-12-17-same-pool", "2026-12-17-measurement", "2026-11-22-deck-value/judge2"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))

SELECTORS = ("bestC", "bestC+")
JUDGES = ("C", "C+", "D", "deck score")
FACTS = ("n_colors", "duals", "fixing_spells", "src_short", "cheap_double", "off2_pips", "q_mean", "lands")
STATS = ("cast_t2", "cast_t3", "cast_t4", "color_screw_t3", "screw_t3", "flood_t5", "mulligans", "curve_out")
TARGETS = ("TDM", "SNC")
SIZE, CAST = 0.25, 2.0


def colors(d):
    """(main, splash) color sets, as the builder made the deck."""
    cols, splash = d["built"]
    return set(cols) - set(splash), set(splash)


def switch(top, pick):
    """How pick's colors differ from top's."""
    (m0, s0), (m1, s1) = colors(top), colors(pick)
    if m0 | s0 == m1 | s1:
        return "same colors"
    if m0 | s0 < m1 | s1:
        return "main color added" if len(m1) > len(m0) else "splash added"
    return "color dropped or changed"


def one_set(args):
    sys.path.insert(0, os.path.abspath(args.src))
    import features
    from meas_features import wildcard_names
    from same_pool_report import charged
    from src.advisor.simulator import simulate_deck

    with gzip.open(args.sp, "rt", encoding="utf-8") as f:
        d = json.load(f)
    assert d["charge"] == "pool"
    halves = {}
    for h in (1, 2):
        halves[h] = features.App(os.path.join(args.prep, d["set"], f"ratings_{'ab'[h - 1]}.json.gz"))
        wildcard_names(halves[h])
    memo = {}

    def stats(half, deck):
        key = (half, json.dumps(deck["cards"], sort_keys=True))
        if key not in memo:
            cards = halves[half].deck(deck["cards"])
            s = simulate_deck(cards, iterations=10000) if cards else None
            memo[key] = [float(s[k]) for k in STATS] if s else None
        return memo[key]

    pools, charged_n = [], 0
    for r in d["records"]:
        if r["kind"] != "main":
            continue
        n = sum(r["pool"].values())
        charged_n += sum(charged(x, n, "pool") for x in r["decks"] if not x.get("human") and x["facts"])
        top = r["decks"][r["roles"]["top"]]
        row = {"n": n, "pick": {}}
        for s in SELECTORS:
            pick = r["decks"][r["roles"][s]]
            if pick["cards"] == top["cards"]:
                continue
            a, b = stats(r["half"], top), stats(r["half"], pick)
            row["pick"][s] = {
                "win": [pick["win"]["rule"][j] - top["win"]["rule"][j] for j in JUDGES],
                "switch": switch(top, pick), "lands": pick["facts"]["lands"] - top["facts"]["lands"],
                "facts": [pick["facts"][k] - top["facts"][k] for k in FACTS],
                "sim": [y - x for x, y in zip(a, b)] if a and b else None}
        pools.append(row)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": d["set"], "in_training": bool(d["records"][0]["in_training"]), "pools": pools,
                   "K1 charged": charged_n}, f)
    print(f"{d['set']}: {len(pools)} pools, {len(memo)} decks simulated")


def mean(x):
    """(mean, SE, n)."""
    v = np.asarray(x, dtype=float)
    return float(v.mean()) if len(v) else float("nan"), float(v.std(ddof=1) / len(v) ** 0.5) if len(v) > 1 else float("nan"), len(v)


def z(r):
    return r[0] / r[1] if r[1] else 0.0


def fmt(r, d=3):
    return f"{r[0]:+.{d}f} ({r[1]:.{d}f})" if r[1] == r[1] else "n/a"


def gaps(pools, s):
    """{judge: (mean, SE, n)} over every pool; 0 where the selector keeps the top deck."""
    return {j: mean([p["pick"][s]["win"][i] if s in p["pick"] else 0.0 for p in pools]) for i, j in enumerate(JUDGES)}


def casting(pools, s):
    rows = [p["pick"][s]["sim"] for p in pools if s in p["pick"] and p["pick"][s]["sim"]]
    return {k: mean([r[i] for r in rows]) for i, k in enumerate(STATS)}


def passes(g, c):
    return {"C and C+ at least +0.25, 3 SEs": all(g[j][0] >= SIZE and z(g[j]) >= 3 for j in ("C", "C+")),
            "D positive, 2 SEs": z(g["D"]) >= 2,
            "castability": c["cast_t3"][0] >= -CAST and c["color_screw_t3"][0] <= CAST}


def over_sets(rows):
    v = np.array([r[0] for r in rows])
    return float(v.mean()), float(sum(r[1] ** 2 for r in rows) ** 0.5 / len(rows)), sum(r[2] for r in rows)


def report(args):
    sets = {}
    for p in sorted(glob.glob(os.path.join(args.results, "*.json"))):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d
    assert len(sets) == 19, sorted(sets)
    headline = [c for c, d in sets.items() if not d["in_training"]]
    rep = {"headline": headline, "K1 charged": sum(d["K1 charged"] for d in sets.values()), "sets": {}}
    P = print
    P("# What ranking could still gain against the top-rated deck\n")
    for title, least in (("All pools", 0), ("Pools of 42+ cards", 42)):
        P(f"## {title}: selector − top, win-rate points (SE)\n")
        for s in SELECTORS:
            P(f"**{s} − top**\n\n| set | pools | top changes | " + " | ".join(JUDGES) + " |\n|---|---|---|---|---|---|---|")
            rows = {}
            for code, d in sets.items():
                pools = [p for p in d["pools"] if p["n"] >= least]
                if len(pools) < 100:
                    continue
                g = gaps(pools, s)
                rows[code] = g
                rep["sets"].setdefault(code, {}).setdefault(title, {})[s] = g
                share = np.mean([s in p["pick"] for p in pools])
                P(f"| {code}{' (in training)' if d['in_training'] else ''} | {len(pools)} | {share:.1%} | "
                  + " | ".join(fmt(g[j]) for j in JUDGES) + " |")
            al = {j: over_sets([rows[c][j] for c in headline if c in rows]) for j in JUDGES}
            rep.setdefault("headline mean", {}).setdefault(title, {})[s] = al
            P("| **headline sets** | " + f"{al['C'][2]} | | " + " | ".join(fmt(al[j]) for j in JUDGES) + " |\n")

    P("## Where the decks differ, all pools\n")
    for code in TARGETS + ("OTJ", "KTK"):
        for s in SELECTORS:
            x = [p["pick"][s] for p in sets[code]["pools"] if s in p["pick"]]
            P(f"**{code}, {s}** ({len(x)} pools)\n\n| switch | share | " + " | ".join(JUDGES) + " |\n|---|---|---|---|---|---|")
            groups = [(k, lambda r, k=k: r["switch"] == k) for k in
                      ("same colors", "splash added", "main color added", "color dropped or changed")]
            groups += [("same land count", lambda r: r["lands"] == 0), ("more lands", lambda r: r["lands"] > 0),
                       ("fewer lands", lambda r: r["lands"] < 0)]
            for k, keep in groups:
                y = [r for r in x if keep(r)]
                if y:
                    P(f"| {k} | {len(y) / len(x):.0%} | " + " | ".join(
                        fmt(mean([r["win"][i] for r in y]), 2) for i in range(len(JUDGES))) + " |")
            P("\nFacts: " + ", ".join(f"{k} {np.mean([r['facts'][i] for r in x]):+.2f}" for i, k in enumerate(FACTS)))
            c = casting(sets[code]["pools"], s)
            P("\nSimulator, points: " + ", ".join(f"{k} {c[k][0]:+.2f}" for k in STATS) + "\n")

    P("## Rule\n\n| selector | set | C and C+ at least +0.25, 3 SEs | D positive, 2 SEs | castability | passes |\n"
      "|---|---|---|---|---|---|")
    ok = {}
    for s in SELECTORS:
        for code in TARGETS:
            r = passes(gaps(sets[code]["pools"], s), casting(sets[code]["pools"], s))
            ok[(s, code)] = all(r.values())
            P(f"| {s} | {code} | " + " | ".join("yes" if v else "no" for v in r.values())
              + f" | {'**yes**' if ok[(s, code)] else 'no'} |")
    go = [s for s in SELECTORS if all(ok[(s, c)] for c in TARGETS)]
    rep["verdict"] = go
    P(f"\n**Verdict:** {'a targeted multicolor experiment goes forward (' + ', '.join(go) + ')' if go else 'no targeted multicolor ranking work'}\n")
    P(f"2A's K1, corrected: {rep['K1 charged']} builder decks charged for missing spells (it had said 538970).")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("set")
    for k in ("--sp", "--prep", "--src", "--out"):
        a.add_argument(k, required=True)
    b = sub.add_parser("report")
    for k in ("--results", "--json"):
        b.add_argument(k, required=True)
    args = ap.parse_args(argv)
    one_set(args) if args.cmd == "set" else report(args)


if __name__ == "__main__":
    main()
