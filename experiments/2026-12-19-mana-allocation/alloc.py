"""Better lands for a deck whose spells and land count are fixed (PROTOCOL.md).

    python alloc.py set --sp sp-TDM.json.gz --prep PREP --src APP --out out/TDM.json
    python alloc.py report --results out --json report.json
"""

import argparse
import glob
import gzip
import json
import os
import random
import sys
import time

import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("2026-12-17-measurement", "2026-11-22-deck-value/judge2"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))

SETS = 19
MULTI, TWO = 400, 200  # decks a set: three or more colors, two colors
PICK_HANDS, PICK_SEED = 1000, 11
TEST_HANDS, TEST_SEED = 20000, 1001
LEAST_GAIN = 0.1  # points of payable share a move must add
MAX_MOVES = 8
TURNS = (2, 3, 4, 5, 6)
STATS = ("cast_t2", "cast_t3", "cast_t4", "curve_out", "color_screw_t3")
OWN = ("payable", "payable removal", "payable 5+")
VARIANTS = ("M1", "M2")

# Registered limits, percentage points
GAIN, LOSS, TWO_LOSS, M2_EXTRA = 0.5, 0.25, 0.1, 0.25


def load_simulator(src):
    sys.path.insert(0, os.path.abspath(src))
    from src.advisor import simulator

    if not hasattr(simulator, "_can_cast"):
        raise SystemExit(f"{src} has no tapped-land simulator")
    return simulator


def make_kernel(sim):
    """count(arrays..., hands, seed): payable and held (spell, turn) pairs."""
    can_cast, usable_lands = sim._can_cast, sim._usable_lands
    max_sources, flag = sim.MAX_SOURCES, sim.FILTER_FLAG

    @njit
    def count(is_land, is_ramp, is_filter, is_removal, costs, made, pips, pip_count,
              generic, tapped, hands, seed):
        np.random.seed(seed)
        order = np.arange(is_land.shape[0])
        src = np.zeros(max_sources, dtype=np.int32)
        ramp = np.zeros(max_sources, dtype=np.int32)
        cover = np.zeros(32, dtype=np.int32)
        out = np.zeros((3, 2))  # all spells, removal, mana value 5+; (payable, held)
        for _ in range(hands):
            np.random.shuffle(order)
            # The app's mulligan rule
            mull = 0
            lands = np.sum(is_land[order[0:7]])
            if lands < 2 or lands > 5:
                mull = 1
                lands = np.sum(is_land[order[7:14]])
                if lands < 2 or lands > 4:
                    mull = 2
            start, kept = mull * 7, 7 - mull
            for turn in range(2, 7):
                seen = kept + turn - 1
                # Ramp in play by now, by the app's rule
                n_ramp, n_extra, left = 0, 0, -1
                for j in range(start, start + seen - 1):
                    i = order[j]
                    if not (is_ramp[i] or is_filter[i]) or costs[i] >= turn:
                        continue
                    if left < 0:
                        left = usable_lands(order, start, seen - 1, turn - 1, is_land, tapped)
                    if n_ramp < max_sources and costs[i] <= left and can_cast(
                        i, order, start, seen - 1, turn - 1, is_land, made, pips, pip_count,
                        generic, tapped, ramp, 0, 0, src, cover,
                    ):
                        ramp[n_ramp] = made[i]
                        if is_ramp[i]:
                            n_extra += 1
                        else:
                            ramp[n_ramp] |= flag
                        n_ramp += 1
                        left -= costs[i]
                for j in range(start, start + seen):
                    i = order[j]
                    if is_land[i] or costs[i] > turn:
                        continue
                    ok = can_cast(i, order, start, seen, turn, is_land, made, pips, pip_count,
                                  generic, tapped, ramp, n_ramp, n_extra, src, cover)
                    out[0, 0] += ok
                    out[0, 1] += 1
                    if is_removal[i]:
                        out[1, 0] += ok
                        out[1, 1] += 1
                    if costs[i] >= 5:
                        out[2, 0] += ok
                        out[2, 1] += 1
        return out

    return count


class Bench:
    """Plays a deck given as 40 single cards, in a fixed slot order, so two
    decks that differ in one land are compared on the same draws."""

    def __init__(self, sim):
        self.sim, self.kernel = sim, make_kernel(sim)

    def arrays(self, slots):
        a = self.sim._parse_deck_to_arrays(slots)
        tapped = a.enters_tapped.copy()
        # The app marks turns 1 to 4; later turns go as turn 4 does
        tapped[(a.enters_tapped & 16) > 0] |= 0b1100000
        return a._replace(enters_tapped=tapped)

    def shares(self, slots, hands, seed):
        """Payable share in points: all spells, removal, mana value 5+ (None if never held)."""
        out = self.kernel(*self.arrays(slots), hands, seed)
        return [100 * float(p / n) if n else None for p, n in out]


def is_basic(card, basics):
    return card["name"] in basics.values()


def moves(slots, basics, colors, spare):
    """(slot, new card, the spare it uses or None) for every one-land change.
    `spare` holds pool nonbasics not in the deck; None keeps to basics."""
    seen = set()
    for i, card in enumerate(slots):
        if "Land" not in card["types"]:
            continue
        if spare is None and not is_basic(card, basics):
            continue
        if card["name"] in seen:
            continue
        seen.add(card["name"])
        for c in colors:
            if basics[c] != card["name"]:
                yield i, c, None
        for k, land in enumerate(spare or []):
            if land["name"] != card["name"] and land["name"] not in {x["name"] for x in spare[:k]}:
                yield i, land, k


def improve(bench, slots, colors, basic_cards, spare):
    """Takes the best one-land change until none adds LEAST_GAIN."""
    basics = {c: card["name"] for c, card in basic_cards.items()}
    slots, spare = list(slots), None if spare is None else list(spare)
    now = bench.shares(slots, PICK_HANDS, PICK_SEED)[0]
    tried = 1
    for _ in range(MAX_MOVES):
        best = None
        for i, new, k in moves(slots, basics, colors, spare):
            card = basic_cards[new] if k is None else new
            got = bench.shares(slots[:i] + [card] + slots[i + 1:], PICK_HANDS, PICK_SEED)[0]
            tried += 1
            if best is None or got > best[0]:
                best = (got, i, card, k)
        if best is None or best[0] < now + LEAST_GAIN:
            break
        now, i, card, k = best
        old = slots[i]
        slots[i] = card
        if spare is not None:
            if k is not None:
                spare.pop(k)
            if not is_basic(old, basics):
                spare.append(old)
    return slots, tried


def lands_of(slots):
    out = {}
    for c in slots:
        if "Land" in c["types"]:
            out[c["name"]] = out.get(c["name"], 0) + 1
    return out


def one_set(args):
    sim = load_simulator(args.src)
    import features
    from meas_features import wildcard_names

    with gzip.open(args.sp, "rt", encoding="utf-8") as f:
        d = json.load(f)
    code = d["set"]
    apps = {}
    for h in (1, 2):
        apps[h] = features.App(os.path.join(args.prep, code, f"ratings_{'ab'[h - 1]}.json.gz"))
        wildcard_names(apps[h])
    bench = Bench(sim)
    basic_cards = {c: dict(apps[1].create_basic_lands(c, 1)[0], count=1) for c in "WUBRG"}

    recs = [r for r in d["records"] if r["kind"] == "main"]
    random.Random(f"{code} lands").shuffle(recs)
    want = {"multi": args.multi, "two": args.two}
    rows, skipped = [], {"not 40 cards": 0, "card not in the data": 0, "spare card not in the data": 0}
    for r in recs:
        top = r["decks"][r["roles"]["top"]]
        group = "multi" if len(top["built"][0]) >= 3 else "two" if len(top["built"][0]) == 2 else None
        if group is None or want[group] <= 0:
            continue
        app = apps[r["half"]]
        deck = app.deck(top["cards"])
        if deck is None:
            skipped["card not in the data"] += 1
            continue
        slots = [dict(c, count=1) for c in deck for _ in range(int(c["count"]))]
        if len(slots) != 40:
            skipped["not 40 cards"] += 1
            continue
        want[group] -= 1
        names = {c["name"] for c in basic_cards.values()}
        left = {n: k - top["cards"].get(n, 0) for n, k in r["pool"].items() if n not in names}
        pool = []
        for n, k in left.items():
            got = app.deck({n: k}) if k > 0 else []
            if got is None:
                skipped["spare card not in the data"] += 1
            pool += got or []
        spare = [dict(c, count=1) for c in pool for _ in range(int(c["count"]))
                 if "Land" in c["types"] and not is_basic(c, {0: n for n in names})
                 and "Basic" not in c["types"]]
        a = bench.arrays(slots)
        need = int(np.bitwise_or.reduce(a.pips[~a.is_land].ravel())) if (~a.is_land).any() else 0
        colors = [c for c in "WUBRG" if need & sim.COLOR_BITS[c]]

        t0 = time.perf_counter()
        decks, tried = {"M0": slots}, {}
        decks["M1"], tried["M1"] = improve(bench, slots, colors, basic_cards, None)
        t1 = time.perf_counter()
        decks["M2"], tried["M2"] = improve(bench, slots, colors, basic_cards, spare)
        t2 = time.perf_counter()
        row = {"group": group, "spare": len(spare), "tried": tried,
               "seconds": [t1 - t0, t2 - t1], "lands": {m: lands_of(s) for m, s in decks.items()},
               "stats": {}}
        for m, s in decks.items():
            same = next((k for k in row["stats"] if row["lands"][k] == row["lands"][m]), None)
            if same:
                row["stats"][m] = row["stats"][same]
                continue
            st = sim.simulate_deck(s, iterations=TEST_HANDS, seed=TEST_SEED)
            row["stats"][m] = [float(st[k]) for k in STATS] + bench.shares(s, TEST_HANDS, TEST_SEED)
        rows.append(row)
        if not any(v > 0 for v in want.values()):
            break
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": code, "rows": rows, "skipped": skipped}, f)
    print(f"{code}: {len(rows)} decks, still wanted {want}, skipped {skipped}")


def mean(x):
    """(mean, SE, n)."""
    v = np.asarray(x, dtype=float)
    if not len(v):
        return float("nan"), float("nan"), 0
    return float(v.mean()), float(v.std(ddof=1) / len(v) ** 0.5) if len(v) > 1 else 0.0, len(v)


def over_sets(rows):
    """Equal weight over the sets that have at least 30 decks."""
    rows = [r for r in rows if r[2] >= 30]
    if not rows:
        return float("nan"), float("nan"), 0
    return (float(np.mean([r[0] for r in rows])),
            float(sum(r[1] ** 2 for r in rows) ** 0.5 / len(rows)), sum(r[2] for r in rows))


def change(rows, head, base, i):
    """Head minus base on reading i, paired by deck."""
    pairs = [(r["stats"][head][i], r["stats"][base][i]) for r in rows]
    return mean([h - b for h, b in pairs if h is not None and b is not None])


def verdict(read):
    """read[(group, head, base)][reading] = (mean, SE, n). {variant: {part: passes}} and the choice."""
    parts = {}
    for m in VARIANTS:
        g = read["multi", m, "M0"]
        t = read["two", m, "M0"]
        x = g["cast_t3"]
        parts[m] = {
            f"multicolor turn-3 castability at least +{GAIN}, 3 SEs": x[0] >= GAIN and x[0] >= 3 * x[1],
            f"no other reading worse by more than {LOSS}": (
                all(g[k][0] >= -LOSS for k in ("cast_t2", "cast_t4", "curve_out") + OWN)
                and g["color_screw_t3"][0] <= LOSS),
            f"two-color turn-3 castability at most {TWO_LOSS} lower": t["cast_t3"][0] >= -TWO_LOSS,
        }
    ok = {m: all(p.values()) for m, p in parts.items()}
    extra = read["multi", "M2", "M1"]["cast_t3"]
    if ok["M2"] and (not ok["M1"] or (extra[0] >= M2_EXTRA and extra[0] >= 3 * extra[1])):
        return parts, "M2"
    return parts, "M1" if ok["M1"] else None


def report(args):
    sets = {}
    for p in sorted(glob.glob(os.path.join(args.results, "*.json"))):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d["rows"]
    assert len(sets) == SETS, sorted(sets)
    readings = STATS + OWN
    P, rep = print, {"sets": {}, "read": {}}
    P("# Better lands with the spells and land count fixed\n")
    read = {}
    for group, title in (("multi", "Three or more colors"), ("two", "Two colors")):
        for head, base in (("M1", "M0"), ("M2", "M0"), ("M2", "M1")):
            P(f"## {title}: {head} − {base}, points (SE)\n")
            P("| set | decks | lands changed | " + " | ".join(readings) + " |\n|---|---|---|" + "---|" * len(readings))
            per = {}
            for s, rows in sets.items():
                rows = [r for r in rows if r["group"] == group]
                if not rows:
                    continue
                per[s] = [change(rows, head, base, i) for i in range(len(readings))]
                moved = np.mean([r["lands"][head] != r["lands"][base] for r in rows])
                small = " (too few, left out)" if len(rows) < 30 else ""
                P(f"| {s}{small} | {len(rows)} | {moved:.0%} | " + " | ".join(
                    f"{m:+.2f} ({e:.2f})" for m, e, _ in per[s]) + " |")
            # A set counts by its decks, not by how many hold a reading
            big = [s for s in per if sum(r["group"] == group for r in sets[s]) >= 30]
            allr = {k: over_sets([per[s][i] for s in big]) for i, k in enumerate(readings)}
            read[group, head, base] = allr
            n = sum(sum(r["group"] == group for r in sets[s]) for s in big)
            P(f"| **{len(big)} sets** | {n} | | " + " | ".join(
                f"**{allr[k][0]:+.2f} ({allr[k][1]:.2f})**" for k in readings) + " |\n")
            rep["read"][f"{group} {head}-{base}"] = allr
            rep["sets"][f"{group} {head}-{base}"] = per

    P("## Current level and what changes\n")
    for group in ("multi", "two"):
        rows = [r for v in sets.values() for r in v if r["group"] == group]
        lvl = [mean([r["stats"]["M0"][i] for r in rows if r["stats"]["M0"][i] is not None])[0] for i in range(len(readings))]
        P(f"- **{group}**, M0: " + ", ".join(f"{k} {v:.1f}" for k, v in zip(readings, lvl)))
        for m in VARIANTS:
            moved = [sum(max(0, r["lands"][m].get(k, 0) - r["lands"]["M0"].get(k, 0)) for k in r["lands"][m]) for r in rows]
            basics = {"Plains", "Island", "Swamp", "Mountain", "Forest"}
            nb = [sum(v for k, v in r["lands"][m].items() if k not in basics)
                  - sum(v for k, v in r["lands"]["M0"].items() if k not in basics) for r in rows]
            sec = [r["seconds"][VARIANTS.index(m)] for r in rows]
            P(f"  - {m}: {np.mean(moved):.2f} lands changed a deck, nonbasics {np.mean(nb):+.2f}, "
              f"{np.mean([r['tried'][m] for r in rows]):.0f} decks tried, median {np.median(sec):.2f} s")
    parts, pick = verdict(read)
    P("\n## Rule\n\n| part | M1 | M2 |\n|---|---|---|")
    for k in parts["M1"]:
        P(f"| {k} | " + " | ".join("yes" if parts[m][k] else "**no**" for m in VARIANTS) + " |")
    P(f"\n**Verdict:** {pick + ' goes on to the outcome check' if pick else 'keep the current allocator (M0)'}")
    rep["parts"], rep["pick"] = parts, pick
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)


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
    args = ap.parse_args(argv)
    (one_set if args.cmd == "set" else report)(args)


if __name__ == "__main__":
    main()
