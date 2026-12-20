import numpy as np
import pytest

import outcome as O
import size


def decks(n=30000, effect=0.0, skill=0.0, lean=0.0, seed=0):
    """Decks with two facts that sum to 40 and a third; effect is the third's log-odds
    slope, skill the win-rate bucket's, lean how far good players favor the third."""
    rng = np.random.default_rng(seed)
    good = rng.integers(0, 2, n)
    x = rng.normal(size=n) + lean * good
    lands = rng.integers(16, 19, n).astype(float)
    games = np.column_stack([rng.integers(0, 5, n), rng.integers(1, 5, n)])
    p = O.expit(0.2 + effect * x + skill * good)
    return {"id": np.array([f"d{i // 2}:{i % 2}" for i in range(n)]), "names": np.array(["x", "lands", "spells"]),
            "facts": np.column_stack([x, lands, 40 - lands]), "games": games, "wins": rng.binomial(games, p[:, None]),
            "skill": np.where(good, "0.6", "0.5"), "experience": np.full(n, "100"), "rank": np.full(n, "gold")}


def test_a_planted_effect_is_read_and_its_se_is_the_one_sized():
    d = decks(effect=0.04)
    m, se = O.reading(d, [1.0, 0.0, 0.0])
    assert abs(m - 100 * 0.247 * 0.04) < 3 * se
    assert se == pytest.approx(size.standard_error(d, np.array([1.0, 0.0, 0.0]))[0], rel=0.05)


def test_no_effect_reads_zero_even_when_a_land_replaces_a_spell():
    m, se = O.reading(decks(), [0.0, 1.0, -1.0])
    assert abs(m) < 3 * se


def test_controls_remove_what_good_players_favor():
    d = decks(skill=0.5, lean=0.5)
    m, se = O.reading(d, [1.0, 0.0, 0.0])
    bare, bare_se = O.reading(d, [1.0, 0.0, 0.0], players=False)
    assert abs(m) < 3 * se and bare > 5 * bare_se


@pytest.mark.parametrize("a, b, want", [
    ((0.3, 0.05), (0.2, 0.05), "bestC+"), ((0.3, 0.05), (0.09, 0.01), "not settled"), ((0.3, 0.2), (0.3, 0.05), "not settled"),
    ((-0.3, 0.05), (-0.2, 0.05), "deck score"), ((-0.3, 0.05), (0.3, 0.05), "not settled")])
def test_verdict(a, b, want):
    assert O.verdict({"TDM": a, "SNC": b}) == want


def test_a_pass_is_weak_if_the_controls_removed_more_than_is_left():
    got = {"TDM": (0.3, 0.05)}
    assert O.strong(got, {"TDM": (0.5, 0.05)}) and O.strong(got, {"TDM": (0.1, 0.05)})
    assert not O.strong(got, {"TDM": (0.7, 0.05)})
