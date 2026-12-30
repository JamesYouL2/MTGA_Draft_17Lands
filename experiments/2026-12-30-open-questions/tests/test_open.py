import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import open_read as R  # noqa: E402
import open_report as P  # noqa: E402
from experiment import applied  # noqa: E402

ARMS = {a.name: a for a in A.EXPERIMENT.arms}


def spell(name, gihwr=56.0, colors="G", cost="{1}{G}", n=9000, **pairs):
    return {"name": name, "colors": list(colors), "types": ["Creature"], "mana_cost": cost, "cmc": 2, "rarity": "common", "tags": [],
            "deck_colors": {"All Decks": {"gihwr": gihwr, "samples": n}, **{k: {"gihwr": v, "samples": 1000} for k, v in pairs.items()}}}


def land(name, text, iwd=0.7, types=("Land",)):
    return {"name": name, "colors": [], "types": list(types), "mana_cost": "", "oracle_text": text, "cmc": 0,
            "deck_colors": {"All Decks": {"gihwr": 56.0, "samples": 5000, "iwd": iwd}}}


class Metrics:
    def get_metrics(self, *_):
        return 55.0, 4.0


def advisor(pool):
    from src.advisor.engine import DraftAdvisor

    return DraftAdvisor(Metrics(), pool)


def test_every_pair_read_is_an_arm_and_every_arm_is_read():
    assert set(ARMS) == {x for p in R.PAIRS for x in p}
    assert R.one_read.PAIRS is R.PAIRS and R.set_read.PAIRS is R.PAIRS and R.lean_read.PAIRS is R.PAIRS


def test_without_recency_the_order_of_picks_does_not_matter():
    early, late = [spell(f"G{i}") for i in range(3)], [spell(f"U{i}", colors="U", cost="{1}{U}") for i in range(3)]
    lanes = lambda pool: advisor(pool).main_colors  # noqa: E731
    assert lanes(early + late)[0] == "U" and lanes(late + early)[0] == "G"  # shipped: the latest colors lead
    with applied(ARMS["no-recency"].draft.settings):
        assert lanes(early + late) == lanes(late + early)
    assert lanes(early + late)[0] == "U"


def test_without_the_pair_rate_a_cards_own_score_is_its_overall_rate():
    a = advisor([])
    a.main_archetype = "UG"
    card = spell("Fits", 56.0, UG=64.0)
    before = a._calculate_base_score(card)
    with applied(ARMS["no-pair-base"].draft.settings):
        assert a._calculate_base_score(card) == pytest.approx(a._score_from_wr(56.0))
    assert before == a._calculate_base_score(card) > a._score_from_wr(56.0)


def test_without_the_standout_bonus_only_that_goes(monkeypatch):
    from src.advisor.engine import DraftAdvisor

    monkeypatch.setattr(DraftAdvisor, "DECK_VALUE_WEIGHT", 0.0)  # value to the deck is scaled to the pack's scores, so it would move too
    pack = [spell("Best", 64.0), spell("Next", 57.0), spell("Last", 50.0)]
    score = lambda: {r.card_name: r.contextual_score for r in advisor([]).evaluate_pack(pack, 1)}  # noqa: E731
    with_it = score()
    with applied(ARMS["no-standout"].draft.settings):
        out = score()
    assert out["Best"] < with_it["Best"] and out["Next"] == with_it["Next"] and out["Last"] == with_it["Last"]


def test_simple_takes_out_all_three_and_neither_both():
    parts = lambda *names: {k for n in names for k in ARMS[n].draft.settings}  # noqa: E731
    assert set(ARMS["simple"].draft.settings) == parts("no-recency", "no-pair-base", "no-standout") and len(parts("simple")) == 3
    assert set(ARMS["neither"].draft.settings) == parts("no-fit", "no-lands") and len(parts("neither")) == 2


def test_fit_and_lands_are_really_off():
    from src.advisor import deck_scorer, deck_value

    pool = [spell(f"C{i}", 56.0, colors="U" if i % 2 else "G", cost="{1}{U}" if i % 2 else "{1}{G}") for i in range(23)]
    for c in pool:
        c["deck_colors"]["UG"] = {"gihwr": 60.0, "samples": 1000, "pair_fit": 2.0}
    score = lambda: deck_scorer.calculate_holistic_score(pool, ["U", "G"], 42, Metrics())[0]  # noqa: E731
    fit = score()
    with applied(ARMS["no-fit"].draft.settings):
        assert score() == pytest.approx(fit - 12 * 0.55 * 2.0 / 4.0)
    strong = [*pool, land("Strong", "{T}: Add {U} or {G}.", iwd=6.0)]
    assert deck_value._strong_land_score(strong, ["U", "G"]) > 0
    with applied(ARMS["no-lands"].draft.settings):
        assert deck_value._strong_land_score(strong, ["U", "G"]) == 0


def test_strength_counts_only_in_the_builds_pair(monkeypatch):
    from src.advisor import deck_scorer

    monkeypatch.setenv("SET", "NEO")
    cards = [spell(f"C{i}", 56.0, UG=59.0, WG=55.0) for i in range(23)]

    class Ratings:
        def get_card_ratings(self):
            return {str(i): c for i, c in enumerate(cards)}

    class App:
        dataset = Ratings()

        def build(self, colors):
            return deck_scorer.calculate_holistic_score(cards, colors, 42, Metrics())[0]

    app = App()
    for name, weight in (("strength-extra", 0.55), ("strength-learned", A.AMOUNTS["level"]["NEO"])):
        build = ARMS[name].deck.call
        for colors, points in ((["U", "G"], 3.0), (["W", "G"], -1.0), (["U", "R"], 0.0)):
            assert build(app, colors) - app.build(colors) == pytest.approx(12 * weight * points / 4.0)
    assert A.AMOUNTS["level"]["NEO"] < 0


def test_every_set_has_amounts_and_lands():
    for s in A.SETS:
        assert len(A.AMOUNTS["kinds"][s]) == 8 and -0.4 < A.AMOUNTS["level"][s] < 0
    with open(os.path.join(os.path.dirname(HERE), "land_values.json"), encoding="utf-8") as f:
        assert set(json.load(f)) == set(A.SETS)


def test_a_lands_worth_moves_from_what_its_kind_says_by_how_well_it_was_read():
    got = R.own_worths([["Sure", "dual", 1.0, 0.0001, 0.74], ["Guess", "dual", 1.0, 100.0, 0.74]])
    assert got["Sure", "dual"] == pytest.approx((1.0, 0.0), abs=1e-3)
    assert got["Guess", "dual"] == pytest.approx((0.177, 0.45), abs=1e-3)


def test_lands_are_read_from_the_other_half():
    half = R.set_read.half
    ids = {h: [f"d{i}" for i in range(200) if half(f"d{i}") == h][:3] for h in (1, 2)}
    cards = [spell("G", colors="G"), spell("U", colors="U", cost="{1}{U}"), land("Dual", "{T}: Add {U} or {G}.", iwd=0.74),
             land("Forest", "{T}: Add {G}.", types=("Basic", "Land"))]
    plain, dual = {"G": 12, "U": 11, "Forest": 17}, {"G": 12, "U": 11, "Forest": 15, "Dual": 2}
    units = [(i, {a: {"cards": dual if a == "shipped" else plain} for a in ARMS}) for h in (1, 2) for i in ids[h]]
    rows = {"1": [["Dual", "dual", 3.0, 1e-6, 0.74]], "2": [["Dual", "dual", 1.0, 1e-6, 0.74]]}
    m, se = R.land_reading(units, {1: cards, 2: cards}, rows)["shipped - no-lands"]
    assert m == pytest.approx(2 * (3.0 + 1.0) / 2, abs=1e-3) and R.MORE["shipped - no-lands"] == 2


UP, FLAT, DOWN, NEARLY = [[0.3, 0.05]] * 2, [[0.0, 0.03]] * 2, [[-0.2, 0.05]] * 2, [[-0.05, 0.02]] * 2


def test_the_rules():
    assert P.removal(FLAT) == P.removal(UP) == P.removal(NEARLY) == "CAN GO"
    assert P.removal(DOWN) == P.removal([UP[0], DOWN[0]]) == "KEEP" and P.removal([[0.0, 0.2]] * 2) == "NOT SETTLED (keep)"
    assert P.earns(UP) == "EARNS ITS PLACE" and P.earns(FLAT) == "NOT SETTLED (keep)" and P.earns(DOWN) == "HURTS"
    assert P.best({"a": UP, "b": FLAT}) == "a" and P.best({"a": FLAT, "b": DOWN}) is None
    assert P.best({"a": UP, "b": [[0.4, 0.05], [0.31, 0.05]]}) == "b"
    assert P.best({"a": [[0.1, 0.05]] * 2}) is None  # above zero at 1.96 SEs, not at two arms' 2.24
