import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import standout_read as R  # noqa: E402
import standout_report as P  # noqa: E402


class Metrics:
    def get_metrics(self, *_):
        return 55.0, 4.0


def scores(points=None):
    from src.advisor.engine import DraftAdvisor

    pack = [{"name": n, "colors": ["G"], "mana_cost": "{G}", "cmc": 1, "types": ["Creature"], "tags": [],
             "deck_colors": {"All Decks": {"gihwr": w}}} for n, w in (("Best", 63.0), ("Fair", 55.0), ("Poor", 53.0), ("Bad", 51.0))]
    weight, DraftAdvisor.DECK_VALUE_WEIGHT = DraftAdvisor.DECK_VALUE_WEIGHT, 0.0
    try:
        with A.standing_out(points) if points is not None else A.contextlib.nullcontext():
            return {r.card_name: r.contextual_score for r in DraftAdvisor(Metrics(), []).evaluate_pack(pack, 1)}
    finally:
        DraftAdvisor.DECK_VALUE_WEIGHT = weight


def test_ten_points_is_the_shipped_advisor():
    assert scores(10) == scores()


def test_only_the_standout_card_moves():
    none, one, two = scores(0), scores(), scores(20)
    assert none == {"Best": 80.0, "Fair": 50.0, "Poor": 42.5, "Bad": 35.0}
    assert one["Best"] > none["Best"] and {k: v for k, v in one.items() if k != "Best"} == {k: v for k, v in none.items() if k != "Best"}
    assert two["Best"] - none["Best"] == pytest.approx(2 * (one["Best"] - none["Best"]), abs=0.11)


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert R.lean_read.PAIRS is R.PAIRS and R.lean_read.set_read.PAIRS is R.PAIRS


@pytest.mark.parametrize("m,want", [
    ((0.0, 0.0, 0.0), "REMOVE IT"), ((-0.06, 0.1, -0.05), "REMOVE IT"), ((-0.2, -0.12, 0.0), "KEEP IT"),
    ((-0.2, 0.0, 0.0), "NOT SETTLED, SO KEEP IT"), ((0.2, 0.2, 0.2), "REMOVE IT")])
def test_removal(m, want):
    assert P.removal([[x, 0.04] for x in m]) == want
