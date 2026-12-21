"""The arms change the deck score as PROTOCOL.md says, and nothing else."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, "..", ".."))
KIT = os.path.join(ROOT, "Tools", "Experiments")
sys.path[:0] = [EXP, KIT, os.path.join(ROOT, "Tools", "AdvisorReplay"), os.path.join(ROOT, "Tools", "DeckScoreFit"), ROOT]

import pytest  # noqa: E402

import arms  # noqa: E402
import experiment as ex  # noqa: E402


class Metrics:
    def get_metrics(self, *_):
        return 54.0, 4.0


def spell(colors, cost, count=1):
    return {"name": f"{''.join(colors)} spell {cost}", "count": count, "types": ["Creature"], "colors": list(colors),
            "mana_cost": cost, "cmc": 3, "tags": [], "oracle_text": "",
            "deck_colors": {"All Decks": {"gihwr": 57.0}}}


def land(colors, count, basic=True):
    name = "Basic " + "".join(colors) if basic else "Dual " + "".join(colors)
    return {"name": name, "count": count, "types": ["Land", "Basic"] if basic else ["Land"],
            "colors": list(colors), "mana_cost": "", "tags": [], "oracle_text": "", "deck_colors": {}}


def deck(spells, duals):
    """17 lands, `duals` of them dual lands in the first two colors."""
    lands = [land(["W", "U"], duals, basic=False)] if duals else []
    return spells + lands + [land(["W"], 9 - duals // 2), land(["U"], 8 - duals + duals // 2)]


TWO = [spell("W", "{2}{W}", 12), spell("U", "{2}{U}", 11)]
THREE = [spell("W", "{2}{W}", 8), spell("U", "{2}{U}", 8), spell("B", "{2}{B}", 7)]
SPLASH = [spell("W", "{2}{W}", 11), spell("U", "{2}{U}", 10), spell("B", "{2}{B}", 2)]


def score(cards, colors, splash=()):
    from src.advisor import deck_scorer

    return deck_scorer.calculate_holistic_score(cards, colors, 45, Metrics(), splash_colors=splash)[0]


def supported(cards, colors, splash=()):
    return arms.supported_score(cards, colors, 45, Metrics(), splash_colors=splash)[0]


def test_the_shipped_weights_are_the_apps():
    from src.advisor import deck_scorer

    assert deck_scorer.WEIGHTS == arms.SHIPPED_WEIGHTS


def test_every_setting_names_something_the_app_reads():
    for arm in arms.ARMS:
        for path in arm.deck.settings:
            obj, name = ex._owner(path)
            assert hasattr(obj, name)
    from src.advisor import deck_builder, deck_scorer

    # Suggest Deck scores through its own copy of the function.
    assert deck_builder.calculate_holistic_score is deck_scorer.calculate_holistic_score


def test_lighter_arms_scale_only_the_color_terms():
    assert arms.scaled(0.5) == {**arms.SHIPPED_WEIGHTS, "splash": -0.75, "splash_spells": -0.2,
                                "three_colors": -1.65, "four_colors": -2.5}
    assert set(arms.scaled(0.0)) == set(arms.SHIPPED_WEIGHTS)
    cards = deck(THREE, 0)
    for factor in (0.0, 0.5):
        with ex.applied({"src.advisor.deck_scorer.WEIGHTS": arms.scaled(factor)}):
            lighter = score(cards, ["W", "U", "B"])
        assert lighter == pytest.approx(score(cards, ["W", "U", "B"]) + 3.3 * (1 - factor))


def test_supported_leaves_two_colors_alone():
    for duals in (0, 2):
        assert supported(deck(TWO, duals), ["W", "U"]) == score(deck(TWO, duals), ["W", "U"])


@pytest.mark.parametrize("duals, refund", [(0, 0.0), (1, 0.5), (2, 1.0), (4, 1.0)])
def test_supported_charges_three_colors_for_the_fixing_short(duals, refund):
    cards = deck(THREE, duals)
    assert supported(cards, ["W", "U", "B"]) == pytest.approx(score(cards, ["W", "U", "B"]) + 3.3 * refund)


@pytest.mark.parametrize("duals, refund", [(0, 0.0), (1, 0.5), (2, 1.0)])
def test_supported_charges_a_splash_for_the_fixing_short(duals, refund):
    cards = deck(SPLASH, duals)
    full = 1.5 + 0.4 * 2  # the base and two splash spells
    assert supported(cards, ["W", "U", "B"], ["B"]) == pytest.approx(
        score(cards, ["W", "U", "B"], ["B"]) + full * refund)


def test_supported_replaces_suggest_decks_score_alone():
    from src.advisor import deck_builder, deck_scorer

    setting = next(a for a in arms.ARMS if a.name == "supported").deck.settings
    with ex.applied(setting):
        assert deck_builder.calculate_holistic_score is arms.supported_score
        assert deck_scorer.calculate_holistic_score is not arms.supported_score
        cards = deck(THREE, 2)
        built = deck_builder.score_build(cards, ["W", "U", "B"], 45, Metrics())[0]
    assert built == pytest.approx(score(cards, ["W", "U", "B"]) + 3.3)
    assert deck_builder.calculate_holistic_score is deck_scorer.calculate_holistic_score


def test_the_experiments_cover_every_set_once():
    import cast
    import guard
    import primary

    assert set(primary.EXPERIMENT.units) == set(cast.EXPERIMENT.units) == {"TDM", "SNC"}
    assert all(cast.EXPERIMENT.units[s] > primary.EXPERIMENT.units[s] for s in ("TDM", "SNC"))
    assert not set(primary.EXPERIMENT.units) & set(guard.EXPERIMENT.units)
    assert len(guard.EXPERIMENT.units) == 17
    assert [a.name for a in primary.EXPERIMENT.arms] == [a.name for a in guard.EXPERIMENT.arms]
    assert primary.EXPERIMENT.arms[0].name == "shipped"


def test_the_port_is_the_simplest_arm_that_passes_every_part():
    import verdict

    names = [a.name for a in arms.ARMS[1:]]

    def reports(passing):
        return {p: {n: {"passes": n in passing.get(p, passing["all"]), "rules": []} for n in names}
                for p in verdict.PARTS}

    # "no color terms" fails only the guard, so the next arm that passes everywhere wins
    r = reports({"all": {"half color terms", "supported", "bestC+"},
                 "primary": set(names), "cast": set(names)})
    assert verdict.verdict(r)[1] == "half color terms"
    assert verdict.verdict(reports({"all": {"bestC+"}}))[1] == "bestC+"
    assert verdict.verdict(reports({"all": set()}))[1] is None
