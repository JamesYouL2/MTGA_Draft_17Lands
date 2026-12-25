"""The stack on fresh real pools (PROTOCOL.md). verdict.py reads the rules."""

import os

from experiment import Arm, Experiment, Rule

SETS = os.environ.get("STACK_SETS", "BLB DFT DMU DSK EOE FDN FIN FRA HOB KTK LTR MSH NEO OTJ SNC SOS TDM TLA TMT").split()
EXPERIMENT = Experiment(
    on="pools", units={s: int(os.environ.get("STACK_POOLS", 5000)) for s in SETS}, each_set=False, rules=(Rule("C", above=-0.05),),
    arms=tuple(Arm(a) for a in ("base", "splash", "splash+soup", "splash+soup+rare", "splash+rare", "best-card-out")))
