"""The advisors compared (PROTOCOL.md). The environment's SET says which set is drafted.

Each arm but the last adds one thing to another: fit to the pair in the deck score, fit from three-color decks too, win rates
corrected for color and rarity, and the drawn and opening gaps in that correction.
"""

import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rates  # noqa: E402


def load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", folder, "arms.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


one = load("one_rating_arms", "2026-12-29-one-rating")
Arm, Experiment, Rule, Variant = one.Arm, one.Experiment, one.Rule, one.Variant
SETS, DRAFTS = one.SETS, one.DRAFTS
TWINS = {}


def twin(app, kind):
    """The app on corrected win rates."""
    if (id(app), kind) not in TWINS:
        from src.set_metrics import SetMetrics

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "dataset.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(app.dataset._dataset, f)
            t = type(app)(path)
        rates.correct(list(t.dataset.get_card_ratings().values()), rates.amounts(kind, os.environ["SET"]))
        t.metrics = SetMetrics(t.dataset)
        TWINS[id(app), kind] = (t, app)  # keep app: its id must stay its own
    return TWINS[id(app), kind][0]


def corrected(name, kind, base):
    """Another arm's advisor and deck, on corrected win rates."""
    def advise(app, pack, pool, pack_no, pick_no):
        t = twin(app, kind)
        return base.draft.call(t, *(t.cards([c["name"] for c in cards]) for cards in (pack, pool)), pack_no, pick_no)

    def deck(app, pool):
        t = twin(app, kind)
        return base.deck.call(t, t.cards([c["name"] for c in pool]))

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


FIT = one.arm("fit", one.pair_fit.fit, False)
EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        FIT,
        one.arm("fit-trios", one.one_fit.trio_fit, False),
        corrected("fit-kinds", "kinds", FIT),
        corrected("fit-kinds-gaps", "gaps", FIT),
        Arm("gihwr-only", draft=Variant(call=one.full.win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in combined_report.py
)
