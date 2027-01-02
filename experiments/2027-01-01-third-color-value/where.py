"""Which drafts lose: value_read.py's readings of each draft, split by the deck that "priced" ended with. Shown after the verdict, not registered.

    python where.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-*.json.gz --out where/KTK.json
"""

import argparse
import json

import numpy as np
import value_read

set_read = value_read.drafts_read.three_read.set_read
PAIR = ("priced", "builds")
CALLS, SEEN = [], {}
reading, simulated = set_read.reading, set_read.simulated


def each(parts):
    CALLS.append(np.concatenate([100 * p * (1 - p) * (z @ b) for z, b, V, p in parts]) if len(parts) == 2 else None)
    return reading(parts)


def kept(D, apps, units, deck_facts):
    out = simulated(D, apps, units, deck_facts)
    SEEN.update(units=units, sims=out, names=D.names)
    return out


set_read.reading, set_read.simulated = each, kept


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a, _ = ap.parse_known_args()
    value_read.drafts_read.main()
    units, sims, n = SEEN["units"], SEEN["sims"], len(value_read.PAIRS)
    ok = [i for i in range(len(units)) if all(s[i] is not None for s in sims.values())]
    order = [i for h in (1, 2) for i in ok if set_read.half(units[i][0]) == h]
    at, j = value_read.PAIRS.index(PAIR), SEEN["names"].index("off2_spells")
    facts, names = (CALLS[k * 4 * n + at] for k in (0, 1))   # a grader makes 4n calls: with players, without, and each half apart
    luck = value_read.drafts_read.three_read.EACH[" - ".join(PAIR)]
    rows = []
    for k, i in enumerate(order):
        u, arms = units[i]
        new, old = arms[PAIR[0]], arms[PAIR[1]]
        moved = sum(max(0, c - old["pool"].get(x, 0)) for x, c in new["pool"].items())
        rows.append([float(sims[PAIR[0]][i][0][j]), float(sims[PAIR[1]][i][0][j]), int(new["cards"] != old["cards"]), moved,
                     float(facts[k]), float(names[k]), luck[u][0], luck[u][1]])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"columns": ["off new", "off old", "differs", "other cards in the pool", "facts", "names", "luck", "stranded"], "rows": rows}, f)


if __name__ == "__main__":
    main()
