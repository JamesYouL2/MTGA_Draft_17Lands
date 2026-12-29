"""The advisors compared (PROTOCOL.md): the deck score counts a card's fit to the build's pair at 0.35, 0.55 or 0.75 of a point.

Each strength is ../2026-12-29-pair-value/arms.py's "pair-picks-and-deck" with the fits scaled: in value to the deck while
drafting, and when Suggest Deck builds the deck.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = os.path.join(HERE, "..", "2026-12-29-pair-value")
sys.path.insert(0, FULL)
_spec = importlib.util.spec_from_file_location("pair_value_arms", os.path.join(FULL, "arms.py"))
full = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(full)
Arm, Experiment, Rule, Variant = full.Arm, full.Experiment, full.Rule, full.Variant

SETS, DRAFTS = full.SETS, full.DRAFTS
STRENGTHS = {"fit-35": 0.35, "fit-55": 0.55, "fit-75": 0.75}


def scaled(fits, strength):
    return {name: {pair: strength * x for pair, x in by.items()} for name, by in fits.items()}


def arm(name, strength):
    made = {}

    def fits(app):
        if id(app) not in made:
            made[id(app)] = (scaled(full.fits_of(app), strength), app)  # keep app: its id must stay its own
        return made[id(app)][0]

    def advise(app, pack, pool, pack_no, pick_no):
        with full.valuing(fits(app)):
            return app.advise(pack, pool, pack_no, pick_no)

    def deck(app, pool):
        with full.scoring(full.with_fit(fits(app))):
            return app.build(pool)

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(Arm("shipped"), *(arm(n, s) for n, s in STRENGTHS.items()),
          Arm("gihwr-only", draft=Variant(call=full.win_rate_only))),  # known worse
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in strength_report.py
)
