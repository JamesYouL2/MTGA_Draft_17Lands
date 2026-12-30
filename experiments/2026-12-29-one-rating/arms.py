"""The advisors compared (PROTOCOL.md): fit in the deck score alone, or one card rating in every step.

One rating: a card in a deck of a color pair is rated at its overall GIH WR plus 0.55 of its fit to the pair. The steps are the card's
own score, value to the deck, the choice of a deck's cards, and the score of finished decks.
"""

import contextlib
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = os.path.join(HERE, "..", "2026-12-29-pair-value")
sys.path.insert(0, HERE)
sys.path.insert(0, FULL)
import one_fit  # noqa: E402

_spec = importlib.util.spec_from_file_location("pair_value_arms", os.path.join(FULL, "arms.py"))
full = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(full)
Arm, Experiment, Rule, Variant, pair_fit = full.Arm, full.Experiment, full.Rule, full.Variant, full.pair_fit

SETS, DRAFTS, WEIGHT = full.SETS, full.DRAFTS, 0.55


@contextlib.contextmanager
def one_rating(fits):
    """A card's own score and the choice of a deck's cards, on overall GIH WR plus fit. A card without an overall rate is as shipped."""
    from src.advisor import deck_builder, deck_scorer
    from src.advisor.engine import DraftAdvisor
    from src.card_utils import overall_win_rate

    choose, own = deck_scorer.get_card_rating, DraftAdvisor._calculate_base_score
    extra = lambda card, colors: fits.get(card.get("name"), {}).get(pair_fit.in_order("".join(colors[:2])), 0.0)  # noqa: E731

    def rating(card, colors, metrics=None, tier_data=None):
        overall = overall_win_rate(card)
        if overall <= 30.0 or list(colors) == ["All Decks"]:
            return choose(card, colors, metrics, tier_data)
        return overall + extra(card, colors)

    def score(self, card):
        overall = overall_win_rate(card)
        return self._score_from_wr(overall + extra(card, self.main_colors)) if overall else own(self, card)

    deck_builder.get_card_rating = deck_scorer.get_card_rating = rating
    DraftAdvisor._calculate_base_score = score
    try:
        yield
    finally:
        deck_builder.get_card_rating = deck_scorer.get_card_rating = choose
        DraftAdvisor._calculate_base_score = own


def arm(name, kind, everywhere):
    made = {}

    def fits(app):
        if id(app) not in made:
            got = kind(app.dataset.get_card_ratings().values())
            made[id(app)] = ({n: {p: WEIGHT * x for p, x in by.items()} for n, by in got.items()}, app)  # keep app: its id must stay its own
        return made[id(app)][0]

    def steps(app):
        return one_rating(fits(app)) if everywhere else contextlib.nullcontext()

    def advise(app, pack, pool, pack_no, pick_no):
        with steps(app), full.valuing(fits(app)):
            return app.advise(pack, pool, pack_no, pick_no)

    def deck(app, pool):
        with steps(app), full.scoring(full.with_fit(fits(app))):
            return app.build(pool)

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(Arm("shipped"), arm("deck-score", pair_fit.fit, False), arm("one-rating", pair_fit.fit, True), arm("one-rating-trios", one_fit.trio_fit, True),
          Arm("gihwr-only", draft=Variant(call=full.win_rate_only))),  # known worse
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in one_report.py
)
