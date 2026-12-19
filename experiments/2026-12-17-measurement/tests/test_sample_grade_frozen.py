"""The sampler, the grader's deck reconstruction, and frozen judges."""

import gzip
import json

import numpy as np
import pytest

import grade
import sample_games
from frozen import FORMAT, Judge

HEADER = "draft_id,build_index,match_number,game_number,on_play,won,main_colors,splash_colors," \
         "rank,draft_time,user_game_win_rate_bucket,user_n_games_bucket,deck_A,deck_B,sideboard_A"


def test_sampler_keeps_play_draw_cells_copies_and_match_order():
    rows = [HEADER,
            "d1,0,2,1,False,True,WU,,gold,2024-01-01 10:00:00,0.56,50,1.0,2,1",
            "d1,0,1,1,True,False,WU,,gold,2024-01-01 10:00:00,0.56,50,1.0,2,1",
            "d1,0,3,1,True,True,WU,,gold,2024-01-01 10:00:00,0.56,50,1.0,2,1"]
    (d,) = sample_games.read_decks(rows, 10)
    assert d["cards"] == {"A": 1, "B": 2}  # "1.0" counts as one copy; sideboard left out
    assert d["play"] == [1, 2] and d["draw"] == [1, 1]
    assert d["seq"] == [[1, 0], [0, 1], [1, 1]]  # match 1, 2, 3


def test_named_reads_every_card_format():
    assert grade.named(["2 Murder", "1 Murder"]) == {"Murder": 3}
    assert grade.named([["Murder", 2], {"name": "Swamp", "count": 9}, {"name": "Swamp"}]) == \
        {"Murder": 2, "Swamp": 10}


def full_record(spells, basics, colors=("W", "U")):
    cards = [[n, k] for n, k in spells.items()] + [
        {"name": n, "cmc": 0, "types": ["Land", "Basic"], "colors": [c], "count": k}
        for n, (c, k) in basics.items()]
    return {"sim": {"cards": cards, "pool_size": 45, "full": {"entry": {
        "label": "WU Consistent", "rating": 76.0, "colors": list(colors), "identity_colors": list(colors),
        "candidates": []}, "pool": []}}}


SPELLS = {"Mentor of the Meek": 4, "Auspicious Arrival": 4, "Leonin Relic-Warder": 3,
          "Hard Evidence": 4, "Bubble Smuggler": 4, "Cold Case Cracker": 4}


def test_full_deck_is_rebuilt_with_all_40_cards(prep):
    from features import App

    g = grade.Grader(prep, App)
    f, win = g.facts("MKM", full_record(SPELLS, {"Plains": ("W", 9), "Island": ("U", 8)}))
    assert f["lands"] == 17 and f["basics"] == 17 and f["src_large"] == 9 and f["src_small"] == 8
    assert abs(f["score"] - 1.0) < 1e-9  # both halves alike: the entry's rating, less 75
    assert not g.counts  # a 40-card deck raises no note
    g.facts("MKM", full_record(SPELLS, {"Plains": ("W", 9), "Island": ("U", 7)}))
    assert g.counts["MKM"] == {"deck of 39 cards": 1}


@pytest.mark.parametrize("order", [(0, 1, 2), (2, 1, 0), (1, 2, 0)])
def test_the_same_cards_are_graded_alike_in_any_order(prep, order):
    """The same 40 cards, rated 65 in a 42-card pool (charged for missing spells) and 75 in a 39-card one."""
    from features import App

    basics = {"Plains": ("W", 9), "Island": ("U", 8)}
    recs = [full_record(SPELLS, basics) for _ in range(3)]
    for r, size, rating in zip(recs, (39, 42, 42), (74.82, 64.82, 70.0)):
        r["sim"]["pool_size"], r["sim"]["full"]["entry"]["rating"] = size, rating
    alone = [grade.Grader(prep, App).facts("MKM", r) for r in recs]
    g = grade.Grader(prep, App)
    together = {i: g.facts("MKM", recs[i]) for i in order}
    assert [together[i] for i in range(3)] == alone
    assert [round(f["score"] + 75, 2) for f, _ in alone] == [74.82, 64.82, 70.0]


def test_spells_only_record_has_no_land_facts(prep):
    from features import App

    g = grade.Grader(prep, App)
    rec = {"sim": {"parts": {"cards": ["4 Murder", "3 Hard Evidence"], "judge_rating": 77.5,
                             "judge_win": 56.0}}}
    f, win = g.facts("MKM", rec)
    assert f["score"] == 2.5 and win == 56.0 and "lands" not in f


def linear_spec(columns, mu, sd, beta, c0):
    return {"format": FORMAT, "name": "T", "kind": "linear", "columns": columns,
            "mu": mu, "sd": sd, "beta": beta, "c0": c0}


def test_linear_judge_applies_its_saved_standardization(tmp_path):
    spec = linear_spec(["score", "creatures"], [0.0, 15.0], [3.0, 2.0], [0.12, 0.04], 0.2)
    path = tmp_path / "T.json"
    path.write_text(json.dumps(spec))
    j = Judge(str(path))
    facts = [{"score": 3.0, "creatures": 17.0}, {"score": 0.0, "creatures": 15.0}]
    part = j.part(facts)
    assert np.allclose(part, [0.12 * 1.0 + 0.04 * 1.0, 0.0])
    assert np.allclose(j.win(facts), 100 / (1 + np.exp(-(0.2 + part))))
    assert not j.needs_lands and Judge(linear_spec(["lands"], [0], [1], [1], 0)).needs_lands


def test_unknown_format_is_refused():
    with pytest.raises(ValueError):
        Judge(dict(linear_spec(["score"], [0], [1], [1], 0), format=99))


def test_fit_linear_round_trips_through_a_frozen_file():
    from frozen import fit_linear

    rng = np.random.default_rng(0)
    n = 4000

    class D:
        pass

    D.n = n
    D.score = rng.normal(0, 3, n)
    p = 1 / (1 + np.exp(-(0.2 + 0.05 * D.score)))
    D.c_deck = np.arange(n)
    D.c_games = np.full(n, 5.0)
    D.c_wins = rng.binomial(5, p).astype(float)
    D.block = lambda b, own=False: D.score[:, None]
    import frozen

    old = frozen.NAMES["score"]
    spec, ctrl_part = fit_linear(D, "T", ["score"], np.ones((n, 1)))
    j = Judge(spec)
    facts = [{"score": s} for s in D.score[:5]]
    direct = ((D.score[:5] - spec["mu"][0]) / spec["sd"][0]) * spec["beta"][0]
    assert np.allclose(j.part(facts), direct) and frozen.NAMES["score"] == old
    assert abs(spec["beta"][0] / spec["sd"][0] - 0.05) < 0.02
