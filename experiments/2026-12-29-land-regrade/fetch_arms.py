"""The app at --src as it is, under a name for each copy: lab.py build --arms pr --src PR_COPY."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule
EXPERIMENT = Experiment(on="drafts", units={"SNC": 500}, arms=(Arm("pr"), Arm("fetch")), rules=(Rule("C", at_least=0.0),))
