import pytest

import residual as R


@pytest.mark.parametrize("pick, want", [
    ([["U", "W"], []], "same colors"), ([["W", "U", "B"], ["B"]], "splash added"),
    ([["W", "U", "B"], []], "main color added"), ([["W", "B"], []], "color dropped or changed"),
    ([["W"], []], "color dropped or changed")])
def test_switch_reads_the_builders_colors(pick, want):
    assert R.switch({"built": [["W", "U"], []]}, {"built": pick}) == want


def test_a_pool_where_the_top_deck_is_kept_counts_as_zero():
    pools = [{"n": 42, "pick": {"bestC": {"win": [1.0, 2.0, 3.0, -4.0]}}}, {"n": 42, "pick": {}}]
    g = R.gaps(pools, "bestC")
    assert g["C"][0] == 0.5 and g["deck score"][0] == -2.0 and g["C"][2] == 2


def test_rule_needs_size_on_both_judges_d_and_castability():
    g = {"C": (0.3, 0.02, 9), "C+": (0.3, 0.02, 9), "D": (0.1, 0.02, 9)}
    c = {"cast_t3": (-1.0, 0.1, 9), "color_screw_t3": (1.5, 0.1, 9)}
    assert all(R.passes(g, c).values())
    assert not all(R.passes({**g, "C": (0.2, 0.001, 9)}, c).values())
    assert not all(R.passes({**g, "D": (0.01, 0.02, 9)}, c).values())
    assert not all(R.passes(g, {**c, "cast_t3": (-2.5, 0.1, 9)}).values())
    assert not all(R.passes(g, {**c, "color_screw_t3": (2.5, 0.1, 9)}).values())
