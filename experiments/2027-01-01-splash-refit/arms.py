"""Suggest Deck as shipped, and with the splash charges that the last run's break-even asks for (PROTOCOL.md)."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

_spec = importlib.util.spec_from_file_location("splash_build_arms", os.path.join(HERE, "..", "2027-01-01-splash-build", "arms.py"))
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)

SHIPPED = build.SPLASH_WEIGHTS
REFIT = {"splash": -1.1, "splash_spells": -0.3, "missing_fixing": -0.36}
FIXERS = {**SHIPPED, "missing_fixing": REFIT["missing_fixing"]}


def charging(charges, everywhere=False):
    """Suggest Deck with these charges for a splash. Three main colors keep theirs, unless everywhere: then a missing fixer costs them less too."""
    def deck(app, pool):
        from experiment import applied
        from src.advisor import deck_scorer

        weights, features = deck_scorer.WEIGHTS, deck_scorer.deck_features
        if any(weights[k] != v for k, v in SHIPPED.items()):
            raise SystemExit("the deck score isn't as this experiment expects it")

        def fewer(*args, **kwargs):
            got = features(*args, **kwargs)
            if got and (got["splash"] or everywhere):
                got["missing_fixing"] *= charges["missing_fixing"] / SHIPPED["missing_fixing"]
            return got

        with applied({"src.advisor.deck_scorer.WEIGHTS": {**weights, **{k: charges[k] for k in ("splash", "splash_spells")}},
                      "src.advisor.deck_scorer.deck_features": fewer}):
            return app.build(pool)

    return deck


EXPERIMENT = Experiment(
    on="pools",
    units=dict.fromkeys(build.SETS, 2500),
    arms=(
        Arm("shipped"),
        Arm("refit", deck=Variant(call=charging(REFIT))),
        Arm("everywhere", deck=Variant(call=charging(REFIT, everywhere=True))),
        Arm("fixers", deck=Variant(call=charging(FIXERS))),
        Arm("two", deck=Variant(call=build.two)),
        Arm("weaker", deck=Variant(call=build.weaker)),
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in refit_report.py
)
