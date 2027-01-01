"""The advisor and Suggest Deck of 4.42 with the lower splash charges, with three-color decks among those they try, and with the chance that the
final deck casts a card in place of the fixed off-color penalty, and with a cheap third color (PROTOCOL.md)."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
sys.path.insert(0, HERE)
import fast  # noqa: E402
import lanes  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant, applied  # noqa: E402

_spec = importlib.util.spec_from_file_location("more_families_arms", os.path.join(HERE, "..", "2027-01-01-more-families", "arms.py"))
more = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(more)
THREE, DRAFTS = ("KTK", "SNC", "TDM"), 1000
CHEAP = 0.5   # deck score points for a third main color, in place of 3.3: what the luck grader asks (PROTOCOL.md)
WHICH = more.every
FAST = not os.environ.get("SLOW")   # the same picks either way (tests)


def tried(app, own, which):
    """draft_builds() as a port would have it: the app's own builds, then one for each family of three colors."""
    def draft_builds(pool, metrics, tier_data=None):
        from src.advisor import builds

        made, n = own(pool, metrics, tier_data), len(builds.single_copies(pool))
        for colors, main in more.simple(which)(app, pool, metrics, tier_data):
            if main and len(lanes.colors_of(main)) == 3:  # with fewer it's a pair's deck, and the app has those
                context = builds.BuildContext(tuple(colors), (), n)
                score, notes = context.score(main, metrics, tier_data)
                made.append(builds.Build(FAMILY, main, context, score, notes))
        return made

    return draft_builds


FAMILY = "three colors"


def modeled(self, card, pack):
    """The castability multiplier: the chance that the deck this pool ends as can cast the card. In place of 0.3 outside the top two colors."""
    if "Land" in card.get("types", []):
        return 1.0, ""
    if not hasattr(self, "_lanes"):
        self._lanes = lanes.load()
    return lanes.castable(card, self.pool, self.metrics, self._lanes), ""


def settings(app, families, penalty=False, price=None):
    from src.advisor import builds, deck_scorer

    weights = deck_scorer.WEIGHTS
    if any(weights[k] != v for k, v in more.refit.SHIPPED.items()):
        raise SystemExit("the deck score isn't as this experiment expects it")
    out = {"src.advisor.deck_scorer.WEIGHTS": {**weights, **more.refit.REFIT, **({} if price is None else {"three_colors": -price})}}
    if families:
        made = tried(app, builds.draft_builds, families)
        out |= {f"src.advisor.{m}.draft_builds": made for m in ("deck_builder", "deck_value")}
    if penalty:
        out["src.advisor.engine.DraftAdvisor._calculate_castability_v5"] = modeled
    return out


def arm(name, families=None, penalty=False, price=None):
    def advise(app, pack, pool, pack_no, pick_no):
        with applied(fast.settings((families is not None, price)) if FAST else {}), applied(settings(app, families, penalty, price)):
            return app.advise(pack, pool, pack_no, pick_no)

    def deck(app, pool):
        with applied(settings(app, families, price=price)):
            return app.build(pool)

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(more.third.build.SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        arm("builds", WHICH),
        arm("modeled", WHICH, penalty=True),
        arm("cheap", WHICH, penalty=True, price=CHEAP),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in picks_report.py
)
