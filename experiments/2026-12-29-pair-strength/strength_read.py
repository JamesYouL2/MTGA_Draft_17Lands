"""What a set's own game results say the arms' decks are worth: ../2026-12-29-pair-value/pair_read.py on these arms."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
import pair_read  # noqa: E402

PAIRS = (("fit-55", "shipped"), ("fit-35", "shipped"), ("fit-75", "shipped"), ("fit-35", "fit-55"), ("fit-75", "fit-55"),
         ("gihwr-only", "shipped"))
pair_read.PAIRS = pair_read.lean_read.PAIRS = pair_read.set_read.PAIRS = PAIRS

if __name__ == "__main__":
    pair_read.main()
