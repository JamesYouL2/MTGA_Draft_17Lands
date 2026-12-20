import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import power  # noqa: E402


def made_up(n=3000, sd=1.5, noise=0.5, seed=0, tied=0.0):
    """Decks whose shortfall has a known spread; `tied` of it follows mean mana value."""
    rng = np.random.default_rng(seed)
    rows = []
    for j in range(n):
        facts = {k: float(v) for k, v in zip(power.FACTS, rng.normal(size=len(power.FACTS)))}
        x = 2 + rng.normal(0, sd) + tied * facts["cmc_mean"]
        read = lambda: [0.0] + [x + rng.normal(0, noise)] + [0.0] * 6
        rows.append({"set": "AB"[j % 2], "group": "multi", "facts": facts, "judge": rng.normal(),
                     "skill": str(j % 3), "experience": "1", "rank": "gold", "games": 10.0,
                     "human": [[0.0] * 8, [0.0] * 8], "M3": [read(), read()]})
    return rows


def test_spread_leaves_the_noise_out():
    s = power.spread(made_up(), 1)
    assert abs(s["left"] ** 0.5 - 1.5) < 0.06
    assert abs(s["seed_noise"] ** 0.5 - 0.5) < 0.03
    assert abs(s["mean"] - 2) < 0.1


def test_controls_take_out_what_the_spells_explain():
    s = power.spread(made_up(tied=2.0), 1)
    assert abs(s["raw"] ** 0.5 - 2.5) < 0.15
    assert abs(s["left"] ** 0.5 - 1.5) < 0.06


def test_se_matches_repeated_regressions():
    """Slopes fitted to random results, with no true effect, spread as se_slope says."""
    rng = np.random.default_rng(3)
    x = rng.normal(0, 1.5, 2000)
    wins = rng.binomial(10, power.WIN_RATE, size=(4000, 2000)) / 10
    slopes = 100 * (wins - wins.mean(axis=1, keepdims=True)) @ (x - x.mean()) / ((x - x.mean()) ** 2).sum()
    want = power.se_slope({"games": 20000, "left": x.var()})
    assert abs(slopes.std() / want - 1) < 0.04
