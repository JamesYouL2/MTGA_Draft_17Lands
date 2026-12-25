"""Deck rules on drafters' real pools (PROTOCOL.md). Each arm is built by its own copy
of the app (heads.py). verdict.py reads the rules; the one here only satisfies the kit."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from experiment import Arm, Experiment, Rule  # noqa: E402
from heads import HEADS  # noqa: E402

with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
    SIZES = json.load(f)["pools"]

EXPERIMENT = Experiment(on="pools", units=SIZES, each_set=False, rules=(Rule("C", above=0),),
                        arms=(Arm("base"), *(Arm(h) for h in HEADS)))
