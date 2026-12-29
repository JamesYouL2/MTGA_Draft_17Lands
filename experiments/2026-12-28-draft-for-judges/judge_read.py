"""What a set's own game results say the decks drafted for each judge are worth
(PROTOCOL.md). Same arguments and method as ../2026-12-28-set-facts/set_read.py.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-28-set-facts"))
import set_read  # noqa: E402

PAIRS = (("draft-C", "shipped"), ("draft-C+", "shipped"), ("draft-C+", "draft-C"), ("gihwr-only", "shipped"))
set_read.PAIRS = PAIRS

if __name__ == "__main__":
    set_read.main()
