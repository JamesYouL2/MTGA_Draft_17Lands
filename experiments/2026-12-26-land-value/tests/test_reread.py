import pytest

import reread
from test_value import CARDS

CREDIT = {"dual": {"mean": -0.1, "slope": 0.05, "iwd": 1.0}, "one": {"mean": 0.6, "slope": 0, "iwd": 0}}


def test_credit():
    f = lambda n, colors, **k: reread.credit_of(dict(CARDS.get(n, {}), name=n, **k), colors, CREDIT)  # noqa: E731
    rated = {"deck_colors": {"All Decks": {"gihwr": 55.0, "iwd": 3.0}}}
    assert f("Gain", ["W", "U"], **rated) == pytest.approx(-0.1 + 0.05 * 2)
    assert f("Gain", ["W", "U"]) == pytest.approx(-0.1)  # not rated: the kind's mean
    assert f("Gain", ["W", "B"]) == pytest.approx(0.6)
    assert f("Farm", ["W", "U"]) == f("Wilds", ["W", "U"]) == f("Plains", ["W", "U"]) == 0
