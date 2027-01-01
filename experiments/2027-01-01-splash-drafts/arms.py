"""The app as shipped, and with the lower splash charges in everything that reads the deck score: picks and decks (PROTOCOL.md)."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule, Variant, applied  # noqa: E402

_spec = importlib.util.spec_from_file_location("splash_refit_arms", os.path.join(HERE, "..", "2027-01-01-splash-refit", "arms.py"))
refit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(refit)
DRAFTS = 1000


def charged():
    """The deck score with the new charges. They are three numbers of its weights, as a port would have them."""
    from src.advisor.deck_scorer import WEIGHTS

    if any(WEIGHTS[k] != v for k, v in refit.SHIPPED.items()):
        raise SystemExit("the deck score isn't as this experiment expects it")
    return applied({"src.advisor.deck_scorer.WEIGHTS": {**WEIGHTS, **refit.REFIT}})


def advise(app, pack, pool, pack_no, pick_no):
    with charged():
        return app.advise(pack, pool, pack_no, pick_no)


def deck(app, pool):
    with charged():
        return app.build(pool)


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(refit.build.SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        Arm("everywhere", draft=Variant(call=advise), deck=Variant(call=deck)),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in drafts_report.py
)
