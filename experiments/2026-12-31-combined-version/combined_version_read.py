"""What a set's own game results say the arms' decks are worth: ../2026-12-30-open-questions/open_read.py on this experiment's arms."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-30-open-questions"))
import open_read  # noqa: E402

PAIRS = (("combined", "shipped"), ("combined", "half"), ("lean", "shipped"), ("half", "shipped"), ("gihwr-only", "shipped"))
for module in (open_read, open_read.one_read, open_read.lean_read, open_read.set_read):
    module.PAIRS = PAIRS

if __name__ == "__main__":
    open_read.main()
