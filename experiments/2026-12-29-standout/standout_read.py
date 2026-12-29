"""What a set's own game results say the arms' decks are worth: ../2026-12-29-lean-and-rarity/lean_read.py on these arms."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-lean-and-rarity"))
import lean_read  # noqa: E402

PAIRS = (("no-bonus", "shipped"), ("double-bonus", "shipped"), ("gihwr-only", "shipped"))
lean_read.PAIRS = lean_read.set_read.PAIRS = PAIRS

if __name__ == "__main__":
    lean_read.main()
