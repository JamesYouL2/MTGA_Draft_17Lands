import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import luck  # noqa: E402
import read_set  # noqa: E402
import scan  # noqa: E402
from groups import groups  # noqa: E402


def games(n_decks=30000, seed=0):
    """Decks of 23 spells from 12 cards. Card 0 is good. Card 1 is average but only strong decks play it."""
    rng = np.random.default_rng(seed)
    J, per = 12, 4
    true = np.zeros(J)
    true[0], true[2] = 0.08, -0.08
    strong = rng.random(n_decks) < 0.5
    p = np.ones((n_decks, J))
    p[:, 1] = np.where(strong, 2.0, 0.2)
    p /= p.sum(1, keepdims=True)
    deck = np.array([rng.multinomial(23, q) for q in p])
    d = {k: [] for k in ("deck", "opening_hand", "drawn", "won", "draft")}
    for g in range(per):
        s, more = rng.binomial(7, 23 / 40, n_decks), rng.binomial(7, 23 / 40, n_decks)
        hand = np.array([rng.multivariate_hypergeometric(x, k) for x, k in zip(deck, s)])
        draw = np.array([rng.multivariate_hypergeometric(x, k) for x, k in zip(deck - hand, more)])
        d["deck"].append(deck), d["opening_hand"].append(hand), d["drawn"].append(draw)
        d["won"].append(rng.random(n_decks) < 0.45 + 0.12 * strong + (hand + draw) @ true)
        d["draft"].append(np.arange(n_decks).astype(str))
    d = {k: np.concatenate(v) for k, v in d.items()}
    N = len(d["won"])
    return {**{k: (v.astype(np.uint8) if v.ndim == 2 else v) for k, v in d.items()}, "names": [f"c{j}" for j in range(J)],
            "play": rng.random(N) < 0.5, "skill": np.full(N, 55.0), "mulligans": np.zeros(N), "size": np.full(N, 40)}


@pytest.fixture(scope="module")
def data():
    return games()


def test_luck_finds_card_values_that_gihwr_gets_wrong(data):
    g, _ = luck.gihwr(data, np.ones(len(data["won"]), bool))
    names, v, C = luck.values(data, luck.usable(data))
    se = np.sqrt(np.diag(C))
    assert names == data["names"]
    seen = (data["opening_hand"].sum() + data["drawn"].sum()) / data["deck"].sum()
    rest = v[3:].mean()
    assert v[0] - rest == pytest.approx(8 * seen, abs=4 * se[0])
    assert v[2] - rest == pytest.approx(-8 * seen, abs=4 * se[2])
    assert v[1] - rest == pytest.approx(0, abs=4 * se[1])   # no better than the others
    assert g[1] - g[3:].mean() > 2                          # though its GIH WR says so
    assert se.max() < 0.5


def test_errors_are_right_when_nothing_matters(data):
    z = []
    for i in range(6):
        d = {**data, "won": np.random.default_rng(i).permutation(data["won"])}
        _, v, C = luck.values(d, luck.usable(d))
        z += list(v / np.sqrt(np.diag(C)))
    assert 0.75 < np.std(z) < 1.25


def test_line_and_gap_find_a_planted_group():
    rng = np.random.default_rng(1)
    g = rng.normal(55, 4, 200)
    v = 0.2 * (g - 55) + rng.normal(0, 0.1, 200)
    v[:20] -= 1.0
    C = np.eye(200) * 0.01
    fit = read_set.line(g, v, C)
    m, se = read_set.gap(np.arange(20), g, v, C, fit)
    assert fit[1] == pytest.approx(0.2, abs=0.03) and m == pytest.approx(-0.9, abs=0.15) and m < -4 * se


def test_picks_adds_up_the_differences():
    v, C = np.array([1.0, -1.0]), np.eye(2) * 0.04
    rows = [["d1", 1, 1, "B", "A", 1], ["d1", 1, 2, "A", "A", 0], ["d2", 1, 1, "Thin", "A", 2]]
    share, base = {None: 0.5, "A": 1.0, "B": 0.5}, {None: -2.0, "Thin": 0.0}
    (m, se), n = read_set.picks(rows, 4, None, share, base, {"A": 0, "B": 1}, v, C)
    # d1: 1 x (1 + 2) - 0.5 x (-1 + 2); d2: 1 x (1 + 2) - 0.5 x (0 + 2)
    assert m == pytest.approx((2.5 + 2.0) / 4) and n == 0.5 and se > 0
    only, _ = read_set.picks(rows, 4, None, share, base, {"A": 0, "B": 1}, v, C, 3, {"B"})
    assert only[0] == pytest.approx(2.5 / 4)


def test_groups_of_cards():
    trick = {"types": ["Instant"], "mana_cost": "{X}{W/U}", "cmc": 1, "colors": ["W", "U"], "tags": ["combat_trick"], "rarity": "common"}
    assert {"instant", "hybrid", "X spell", "two colors", "cost 1", "tag: combat_trick", "common"} <= set(groups(trick))
    assert groups({"types": ["Land"], "colors": [], "rarity": "common"}) == ["land", "colorless land"]


def test_strong_players_only():
    d = [{"skill": s, "games": n} for s, n in ((0.62, 100), (0.62, 10), (0.5, 100), (None, None))]
    assert scan.strong(d) == d[:1]
    assert json.dumps(d)


def one_kind(gap, app=2.0, players=1.0):
    e = {"app": app, "players": players, "share": 0.5, "gap": gap, "app took": [0, 0.1], "players took": [0, 0.1]}
    return {f"S{i}": {"groups": {"k": e}} for i in range(8)}


@pytest.mark.parametrize("gap,app,players,size,want", [
    ([-0.6, 0.1], 2.0, 1.0, -0.6, "WORK"),        # overrated: the advisor's own picks of it lose
    ([0.6, 0.1], 1.0, 3.0, 0.6, "WORK"),          # underrated: the picks it is short of players
    ([0.6, 0.1], 3.0, 1.0, 0.0, "small"),
    ([-0.3, 0.1], 2.0, 1.0, -0.3, "note"),
    ([-0.6, 0.6], 2.0, 1.0, -0.6, "not shown"),
])
def test_verdicts(gap, app, players, size, want):
    import spots_report as report

    row = report.kinds(one_kind(gap, app, players))[0]
    assert row["size"] == pytest.approx(size) and row["verdict"] == want
