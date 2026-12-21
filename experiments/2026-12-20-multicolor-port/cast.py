"""TDM and SNC with unused training drafts added: the simulator's part of the
rule (PROTOCOL.md, Rule)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arms import ARMS, CAST  # noqa: E402
from experiment import Experiment, Rule  # noqa: E402

EXPERIMENT = Experiment(
    on="pools",
    units=dict(CAST),
    arms=ARMS,
    rules=(
        Rule("cast_t3", above=-2, changed=True),
        Rule("color_screw_t3", below=2, changed=True),
    ),
)
