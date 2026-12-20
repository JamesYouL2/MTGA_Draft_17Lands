"""Offline tests using the checked-in card data and tiny donor sequences."""
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import pilot
from pilot_report import stats


def spell(name):
    return {"name": name, "types": ["Creature"], "colors": [name[0]]}


def test_donors_use_prefix_and_only_picks_after_the_slot():
    app = SimpleNamespace(cards=lambda names: [spell(n) for n in names])
    draft = {"picks": [[1, 1, "W1", [], []], [2, 1, "R1", [], ["W1"]],
                       [3, 1, "G1", [], ["W1", "R1"]]]}
    options = pilot.continuations(app, [draft] * 64)
    assert options[2, 1][0] == ((1, 0, 0, 0, 0), [spell("G1")])
    assert options[3, 1][0][1] == []


def test_nearest_ignores_lands_and_orders_ties_by_input():
    options = [((0, 0, 0, 2, 0), ["far"]), ((1, 0, 0, 0, 0), ["first"]),
               ((1, 0, 0, 0, 0), ["second"]), ((1, 0, 0, 0, 0), ["third"])]
    pool = [spell("W1"), {"types": ["Land"], "colors": ["R"]}]
    assert pilot.nearest(options, pool) == [["first"], ["second"]]


def test_same_futures_for_each_candidate(monkeypatch):
    seen = []
    def value(cards, metrics):
        seen.append([c["name"] for c in cards])
        return len(seen)

    monkeypatch.setattr(pilot.deck_value, "pool_value", value)
    advisor = object.__new__(pilot.Policy)
    advisor.pool = [spell("W1")]
    advisor.metrics = None
    advisor.tails = [(pilot.colors(advisor.pool), [spell(n)]) for n in ("R1", "G1")]
    assert advisor._deck_values([spell("W2"), spell("U1"), spell("W2")]) == {"W2": 1.5, "U1": 3.5}
    assert seen == [["W1", c, t] for c in ("W2", "U1") for t in ("R1", "G1")]


@pytest.mark.parametrize("size", [0, 14, 29])
def test_shortcuts_match_production_on_filler_and_real_pools(size):
    path = Path(__file__).resolve().parents[2] / "tests/data/MKM_PremierDraft_Data_2024_5_3.json"
    app = pilot.replay.App(str(path))
    names = ["Mentor of the Meek", "Auspicious Arrival", "Leonin Relic-Warder",
             "Hard Evidence", "Bubble Smuggler", "Cold Case Cracker", "Murder"]
    cards = app.cards(names * 6)
    assert len(cards) == 42
    pool, pack = cards[:size], cards[:7]
    regular = pilot.deck_value.marginal_values(pack, pool, app.metrics)
    full = [pilot.deck_value.pool_value(pool + [c] + cards[size+1:], app.metrics) for c in pack]
    original = pilot.builder.stack_cards
    with pilot.quick_builds():
        assert regular == pilot.deck_value.marginal_values(pack, pool, app.metrics)
        assert full == [pilot.deck_value.pool_value(pool + [c] + cards[size+1:], app.metrics) for c in pack]
    assert pilot.builder.stack_cards is original


def test_report_weights_sets_equally():
    r = stats({"A": np.array([1, 3]), "B": np.array([4, 4, 4])})
    assert r["mean"] == 3 and r["se"] == pytest.approx(0.5)
