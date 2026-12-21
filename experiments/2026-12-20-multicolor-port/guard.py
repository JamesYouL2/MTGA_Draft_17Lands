"""The other sets with fresh pools: no harm (PROTOCOL.md, Rule)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arms import ARMS, GUARD, SIZES  # noqa: E402
from experiment import Experiment, Rule  # noqa: E402

MARGIN = -0.10

EXPERIMENT = Experiment(
    on="pools",
    units={s: SIZES[s] for s in GUARD},
    arms=ARMS,
    rules=(Rule("C", above=MARGIN), Rule("D", above=MARGIN)),
)
