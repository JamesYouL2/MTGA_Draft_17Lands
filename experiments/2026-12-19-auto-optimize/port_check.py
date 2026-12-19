"""The ported button (an app copy whose optimize_deck takes metrics) against the
measured variant P4: the same swaps, and the rule applied to the port itself.

    python port_check.py set --sp sp-TDM.json.gz --swaps out/TDM.json.gz --prep PREP --src APP \
        --judges C.json C+.json D.json --out port/TDM.json
    python port_check.py report --results port
"""

import argparse
import glob
import gzip
import json
import os
import sys
from collections import Counter

import numpy as np

import swaps
from swaps import BASES, JUDGES, sp


def one_set(args):
    sys.path.insert(0, os.path.abspath(args.src))
    from frozen import Judge
    from simulate import win_rate

    judges = [Judge(p) for p in args.judges]
    with gzip.open(args.swaps, "rt", encoding="utf-8") as f:
        e4 = json.load(f)
    code = e4["set"]
    rows = {r["id"]: {b: {v: {k: r["base"][b][v][k] for k in ("win", "swap")} for v in ("base", "P0", "P4")}
                      for b in BASES} for r in e4["rows"][: args.limit or None]}
    del e4
    with gzip.open(args.sp, "rt", encoding="utf-8") as f:
        recs = [r for r in json.load(f)["records"] if r["id"] in rows and r["kind"] == "main"]
    halves = {h: sp.Half(os.path.join(args.prep, code, f"ratings_{'ab'[h - 1]}.json.gz")) for h in (1, 2)}
    builder = sp.Builder()
    db = builder.db
    db.simulate_deck = lambda *a, **k: None
    out = {b: {"keep": {j: [] for j in JUDGES}, "port": {j: [] for j in JUDGES}} for b in BASES}
    todo, kinds, examples, got = [], Counter(), [], []
    for r in recs:
        own, other = halves[r["half"]], halves[3 - r["half"]]
        seen = {}
        for b in BASES:
            cards = r["decks"][r["roles"][b]]["cards"]
            key = json.dumps(cards, sort_keys=True)
            if key not in seen:
                deck = own.f.deck(cards)
                side = sp.sideboard(own, r["pool"], deck)
                colors = builder.colors(deck)
                arch = builder.norm("".join(colors[:2])) if colors else "All Decks"
                new = sp.named(db.optimize_deck(deck, side, arch, colors, own.b.metrics)[0])
                mine, p4 = swaps.the_swap(cards, new), rows[r["id"]][b]["P4"]["swap"]
                win = {"win": rows[r["id"]][b]["P4"]["win"]}
                if mine == (tuple(p4) if p4 else None):
                    kinds["same swap"] += 1
                else:
                    wr = swaps.win_rates(arch)
                    unrated = p4 and wr(own.card(p4[1], 1)) <= 0
                    kinds["P4 brought in an unrated card" if unrated else "other"] += 1
                    if not unrated:
                        examples.append([r["id"], b, p4, mine])
                    g = sp.Grader(other, sum(r["pool"].values())).facts(
                        new, *sp.rule_colors(builder, other.f.deck(new)))
                    win = {}
                    todo.append((g, win))
                seen[key] = win
            got.append((b, rows[r["id"]][b], seen[key]))
    facts = [f for f, _ in todo]
    if facts:
        wins = {"deck score": [win_rate(f["score"] + 75.0, halves[1].f.scorer) for f in facts],
                **{j.name: j.win(facts) for j in judges}}
        for n, (_, w) in enumerate(todo):
            w["win"] = {k: round(float(x[n]), 5) for k, x in wins.items()}
    for b, old, new in got:
        for j in JUDGES:
            gain = new["win"][j] - old["base"]["win"][j]
            out[b]["port"][j].append(gain)
            out[b]["keep"][j].append(gain - swaps.KEEP * (old["P0"]["win"][j] - old["base"]["win"][j]))
    stats = {b: {k: {j: [float(np.mean(v)), float(np.var(v, ddof=1) / len(v))] for j, v in d.items()}
                 for k, d in x.items()} for b, x in out.items()}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": code, "pools": len(recs), "kinds": kinds, "examples": examples[:20], "stats": stats}, f)
    print(code, len(recs), dict(kinds), examples[:3], flush=True)


def report(args):
    ds = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.results, "*.json")))]
    assert args.smoke or len(ds) == swaps.SETS, len(ds)

    def over(b, k, j):
        v = [d["stats"][b][k][j] for d in ds]
        return float(np.mean([m for m, _ in v])), float(sum(e for _, e in v) ** 0.5 / len(v))

    kinds = sum((Counter(d["kinds"]) for d in ds), Counter())
    n = sum(kinds.values())
    print(f"# The ported button against P4\n\n{sum(d['pools'] for d in ds)} pools, {len(ds)} sets, {n} decks.\n")
    for k, c in kinds.most_common():
        print(f"- {k}: {c} ({c / n:.3%})")
    print("\nThe port's change to a deck, points (SE):\n\n| deck | " + " | ".join(JUDGES) + " |\n|---|" + "---|" * 4)
    for b in BASES:
        print(f"| {b} | " + " | ".join("{:+.3f} ({:.3f})".format(*over(b, "port", j)) for j in JUDGES) + " |")
    keep = {j: over("human", "keep", j) for j in JUDGES}
    app = {b: {j: over(b, "port", j) for j in JUDGES} for b in ("first", "top")}
    parts = swaps.verdict({v: keep for v in swaps.NEW}, {v: app for v in swaps.NEW})["P4"]
    print("\nRule, applied to the port:\n")
    for k, ok in parts.items():
        print(f"- {k}: {'yes' if ok else '**no**'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set")
    for a in ("--sp", "--swaps", "--prep", "--src", "--out"):
        s.add_argument(a, required=True)
    s.add_argument("--judges", nargs="+", required=True)
    s.add_argument("--limit", type=int, default=0)
    r = sub.add_parser("report")
    r.add_argument("--results", required=True)
    r.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    (one_set if args.cmd == "set" else report)(args)


if __name__ == "__main__":
    main()
