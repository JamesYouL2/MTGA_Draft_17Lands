import numpy as np
import pytest

import hands
import value as v


def land(text):
    return {"oracle_text": text}


CARDS = {
    "Gain": land("This land enters tapped.\nWhen this land enters, you gain 1 life.\n{T}: Add {W} or {U}."),
    "Wilds": land("{T}, Sacrifice this land: Search your library for a basic land card, put it onto the battlefield tapped, then shuffle."),
    "Family": land("When this land enters, sacrifice it. When you do, search your library for a basic Forest, Plains, or Island card, put it onto the battlefield tapped."),
    "Mountain Hall": land("({T}: Add {R}.)\n{4}{R}, {T}: Create a 2/2 red Dwarf creature token."),
    "Farm": land("{T}: Add {C}.\n{1}, {T}: Exile target creature you own."),
    "Any": land("{T}: Add one mana of any color."),
    "Lair": land("{T}: Add {C}.\n{T}: Add one mana of any color. Spend this mana only to cast a Ninja spell."),
    "Tri": land("This land enters tapped.\n{T}: Add {W}, {U}, or {B}."),
}


def test_what_a_land_makes():
    made = {n: ("".join(sorted(m)), f) for n, c in CARDS.items() for m, f in [v.makes(c)]}
    assert made == {"Gain": ("UW", False), "Wilds": ("BGRUW", True), "Family": ("GUW", True), "Mountain Hall": ("R", False),
                    "Farm": ("", False), "Any": ("BGRUW", False), "Lair": ("", False), "Tri": ("BUW", False)}


def test_kinds():
    names = list(CARDS) + ["Plains", "Snow-Covered Island"]
    assert v.kinds(names, CARDS, "WU", "") == ["dual", "fetch", "fetch", "none", "none", "dual", "none", "dual", "basic", "basic"]
    assert v.kinds(names, CARDS, "UR", "B")[:4] == ["one", "fetch", "one", "one"]
    assert v.kinds(names, CARDS, "UR", "B")[7] == "splash"


def test_excess_is_over_the_decks_own_share():
    got = v.excess(np.array([[2, 1], [0, 0]]), np.array([[14, 2], [17, 0]]))
    assert got == pytest.approx(np.array([[2 - 3 * 14 / 16, 1 - 3 * 2 / 16], [0, 0]]))


def test_read():
    head = ("draft_id,build_index,won,on_play,num_mulligans,num_turns,user_game_win_rate_bucket,main_colors,splash_colors,"
            + ",".join(f'{k}_{n}' for n in ("Bear", "Gain", "Plains") for k in hands.KINDS))
    row = "abc,0,True,False,0,8,0.55,WU,,15,1,0,0,1.0,1,0,0,9,2,1,0"
    d = hands.read([head + "\n", row + "\n"], CARDS)
    assert list(d["names"]) == ["Gain", "Plains"] and d["deck"].tolist() == [[1, 9]] and d["opening_hand"].tolist() == [[1, 2]]
    assert d["drawn"].tolist() == [[0, 1]] and d["won"][0] and not d["play"][0] and d["skill"][0] == pytest.approx(55)


def games(rng, duals, early, late, n):
    """Games between even decks: a dual in the opening hand helps by `early`, one drawn on turn t by late(t).
    From turn 3 the leader may win. Returns (won, hand, drawn, deck) with columns basic, dual."""
    order = np.argsort(rng.random((n, 40)), axis=1)
    dual, is_land = order < duals, order < 17
    lead = rng.normal(0, 1, n) + early * (dual[:, :7].sum(1) - 0.35)
    alive, turns, won = np.ones(n, bool), np.zeros(n, int), np.zeros(n, bool)
    for t in range(1, 20):
        lead += np.where(alive, dual[:, 6 + t] * late(t) + rng.normal(0, 0.6, n), 0)
        end = alive & ((abs(lead) > 2.2) | (t == 19)) & (t >= 3)
        won[end], turns[end] = lead[end] > 0, t
        alive &= ~end
    at = np.arange(40)[None]
    count = lambda m: np.column_stack([(is_land & ~dual & m).sum(1), (dual & m).sum(1)])  # noqa: E731
    return won, count(at < 7), count((at >= 7) & (at < 7 + turns[:, None])), np.tile([17 - duals, duals], (n, 1))


@pytest.mark.parametrize("early, late", [(0, lambda t: 0), (0.2, lambda t: 0), (0.2, lambda t: 0.08 if t < 3 else -0.2), (0, lambda t: 0.2)])
def test_recovers_a_known_value(early, late):
    import land_value

    n = 150000
    won, hand, draw, deck = games(np.random.default_rng(1), 2, early, late, n)
    e = land_value.estimate(won - won.mean(), v.excess(hand, deck)[:, 1:], v.excess(draw, deck - hand)[:, 1:],
                            deck[:, 1:], hand[:, 1:], draw[:, 1:], np.arange(n))[0]
    few, many = (games(np.random.default_rng(7), k, early, late, n)[0].mean() for k in (1, 3))
    true = 100 * (many - few) / 2
    assert abs(e["value"] - true) < 3 * np.hypot(e["se"], 0.06)
    if early and late(9) < 0:
        assert e["open"] > 3 * e["open_se"] and e["drawn"] < -3 * e["drawn_se"]


def test_a_dump_without_tutored_cards():
    head = ("draft_id,build_index,won,on_play,num_mulligans,num_turns,user_game_win_rate_bucket,main_colors,splash_colors,"
            "deck_Plains,opening_hand_Plains,drawn_Plains")
    d = hands.read([head + "\n", "abc,0,True,False,0,8,0.55,WU,,9,2,1\n"], CARDS)
    assert d["tutored"].tolist() == [[0]] and d["deck"].tolist() == [[9]]
