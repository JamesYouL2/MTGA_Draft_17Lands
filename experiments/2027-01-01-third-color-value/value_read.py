"""What a set's own game results say of the drafts: ../2027-01-01-splash-drafts/drafts_read.py on this experiment's arms, with the players' own decks.

    python value_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-*.json.gz --out read/KTK.json"""

import importlib.util
import os

_spec = importlib.util.spec_from_file_location("three_color_picks_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2027-01-01-three-color-picks", "picks_read.py"))
picks_read = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(picks_read)   # it counts the players' decks too
drafts_read = picks_read.drafts_read
# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
PAIRS = (("gihwr-only", "shipped"), ("builds", "shipped"), ("priced", "builds"), ("priced", "no-trio"), ("no-trio", "builds"), ("priced", "shipped"))
for module in drafts_read.MODULES:
    module.PAIRS = PAIRS

if __name__ == "__main__":
    drafts_read.main()
