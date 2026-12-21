"""TDM and SNC on fresh pools, where real results sided with bestC+: the
judges' part of the rule (PROTOCOL.md, Rule)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arms import ARMS, PRIMARY, SIZES  # noqa: E402
from experiment import Experiment, Rule  # noqa: E402

EXPERIMENT = Experiment(
    on="pools",
    units={s: SIZES[s] for s in PRIMARY},
    arms=ARMS,
    rules=(
        Rule("C", at_least=0.25, ses=3),
        Rule("D", at_least=0.10, ses=3),
    ),
)
