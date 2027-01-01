"""The drafters compared (PROTOCOL.md). The environment's MANA is the set's mana.json, from mana_fit.py."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for path in (("..", "..", "Tools", "Experiments"), ("..", "2026-12-30-open-questions"), (".",)):
    sys.path.insert(0, os.path.join(HERE, *path))
import drafter  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("KTK", "SNC", "TDM")
DRAFTS = 1500


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        *(Arm(m, draft=Variant(call=drafter.advisor(m)), deck=Variant(call=drafter.builder(m))) for m in drafter.MODES),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in three_report.py
)
