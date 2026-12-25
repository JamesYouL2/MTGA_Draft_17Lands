"""The stack in simulated drafts (PROTOCOL.md). Each arm is built by its own copy of
the app, so its picks and its deck both come from it."""

import os

from experiment import Arm, Experiment, Rule

SETS = os.environ.get("STACK_SETS", "BLB DFT DMU DSK EOE FDN FIN FRA HOB KTK LTR MSH NEO OTJ SNC SOS TDM TLA TMT").split()
EXPERIMENT = Experiment(
    on="drafts", units={s: int(os.environ.get("STACK_DRAFTS", 500)) for s in SETS}, each_set=False, rules=(Rule("C", above=-0.05),),
    arms=tuple(Arm(a) for a in ("base", "splash", "splash+soup", "splash+soup+rare")))
