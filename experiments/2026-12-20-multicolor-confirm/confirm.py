"""bestC+ against the top-rated deck on fresh TDM and SNC pools (PROTOCOL.md).

    python confirm.py split --pools pools-SNC.json.gz --used OLD... --n 40000 --shards 4 --out shards
    python confirm.py set --sp sp-SNC-0.json.gz --shard 0 --prep PREP --src APP --out out/SNC-0.json
    python confirm.py same --old sp-SNC.json.gz --new r0-SNC.json.gz --n 200 [--builds-only]
    python confirm.py report --results out --json report.json
"""

import argparse
import glob
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("2026-12-17-same-pool", "2026-12-19-multicolor-residual"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import residual as R  # noqa: E402

PICK = "bestC+"
SELECTORS = (PICK, "bestC", "bestC+/shown")
POOLS = {"TDM": (10000, 1), "SNC": (40000, 4)}  # pools, shards
SIZE, SIZE_D, CAST = 0.25, 0.10, 2.0
MAX_LEFT_OUT = 0.05


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def split(args):
    """Check the sample is fresh, then deal it into shards."""
    d = read(args.pools)
    pools = d["pools"]
    drafts = {p["draft"] for p in pools}
    assert len(pools) == len(drafts) == args.n, (len(pools), len(drafts))
    assert all(p["kind"] == "main" and not p["in_training"] for p in pools)
    for path in args.used:
        old = {p["draft"] for p in read(path)["pools"]}
        shared = len(drafts & old)
        print(f"{d['set']}: {shared} of {len(drafts)} drafts shared with {path} ({len(old)} drafts)")
        assert old and not shared
    os.makedirs(args.out, exist_ok=True)
    for i in range(args.shards):
        with gzip.open(os.path.join(args.out, f"pools-{d['set']}-{i}.json.gz"), "wt", encoding="utf-8") as f:
            json.dump({**d, "pools": pools[i::args.shards]}, f)


def rating(r, role):
    return r["decks"][r["roles"][role]]["rating"]


def one_set(args):
    """residual.py's readings for one shard, with the checks' facts added."""
    from same_pool_report import Data, k0

    d = read(args.sp)
    checks = {"ids": [r["id"] for r in d["records"]], "sampled": d["sampled"],
              "left_out": sum(n for _, _, n in d["left_out"]), "k0": k0(Data({d["set"]: d}, None), [d["set"]])[:20],
              "first not top": sum(rating(r, "first") != rating(r, "top") for r in d["records"])}
    del d
    R.SELECTORS = SELECTORS
    R.one_set(args)
    with open(args.out, encoding="utf-8") as f:
        out = json.load(f)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({**out, "shard": args.shard, "checks": checks}, f)


def picture(r, builds_only):
    """What must not change when a pool is built again."""
    cards = lambda i: json.dumps(r["decks"][i]["cards"], sort_keys=True)
    out = {"builds": sorted(cards(i) for i in r["generated"]), "top rating": rating(r, "top")}
    for s in ("bestC", "bestC+", "bestC+/shown"):
        i = r["roles"][s]
        out[s] = cards(i) if builds_only else (cards(i), r["decks"][i]["win"])
    return out


def same(args):
    old = {r["id"]: r for r in read(args.old)["records"]}
    new = [r for r in read(args.new)["records"] if r["kind"] == "main"]
    bad = []
    for r in new:
        a, b = picture(old[r["id"]], args.builds_only), picture(r, args.builds_only)
        bad += [f"{r['id']}: {k}" for k in a if a[k] != b[k]]
    print(f"{args.new}: {len(new)} pools built again, {len(bad)} differences {bad[:10]}")
    if bad or len(new) < args.n * (1 - MAX_LEFT_OUT):
        raise SystemExit(1)


def merge(paths):
    """({set: {"pools": [...]}}, failed checks)."""
    sets, ids, fails, shards = {}, {}, [], {}
    for p in sorted(paths):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        s, c = d["set"], d["checks"]
        name = f"{s} shard {d['shard']}"
        shards.setdefault(s, []).append(d["shard"])
        sets.setdefault(s, {"pools": [], "sampled": 0, "left_out": 0})
        sets[s]["pools"] += d["pools"]
        sets[s]["sampled"] += c["sampled"].get("main", 0)
        sets[s]["left_out"] += c["left_out"]
        ids.setdefault(s, []).extend(c["ids"])
        fails += [f"{name}: {x}" for x in c["k0"]]
        if c["first not top"]:
            fails.append(f"{name}: the first deck isn't top-rated in {c['first not top']} pools")
        if d["in_training"]:
            fails.append(f"{name}: pools from the judges' training")
    for s, (n, k) in POOLS.items():
        if sorted(shards.get(s, [])) != list(range(k)):
            fails.append(f"{s}: shards {sorted(shards.get(s, []))}, expected {k}")
            continue
        if sets[s]["sampled"] != n:
            fails.append(f"{s}: {sets[s]['sampled']} pools sampled, expected {n}")
        if len(set(ids[s])) != len(ids[s]) or len(ids[s]) + sets[s]["left_out"] != n:
            fails.append(f"{s}: {len(ids[s])} pools read, {len(set(ids[s]))} distinct, {sets[s]['left_out']} left out")
    if set(sets) - set(POOLS):
        fails.append(f"unexpected sets {sorted(set(sets) - set(POOLS))}")
    return sets, fails


def low(r):
    return r[0] - 1.96 * r[1]


def high(r):
    return r[0] + 1.96 * r[1]


def rule(g, c):
    """{part: passed} for one set."""
    big = lambda r, size: r[0] >= size and R.z(r) >= 3
    return {"C and C+": big(g["C"], SIZE) and big(g["C+"], SIZE), "D": big(g["D"], SIZE_D),
            "castability": low(c["cast_t3"]) > -CAST, "color screw": high(c["color_screw_t3"]) < CAST}


def report(args):
    sets, fails = merge(glob.glob(os.path.join(args.results, "**", "*.json"), recursive=True))
    P = print
    P("# bestC+ against the top-rated deck on fresh pools\n\n## Checks\n")
    if fails:
        P(f"**{len(fails)} failed; no reading is shown.**\n")
        for x in fails[:50]:
            P(f"- {x}")
        sys.exit(1)
    for s in POOLS:
        P(f"- {s}: {len(sets[s]['pools'])} pools read, {sets[s]['left_out']} left out")
    rep, ok = {"sets": {}}, {}
    P("\n## Rule, bestC+ − top, all pools\n\nWin-rate points (SE). Castability and color screw are on turn 3, "
      "where the decks differ, with 95% bounds.\n\n| set | C | C+ | D | castability | color screw | passes |\n"
      "|---|---|---|---|---|---|---|")
    for s in POOLS:
        g, c = R.gaps(sets[s]["pools"], PICK), R.casting(sets[s]["pools"], PICK)
        ok[s] = rule(g, c)
        rep["sets"][s] = {"gaps": g, "casting": c, "rule": ok[s]}
        cast = lambda k: f"{c[k][0]:+.2f} ({low(c[k]):+.2f} to {high(c[k]):+.2f})"
        failed = [k for k, v in ok[s].items() if not v]
        P(f"| {s} | " + " | ".join(R.fmt(g[j]) for j in ("C", "C+", "D"))
          + f" | {cast('cast_t3')} | {cast('color_screw_t3')} | {'no: ' + ', '.join(failed) if failed else '**yes**'} |")
    rep["confirmed"] = all(all(v.values()) for v in ok.values())
    P(f"\n**Verdict: {'confirmed; next, the judges disagreement against real results' if rep['confirmed'] else 'not confirmed'}.**\n")

    P("## Every selector (no part in the verdict)\n")
    for title, least in (("All pools", 0), ("Pools of 42+ cards", 42)):
        P(f"**{title}**\n\n| set | selector | pools | top changes | " + " | ".join(R.JUDGES) + " |\n|---|---|---|---|---|---|---|---|")
        for s in POOLS:
            pools = [p for p in sets[s]["pools"] if p["n"] >= least]
            for k in SELECTORS:
                g = R.gaps(pools, k)
                rep["sets"][s].setdefault("selectors", {}).setdefault(title, {})[k] = g
                P(f"| {s} | {k} | {len(pools)} | {np.mean([k in p['pick'] for p in pools]):.1%} | "
                  + " | ".join(R.fmt(g[j]) for j in R.JUDGES) + " |")
        P("")
    P("## Where the decks differ, bestC+\n")
    for s in POOLS:
        x = [p["pick"][PICK] for p in sets[s]["pools"] if PICK in p["pick"]]
        P(f"**{s}** ({len(x)} pools)\n\n| switch | share | " + " | ".join(R.JUDGES) + " | color screw |\n|---|---|---|---|---|---|---|")
        groups = [(k, lambda r, k=k: r["switch"] == k) for k in
                  ("same colors", "splash added", "main color added", "color dropped or changed")]
        groups += [("same land count", lambda r: r["lands"] == 0), ("more lands", lambda r: r["lands"] > 0),
                   ("fewer lands", lambda r: r["lands"] < 0)]
        screw = R.STATS.index("color_screw_t3")
        for k, keep in groups:
            y = [r for r in x if keep(r)]
            if y:
                wins = [R.mean([r["win"][i] for r in y]) for i in range(len(R.JUDGES))]
                cs = R.mean([r["sim"][screw] for r in y if r["sim"]])
                rep["sets"][s].setdefault("switches", {})[k] = {"n": len(y), **dict(zip(R.JUDGES, wins)), "color screw": cs}
                P(f"| {k} | {len(y) / len(x):.0%} | " + " | ".join(R.fmt(w, 2) for w in wins) + f" | {R.fmt(cs, 2)} |")
        P("\nFacts: " + ", ".join(f"{k} {np.mean([r['facts'][i] for r in x]):+.2f}" for i, k in enumerate(R.FACTS)))
        c = R.casting(sets[s]["pools"], PICK)
        P("\nSimulator, points: " + ", ".join(f"{k} {c[k][0]:+.2f}" for k in R.STATS)
          + f" ({len(x) - c['cast_t3'][2]} decks not simulated)\n")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("split")
    a.add_argument("--pools", required=True)
    a.add_argument("--used", nargs="+", required=True)
    a.add_argument("--n", type=int, required=True)
    a.add_argument("--shards", type=int, required=True)
    a.add_argument("--out", required=True)
    b = sub.add_parser("set")
    for k in ("--sp", "--prep", "--src", "--out"):
        b.add_argument(k, required=True)
    b.add_argument("--shard", type=int, required=True)
    c = sub.add_parser("same")
    c.add_argument("--old", required=True)
    c.add_argument("--new", required=True)
    c.add_argument("--n", type=int, required=True)
    c.add_argument("--builds-only", action="store_true")
    e = sub.add_parser("report")
    for k in ("--results", "--json"):
        e.add_argument(k, required=True)
    args = ap.parse_args(argv)
    {"split": split, "set": one_set, "same": same, "report": report}[args.cmd](args)


if __name__ == "__main__":
    main()
