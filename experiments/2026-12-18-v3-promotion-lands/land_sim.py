"""Part B2: V0's and V3's first decks through Suggest Deck's mana simulator (PROTOCOL.md).

    python land_sim.py --src APP --prep PREP --set FDN --v0 sp-V0-FDN.json.gz --v3 sp-V3-FDN.json.gz --out OUT

For every main pool where V3's first deck differs from V0's, both decks are
rebuilt as cards on the builder's half and run through
src.advisor.simulator.simulate_deck (10,000 hands, its fixed seed). Writes
{set, pools: [{id, lands: [V0, V3], spells: [V0, V3], stats: [V0's, V3's]}]}.
"""

import argparse
import gzip
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "2026-12-17-measurement"),
          os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"),
          os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit")):
    sys.path.insert(0, p)

ITERATIONS = 10000


def first_cards(r):
    return r["decks"][r["roles"]["first"]]["cards"]


def counts(cards):
    lands = sum(c.get("count", 1) for c in cards if "Land" in c.get("types", []))
    return lands, sum(c.get("count", 1) for c in cards) - lands


def changed_pools(v0, v3):
    """[(record id, half, V0's first cards, V3's first cards)] where they differ, main pools only."""
    base = {r["id"]: r for r in v0["records"] if r["kind"] == "main"}
    out = []
    for r in v3["records"]:
        b = base.get(r["id"])
        if r["kind"] != "main" or b is None:
            continue
        a, c = first_cards(b), first_cards(r)
        if a != c:
            out.append((r["id"], r["half"], a, c))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--prep", required=True)
    ap.add_argument("--set", required=True)
    ap.add_argument("--v0", required=True)
    ap.add_argument("--v3", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    import features
    from meas_features import wildcard_names
    from src.advisor.simulator import simulate_deck

    load = lambda p: json.load(gzip.open(p, "rt", encoding="utf-8"))
    v0, v3 = load(args.v0), load(args.v3)
    assert v0["label"] == "V0" and v3["label"] == "V3", (v0["label"], v3["label"])
    halves = {}
    for h in (1, 2):
        halves[h] = features.App(os.path.join(args.prep, args.set, f"ratings_{'ab'[h - 1]}.json.gz"))
        wildcard_names(halves[h])
    start = time.time()
    out, missing = [], 0
    for pid, half, a, c in changed_pools(v0, v3):
        decks = [halves[half].deck(a), halves[half].deck(c)]
        if any(d is None for d in decks):
            missing += 1
            continue
        stats = [simulate_deck(d, iterations=ITERATIONS) for d in decks]
        if any(not s for s in stats):
            missing += 1
            continue
        out.append({"id": pid, "lands": [counts(d)[0] for d in decks], "spells": [counts(d)[1] for d in decks],
                    "stats": stats})
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with gzip.open(args.out, "wt", encoding="utf-8") as f:
        json.dump({"set": args.set, "iterations": ITERATIONS, "missing": missing, "pools": out}, f)
    print(f"{args.set}: {len(out)} changed pools simulated, {missing} missing, {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
