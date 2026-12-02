"""The deck-value wiring's land check (wiring/LANDS.md).

    python land_report.py RESULTS [--old OLD] [--json out.json]

RESULTS holds land_decomp.py's main.json and wiring.json per set (any depth,
merged over parts) and fold_ratings.py's land-counts-B.json.gz per set, in a
folder named for the set or beside a results file for it. OLD, optional, holds
run 46734820138's results: the report then checks that this run's decks and
grades are the same.

Each nonbasic land in a simulated deck gets a credit in win-rate points: the
chance a copy is seen in a game, times its draw effect (IWD) less the draw
effect of the deck's basic lands, both on half B, in decks of the same colors
with no splash. A deck's land credit is the sum over its copies. The primary
credits decks of one or two colors, where the deck score gives lands nothing.
"""

import argparse
import glob
import gzip
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from p3_report import combine, fmt, load  # noqa: E402

MAIN, HEAD = "main", "wiring"
ALL = "All Decks"
TWO_COLORS = "2c"  # fold_ratings.land_counts: two-color decks with no splash
MIN_SEEN = 500  # copies in hand, as holdout.MIN_SAMPLES rates a card
BASICS = {"W": "Plains", "U": "Island", "B": "Swamp", "R": "Mountain", "G": "Forest"}
ORDER = "WUBRG"


def load_counts(root):
    """{set: {colors: {front-face name: [in hand, won, not drawn, won]}}}."""
    out = {}
    for path in glob.glob(os.path.join(root, "**", "land-counts-B.json.gz"), recursive=True):
        code = os.path.basename(os.path.dirname(path))
        with gzip.open(path, "rt", encoding="utf-8") as f:
            out[code] = json.load(f)
    return out


class Lands:
    """Draw effects of one set's lands on half B."""

    def __init__(self, counts):
        self.counts = counts
        self.missing = Counter()

    def _effect(self, group, names):
        """(chance a copy is seen, IWD in points) pooled over names, or None."""
        s = sw = u = uw = 0
        for n in names:
            c = self.counts.get(group, {}).get(n)
            if c:
                s, sw, u, uw = s + c[0], sw + c[1], u + c[2], uw + c[3]
        if s < MIN_SEEN or not u:
            return None
        return s / (s + u), 100.0 * (sw / s - uw / u)

    def credit(self, name, colors):
        """Points one copy of the land adds to a deck of colors, or None if unrated."""
        front = name.split(" // ")[0]
        key = "".join(sorted(set(colors), key=ORDER.index))
        basics = [BASICS[c] for c in key if c in BASICS]
        # One or two colors: that group, then two-color decks with no splash,
        # never groups with splash decks in them. More colors (the secondary
        # reading only): that group, then every deck.
        groups = (key, TWO_COLORS) if len(key) == 2 else (key,) if len(key) < 2 else (key, ALL)
        for group in groups:
            land, basic = self._effect(group, [front]), self._effect(group, basics)
            if land and basic:
                return land[0] * (land[1] - basic[1])
        self.missing[name] += 1
        return None


def land_credit(d, lands, max_colors):
    """(credit, copies credited) of the draft's simulated deck."""
    p = d["sim"].get("parts") or {}
    colors = p.get("deck_colors") or []
    if max_colors and len(colors) > max_colors:
        return 0.0, 0
    total, copies = 0.0, 0
    for entry in p.get("lands", []):
        count, name = entry.split(" ", 1)
        c = lands.credit(name, colors)
        if c is not None:
            total += int(count) * c
            copies += int(count)
    return total, copies


def judged(sets):
    """{set: [(main draft, wiring draft)]} where both decks were judged on half B."""
    out = {}
    for code, lab in sorted(sets.items()):
        pairs = []
        for i, m in lab.get(MAIN, {}).items():
            h = lab.get(HEAD, {}).get(i)
            if not (h and h.get("sim") and m.get("sim")):
                continue
            if (m["sim"].get("parts") or {}).get("judge_win") is None:
                continue
            if (h["sim"].get("parts") or {}).get("judge_win") is None:
                continue
            pairs.append((m, h))
        out[code] = pairs
    return out


def per_set(pairs, get):
    return {code: np.array([get(h) - get(m) for m, h in ps], dtype=float) for code, ps in pairs.items()}


def mean_of(pairs, get, which):
    vals = [get(p[which]) for ps in pairs.values() for p in ps]
    return float(np.mean(vals)) if vals else float("nan")


def reproduction(sets, old_root):
    """Share of drafts whose deck grade on half B matches run 46734820138's, per head."""
    old, _ = load(old_root)
    out = {}
    for head in (MAIN, HEAD):
        same = total = 0
        for code, lab in sets.items():
            for i, d in lab.get(head, {}).items():
                o = old.get(code, {}).get(head, {}).get(i)
                if not o or not o.get("sim") or not d.get("sim"):
                    continue
                total += 1
                a = (d["sim"].get("parts") or {}).get("judge_win")
                b = (o["sim"].get("parts") or {}).get("judge_win")
                same += a == b and d["sim"]["win"] == o["sim"]["win"]
        out[head] = (same, total)
    return out


def decide(adjusted, cost, gain):
    """LANDS.md's reading."""
    m, se = adjusted
    if m / se < 2 or cost <= -0.5 * gain:
        return "land term needed"
    if m / se >= 3 and abs(cost) < 0.25 * gain:
        return "land cost small"
    return "mixed"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("results")
    ap.add_argument("--old")
    ap.add_argument("--json")
    args = ap.parse_args(argv)

    sets, seconds = load(args.results)
    counts = load_counts(args.results)
    lands = {code: Lands(counts.get(code, {})) for code in sets}
    no_counts = sorted(c for c in sets if c not in counts)
    pairs = judged(sets)
    pairs = {c: ps for c, ps in pairs.items() if ps and c in counts}
    if not pairs:
        raise SystemExit("No set has both heads judged and land counts: no reading.")

    def code_of(d):
        return d["_set"]

    for code, ps in pairs.items():
        for m, h in ps:
            m["_set"] = h["_set"] = code

    jw = lambda d: d["sim"]["parts"]["judge_win"]
    credit2 = lambda d: land_credit(d, lands[code_of(d)], 2)[0]
    credit_all = lambda d: land_credit(d, lands[code_of(d)], 0)[0]

    gain = combine(per_set(pairs, jw))
    cost = combine(per_set(pairs, credit2))
    cost_all = combine(per_set(pairs, credit_all))
    adjusted = combine(per_set(pairs, lambda d: jw(d) + credit2(d)))
    adjusted_all = combine(per_set(pairs, lambda d: jw(d) + credit_all(d)))
    reading = decide(adjusted, cost[0], gain[0])

    print("# Deck value wiring: the land check (LANDS.md)\n")
    print(f"{len(pairs)} sets, {sum(len(p) for p in pairs.values())} drafts judged for both heads. "
          "Process hours: " + ", ".join(f"{h} {s / 3600:.1f}" for h, s in sorted(seconds.items())) + ".")
    if no_counts:
        print(f"Sets without land counts, left out: {', '.join(no_counts)}.")
    print()
    print("| reading | wiring minus main, win-rate points (SE) |\n|---|---|")
    print(f"| deck win rate on half B (this run) | {fmt(*gain)} |")
    print(f"| land credit, decks of one or two colors | {fmt(*cost)} |")
    print(f"| **primary: deck win rate plus land credit** | **{fmt(*adjusted)}** |")
    print(f"| land credit, every deck | {fmt(*cost_all)} |")
    print(f"| deck win rate plus land credit, every deck | {fmt(*adjusted_all)} |")
    share = cost[0] / gain[0] if gain[0] else float("nan")
    print(f"\nThe land credit moves the deck win-rate gain by {share:+.0%} "
          "(negative: the wiring's decks lose land value).\n")
    print(f"**Reading: {reading}.**\n")

    rows = {}
    for head, which in ((MAIN, 0), (HEAD, 1)):
        rows[head] = {
            "pool nonbasic lands": mean_of(pairs, lambda d: len((d["sim"]["parts"]).get("pool_lands", [])), which),
            "deck nonbasic lands (copies)": mean_of(
                pairs, lambda d: sum(int(e.split(" ", 1)[0]) for e in d["sim"]["parts"].get("lands", [])), which),
            "decks of 3+ colors": mean_of(pairs, lambda d: len(d["sim"]["parts"].get("deck_colors") or []) > 2, which),
            "land credit, 1-2 colors": mean_of(pairs, credit2, which),
            "land credit, every deck": mean_of(pairs, credit_all, which),
        }
    print("| per draft (mean) | main | wiring |\n|---|---|---|")
    for k in rows[MAIN]:
        print(f"| {k} | {rows[MAIN][k]:.3f} | {rows[HEAD][k]:.3f} |")
    print()

    # The lands main's decks played that the wiring's didn't, and what each is worth.
    gone, worth = Counter(), {}
    for code, ps in pairs.items():
        for m, h in ps:
            mine = Counter({e.split(" ", 1)[1]: int(e.split(" ", 1)[0]) for e in m["sim"]["parts"].get("lands", [])})
            theirs = Counter({e.split(" ", 1)[1]: int(e.split(" ", 1)[0]) for e in h["sim"]["parts"].get("lands", [])})
            for name, n in (mine - theirs).items():
                gone[(code, name)] += n
                worth[(code, name)] = lands[code].credit(name, m["sim"]["parts"].get("deck_colors") or [])
    print("Lands main's decks played more often than the wiring's (copies over all drafts), "
          "with the credit per copy in main's deck colors:\n")
    print("| set | land | copies | credit per copy |\n|---|---|---|---|")
    for (code, name), n in gone.most_common(15):
        w = worth[(code, name)]
        print(f"| {code} | {name} | {n} | {'unrated' if w is None else f'{w:+.3f}'} |")
    print()

    missing = sum((l.missing for l in lands.values()), Counter())
    print(f"Land copies left uncredited (under {MIN_SEEN} copies in hand on half B): "
          f"{sum(missing.values())} lookups over {len(missing)} lands.\n")

    rep = {"gain": gain, "cost_2": cost, "cost_all": cost_all, "adjusted": adjusted,
           "adjusted_all": adjusted_all, "reading": reading, "rows": rows}
    if args.old:
        rep["reproduction"] = repro = reproduction(sets, args.old)
        print("Same deck and grades as run 46734820138: " + ", ".join(
            f"{h} {s}/{t}" for h, (s, t) in repro.items()) + ".\n")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)


if __name__ == "__main__":
    main()
