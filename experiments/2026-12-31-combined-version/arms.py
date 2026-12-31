"""The advisors compared (PROTOCOL.md). The environment's SET says which set is drafted. The changes are the last experiment's own."""

import importlib.util
import os

LAST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-12-30-open-questions", "arms.py")
_spec = importlib.util.spec_from_file_location("open_questions_arms", LAST)  # by path: it is called arms too
last = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(last)
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

DRAFTS = 1000
LEAN = {**last.NO_RECENCY, **last.NO_STANDOUT}
HALF = last.corrected("half", 0.5)


def leaner(arm, name):
    return Arm(name, draft=Variant(settings=LEAN, call=arm.draft.call), deck=Variant(settings=LEAN, call=arm.deck.call))


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(last.SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        last.without("lean", LEAN),
        HALF,
        leaner(HALF, "combined"),
        Arm("gihwr-only", draft=Variant(call=last.win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in combined_version_report.py
)
