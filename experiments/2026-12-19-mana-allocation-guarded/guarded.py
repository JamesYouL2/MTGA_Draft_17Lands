"""E3's land search again, never at the expense of expensive spells (PROTOCOL.md).

    python guarded.py set --sp sp-TDM.json.gz --prep PREP --src APP --out out/TDM.json
    python guarded.py report --results out --json report.json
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
import alloc  # noqa: E402  (adds the folders it needs to the path)
from alloc import (GAIN, LEAST_GAIN, LOSS, MAX_MOVES, MULTI, OWN, PICK_HANDS, PICK_SEED,  # noqa: E402
                   SETS, STATS, TEST_HANDS, TEST_SEED, TWO, TWO_LOSS)

USED = {"multi": MULTI, "two": TWO}  # E3 took this many decks a set, in this order
GUARD_HANDS, GUARD_SEED = 10000, 12
LATE = OWN.index("payable 5+")
READINGS = STATS + OWN


def improve_guarded(bench, slots, colors, basic_cards, spare):
    """alloc.improve with nonbasics, but a change that takes the payable share of
    spells of mana value 5+ below the starting deck's is passed over for the next best."""
    basics = {c: card["name"] for c, card in basic_cards.items()}
    slots, spare = list(slots), list(spare)
    now = bench.shares(slots, PICK_HANDS, PICK_SEED)[0]
    floor = bench.shares(slots, GUARD_HANDS, GUARD_SEED)[LATE]
    refused = 0
    for _ in range(MAX_MOVES):
        found = []
        for i, new, k in alloc.moves(slots, basics, colors, spare):
            card = basic_cards[new] if k is None else new
            got = bench.shares(slots[:i] + [card] + slots[i + 1:], PICK_HANDS, PICK_SEED)[0]
            if got >= now + LEAST_GAIN:
                found.append((got, i, card, k))
        found.sort(key=lambda m: -m[0])
        for got, i, card, k in found:
            late = bench.shares(slots[:i] + [card] + slots[i + 1:], GUARD_HANDS, GUARD_SEED)[LATE]
            if floor is None or late is None or late >= floor:
                break
            refused += 1
        else:
            break
        now, old, slots[i] = got, slots[i], card
        if k is not None:
            spare.pop(k)
        if not alloc.is_basic(old, basics):
            spare.append(old)
    return slots, refused


def one_set(args):
    sim = alloc.load_simulator(args.src)
    import features
    from meas_features import wildcard_names

    with gzip.open(args.sp, "rt", encoding="utf-8") as f:
        d = json.load(f)
    code = d["set"]
    apps = {}
    for h in (1, 2):
        apps[h] = features.App(os.path.join(args.prep, code, f"ratings_{'ab'[h - 1]}.json.gz"))
        wildcard_names(apps[h])
    bench = alloc.Bench(sim)
    basic_cards = {c: dict(apps[1].create_basic_lands(c, 1)[0], count=1) for c in "WUBRG"}
    names = {c["name"] for c in basic_cards.values()}

    recs = [r for r in d["records"] if r["kind"] == "main"]
    random.Random(f"{code} lands").shuffle(recs)  # E3's order
    skip, want = dict(USED), {"multi": args.multi, "two": args.two}
    rows, skipped = [], {}
    for r in recs:
        if not any(v > 0 for v in want.values()):
            break
        top = r["decks"][r["roles"]["top"]]
        n = len(top["built"][0])
        group = "multi" if n >= 3 else "two" if n == 2 else None
        if group is None or want[group] <= 0:
            continue
        app = apps[r["half"]]
        deck = app.deck(top["cards"])
        slots = [dict(c, count=1) for c in deck or [] for _ in range(int(c["count"]))]
        if len(slots) != 40:
            skipped["deck"] = skipped.get("deck", 0) + 1
            continue
        if skip[group]:  # a deck E3 used
            skip[group] -= 1
            continue
        want[group] -= 1
        pool = []
        for name, k in r["pool"].items():
            k -= top["cards"].get(name, 0)
            if name not in names and k > 0:
                got = app.deck({name: k})
                if got is None:
                    skipped["spare card"] = skipped.get("spare card", 0) + 1
                pool += got or []
        spare = [dict(c, count=1) for c in pool for _ in range(int(c["count"]))
                 if "Land" in c["types"] and "Basic" not in c["types"]]
        a = bench.arrays(slots)
        need = int(np.bitwise_or.reduce(a.pips[~a.is_land].ravel()))
        colors = [c for c in "WUBRG" if need & sim.COLOR_BITS[c]]
        decks = {"M0": slots, "M2": alloc.improve(bench, slots, colors, basic_cards, spare)[0]}
        decks["M3"], refused = improve_guarded(bench, slots, colors, basic_cards, spare)
        row = {"id": r["id"], "group": group, "refused": refused,
               "lands": {m: alloc.lands_of(s) for m, s in decks.items()}, "stats": {}}
        for m, s in decks.items():
            same = next((k for k in row["stats"] if row["lands"][k] == row["lands"][m]), None)
            if same:
                row["stats"][m] = row["stats"][same]
                continue
            st = sim.simulate_deck(s, iterations=TEST_HANDS, seed=TEST_SEED)
            row["stats"][m] = [float(st[k]) for k in STATS] + bench.shares(s, TEST_HANDS, TEST_SEED)
        rows.append(row)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": code, "rows": rows, "skipped": skipped}, f)
    print(f"{code}: {sum(r['group'] == 'multi' for r in rows)} multi, {len(rows)} decks, skipped {skipped}", flush=True)


def verdict(multi, two):
    """E3's three parts, for one variant's (mean, SE, n) by reading."""
    x = multi["cast_t3"]
    return {
        f"multicolor turn-3 castability at least +{GAIN}, 3 SEs": x[0] >= GAIN and x[0] >= 3 * x[1],
        f"no other reading worse by more than {LOSS}": (
            all(multi[k][0] >= -LOSS for k in ("cast_t2", "cast_t4", "curve_out") + OWN)
            and multi["color_screw_t3"][0] <= LOSS),
        f"two-color turn-3 castability at most {TWO_LOSS} lower": two["cast_t3"][0] >= -TWO_LOSS,
    }


def report(args):
    sets = {}
    for p in sorted(glob.glob(os.path.join(args.results, "*.json"))):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d["rows"]
    assert args.smoke or len(sets) == SETS, sorted(sets)
    P, read, per_set = print, {}, {}
    P("# The land search with expensive spells protected\n")
    for group, title in (("multi", "Three or more colors"), ("two", "Two colors")):
        big = {s: [r for r in rows if r["group"] == group] for s, rows in sets.items()}
        big = {s: rows for s, rows in big.items() if len(rows) >= 30}
        for head, base in (("M3", "M0"), ("M2", "M0"), ("M3", "M2")):
            P(f"## {title}: {head} − {base}, points (SE)\n")
            P("| set | decks | lands changed | " + " | ".join(READINGS) + " |\n|---|---|---|" + "---|" * len(READINGS))
            per = {s: [alloc.change(rows, head, base, i) for i in range(len(READINGS))] for s, rows in big.items()}
            for s, rows in big.items():
                moved = np.mean([r["lands"][head] != r["lands"][base] for r in rows])
                P(f"| {s} | {len(rows)} | {moved:.0%} | " + " | ".join(f"{m:+.2f} ({e:.2f})" for m, e, _ in per[s]) + " |")
            got = {k: alloc.over_sets([per[s][i] for s in big]) for i, k in enumerate(READINGS)}
            read[f"{group} {head}-{base}"], per_set[f"{group} {head}-{base}"] = got, per
            P(f"| **{len(big)} sets** | {sum(map(len, big.values()))} | | " + " | ".join(
                f"**{m:+.2f} ({e:.2f})**" for m, e, _ in got.values()) + " |\n")
        rows = [r for v in big.values() for r in v]
        if rows:
            P(f"Changes refused for the expensive spells: {np.mean([r['refused'] for r in rows]):.2f} a deck, "
              f"in {np.mean([r['refused'] > 0 for r in rows]):.0%} of decks.\n")
    parts = {m: verdict(read[f"multi {m}-M0"], read[f"two {m}-M0"]) for m in ("M3", "M2")}
    P("## Rule (M2 for comparison only)\n\n| part | M3 | M2 |\n|---|---|---|")
    for k in parts["M3"]:
        P(f"| {k} | " + " | ".join("yes" if parts[m][k] else "**no**" for m in parts) + " |")
    ok = all(parts["M3"].values())
    P(f"\n**Verdict:** {'M3 passes: on to the outcome check' if ok else 'keep the current allocator (M0)'}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"read": read, "sets": per_set, "parts": parts, "passes": ok}, f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set")
    for a in ("--sp", "--prep", "--src", "--out"):
        s.add_argument(a, required=True)
    s.add_argument("--multi", type=int, default=MULTI)
    s.add_argument("--two", type=int, default=TWO)
    r = sub.add_parser("report")
    r.add_argument("--results", required=True)
    r.add_argument("--json")
    r.add_argument("--smoke", action="store_true")
    args = ap.parse_args(argv)
    (one_set if args.cmd == "set" else report)(args)


if __name__ == "__main__":
    main()
