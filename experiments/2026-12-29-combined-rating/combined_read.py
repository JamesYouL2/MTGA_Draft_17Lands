"""What a set's own game results say the arms' decks are worth, by graders that see all the arms use (PROTOCOL.md).

Same arguments and method as ../2026-12-29-one-rating/one_read.py. Facts and names have two more deck facts, the mean drawn gap and
opening gap of the deck's spells. Luck expects a spell's worth from both gaps too, beside GIH WR, color and rarity.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-one-rating"))
sys.path.insert(0, HERE)
import one_read  # noqa: E402
import rates  # noqa: E402

lean_read, set_read = one_read.lean_read, one_read.set_read
PAIRS = (("fit", "shipped"), ("fit-kinds", "fit"), ("fit-kinds-gaps", "fit-kinds"), ("fit-trios", "fit"), ("fit-kinds", "shipped"),
         ("fit-kinds-gaps", "shipped"), ("fit-kinds-gaps", "fit"), ("gihwr-only", "shipped"))
one_read.PAIRS = lean_read.PAIRS = set_read.PAIRS = PAIRS
FITS, GAPS = one_read.KINDS, ("drawn_gap", "opening_gap")
one_read.KINDS = FITS + GAPS
BASE_READY, BASE_LUCK, BASE_KINDS = one_read.ready, one_read.luck_reading, lean_read.kinds


def ready(names):
    fits_ready(names)
    for h, cards in one_read.RATINGS.items():
        by = {}
        for n, g in rates.gaps(cards).items():
            for k in (n.split(" // ")[0], n):
                by.setdefault(k, g)
        rows = np.array([by.get(n, by.get(n.split(" // ")[0], (0.0, 0.0))) for n in names])
        for j, k in enumerate(GAPS):  # the same in every pair
            one_read.TABLES[h, k] = np.repeat(rows[:, [j]], len(one_read.pair_fit.PAIRS) + 1, axis=1)


def fits_ready(names):
    one_read.KINDS = FITS
    try:
        BASE_READY(names)
    finally:
        one_read.KINDS = FITS + GAPS


def luck_reading(units, prep, ratings):
    by = {}
    for cards in ratings.values():
        g = rates.gaps(cards)
        by.update({id(c): list(g.get(c["name"], (0.0, 0.0))) for c in cards})
    one_read.KINDS, lean_read.kinds = FITS, lambda c: BASE_KINDS(c) + by[id(c)]
    try:
        return BASE_LUCK(units, prep, ratings)
    finally:
        one_read.KINDS, lean_read.kinds = FITS + GAPS, BASE_KINDS


one_read.ready = ready
lean_read.luck_reading = luck_reading

if __name__ == "__main__":
    one_read.main()
