"""How far drafters' lands are from the protected search's, with their spells fixed.

    python spread.py pick --pools E2 --out IN           # a random sample of drafters' decks
    python spread.py run --in IN/TDM.json --prep PREP --src APP --out OUT/TDM.json

No game result is read: the pool files hold none.
"""

import argparse
import glob
import gzip
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-19-mana-allocation"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-19-mana-allocation-guarded"))
import alloc  # noqa: E402

MULTI, TWO = 150, 75  # decks a set
SEEDS = (1001, 1002)  # two sets of test hands, to take the simulator's noise out


def group_of(human):
    n = len(human["rule_colors"][0])
    return "multi" if n >= 3 else "two" if n == 2 else None


def pick(args):
    os.makedirs(args.out, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(args.pools, "*", "sp-*.json.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        recs = [r for r in d["records"] if r["kind"] == "main"]
        count = {"all": len(recs), "multi": 0, "two": 0}
        kept = []
        random.Random(f"{d['set']} outcome power").shuffle(recs)
        want = {"multi": MULTI, "two": TWO}
        for r in recs:
            h = r["decks"][r["roles"]["human"]]
            g = group_of(h)
            if g is None or h["n_cards"] != 40:
                continue
            count[g] += 1
            if want[g] > 0:
                want[g] -= 1
                kept.append({"id": r["id"], "half": r["half"], "group": g, "pool": r["pool"],
                             "cards": h["cards"], "facts": h["facts"],
                             "judge": h["win"]["registered"]["C"],
                             **{k: r[k] for k in ("skill", "experience", "rank")}})
        out = {"set": d["set"], "decks in dump": d["pool_counts"]["decks in dump"], "count": count,
               "decks": kept}
        with open(os.path.join(args.out, d["set"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(out, f)
        print(d["set"], count, len(kept), flush=True)


def run(args):
    sim = alloc.load_simulator(args.src)
    import features
    from guarded import improve_guarded
    from meas_features import wildcard_names

    with open(getattr(args, "in"), encoding="utf-8") as f:
        d = json.load(f)
    apps = {}
    for h in (1, 2):
        apps[h] = features.App(os.path.join(args.prep, d["set"], f"ratings_{'ab'[h - 1]}.json.gz"))
        wildcard_names(apps[h])
    bench = alloc.Bench(sim)
    basic_cards = {c: dict(apps[1].create_basic_lands(c, 1)[0], count=1) for c in "WUBRG"}
    names = {c["name"] for c in basic_cards.values()}
    rows, skipped = [], 0
    for r in d["decks"][: args.limit]:
        app = apps[r["half"]]
        slots = [dict(c, count=1) for c in app.deck(r["cards"]) or [] for _ in range(int(c["count"]))]
        if len(slots) != 40:
            skipped += 1
            continue
        pool = []
        for name, k in r["pool"].items():
            k -= r["cards"].get(name, 0)
            if name not in names and k > 0:
                pool += app.deck({name: k}) or []
        spare = [dict(c, count=1) for c in pool for _ in range(int(c["count"]))
                 if "Land" in c["types"] and "Basic" not in c["types"]]
        a = bench.arrays(slots)
        need = int(np.bitwise_or.reduce(a.pips[~a.is_land].ravel()))
        colors = [c for c in "WUBRG" if need & sim.COLOR_BITS[c]]
        best = improve_guarded(bench, slots, colors, basic_cards, spare)[0]
        row = {k: r[k] for k in ("id", "group", "facts", "judge", "skill", "experience", "rank")}
        row["lands"] = {"human": alloc.lands_of(slots), "M3": alloc.lands_of(best)}
        for m, s in (("human", slots), ("M3", best)):
            row[m] = []
            for seed in SEEDS:
                st = sim.simulate_deck(s, iterations=alloc.TEST_HANDS, seed=seed)
                row[m].append([float(st[k]) for k in alloc.STATS]
                              + bench.shares(s, alloc.TEST_HANDS, seed))
        rows.append(row)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({k: d[k] for k in ("set", "decks in dump", "count")} | {"rows": rows, "skipped": skipped}, f)
    print(d["set"], len(rows), "decks, skipped", skipped, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick")
    p.add_argument("--pools", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("run")
    for x in ("--in", "--prep", "--src", "--out"):
        p.add_argument(x, required=True)
    p.add_argument("--limit", type=int)
    args = ap.parse_args(argv)
    (pick if args.cmd == "pick" else run)(args)


if __name__ == "__main__":
    main()
