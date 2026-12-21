"""Auto-Optimize pressed on the drafter's own deck (PROTOCOL.md, Rule 1)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arms import SIZES, arms  # noqa: E402
from experiment import Experiment, Rule  # noqa: E402
from presses import on_drafters  # noqa: E402

EXPERIMENT = Experiment(
    on="pools",
    units=SIZES,
    arms=arms(on_drafters),
    each_set=False,
    rules=(
        Rule("C", at_least=0.05, ses=3),
        Rule("C+", at_least=0.05, ses=3),
        Rule("D", above=0),
    ),
)
