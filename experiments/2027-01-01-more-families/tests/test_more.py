import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import make_units as U  # noqa: E402
import more_read as R  # noqa: E402
import more_report as P  # noqa: E402


def card(name, cost, rate=56.0, types=("Creature",), **samples):
    return {"name": name, "mana_cost": cost, "types": list(types), "oracle_text": "", "cmc": 2, "tags": [], "count": 1,
            "colors": [c for c in "WUBRG" if c in cost],
            "deck_colors": {"All Decks": {"gihwr": rate, "samples": 1000}, **{k: {"gihwr": rate, "samples": n} for k, n in samples.items()}}}


POOL = [card(f"{c}{i}", f"{{1}}{{{c}}}", 52 + i / 2 + (c in "WUG")) for c in "WUBRG" for i in range(9)]


class App:
    """Suggest Deck's own list of decks, best by deck score."""

    class metrics:
        @staticmethod
        def get_metrics(*_):
            return 55.0, 4.0

    class dataset:
        @staticmethod
        def get_card_ratings():
            return {"a": card("a", "{W}", WUG=80, WUB=49), "b": card("b", "{W}", WUG=30, WUB=50)}

    tried = []

    def build(self, pool):
        from src.advisor import deck_builder, deck_scorer

        made = deck_builder.draft_builds(pool, self.metrics)
        App.tried.append((made, dict(deck_scorer.WEIGHTS)))
        return max(made, key=lambda b: b.score).main


def run(deck):
    App.tried.clear()
    deck(App(), POOL)
    return App.tried[0]


def colors(build):
    return {c for card in build.main if "Land" not in card["types"] for c in card["colors"]}


def test_each_family_gets_a_deck_of_its_own_colors_and_all_goes_back():
    from src.advisor import builds, deck_builder, deck_scorer

    weights, own = deck_scorer.WEIGHTS, deck_builder.draft_builds
    plain, w = run(A.suggesting())
    more, _ = run(A.suggesting(A.simple(A.every)))
    assert w["splash"] == -1.1 and w["missing_fixing"] == -0.36
    assert [b.main for b in more[: len(plain)]] == [b.main for b in plain] and len(more) == len(plain) + 10
    for family, b in zip(A.FAMILIES, more[len(plain) :]):
        assert colors(b) == set(family) and "".join(b.context.colors) == family and not b.context.splash
        assert sum(c["count"] for c in b.main) == 40 and sum(c["count"] for c in b.main if "Land" not in c["types"]) == 23
    assert deck_scorer.WEIGHTS is weights and deck_builder.draft_builds is own is builds.draft_builds


def test_a_family_deck_pays_for_three_main_colors():
    more, w = run(A.suggesting(A.simple(A.every)))
    from src.advisor.deck_scorer import BASE_SCORE

    b = next(b for b in more if "".join(b.context.colors) == "WUG")
    rate = sum(c["deck_colors"]["All Decks"]["gihwr"] for c in b.main if "Land" not in c["types"]) / 23
    assert abs(b.score - (BASE_SCORE + 12 * (rate - 55) / 4 - 3.3 - 2 * 0.36)) < 0.11


def test_frequent_families_by_the_cards_seen():
    assert A.share(App())["WUG"] == 110 / 2000 and A.frequent(App(), []) == ["WUG"]


def test_pools_are_new():
    draft = lambda i: {"id": i, "picks": [[1, 1, "a", ["a"], []]]}  # noqa: E731
    used = U.ids([draft("x")]) | U.ids({"units": {"y:player": {}, "z": {}}})
    got = U.units([draft(i) for i in "xyzabc"], used, [{"units": {"q": {"shipped": {"pool": {"c": 1, "Forest": 3}}}}}], 2)
    assert [u["id"] for u in got["player"]] == ["a:player", "b:player"] and got["app"] == [{"id": "q:app", "pool": {"c": 1}}]


def test_every_reader_has_the_pairs():
    assert all(m.PAIRS is R.PAIRS for m in R.MODULES) and {x for p in R.PAIRS for x in p} == {a.name for a in A.EXPERIMENT.arms}
    assert {f"{a} - {b}" for a, b in R.PAIRS} == {*P.PAIRS, "weaker - two"} and R.KINDS == P.KINDS
    assert [R.kind(*x) for x in ((0, 2), (3, 3), (4, 3), (9, 5))] == list(R.KINDS)


def result(s, who, value=0.3):
    other = {"player": "app", "app": "player"}[who]
    pair, half = {"pools": 100, "luck": 30.0, "names": 30.0, "facts": 30.0}, {"mulligans": [0.02, -13.0], "costs": {"seen": -6.0}}
    read = {"weaker - two": [-5.0, 0.2], **{p: [value, 0.05] for p in P.PAIRS}}
    return {"set": s, "smoke": False, "sampled": 1500, "read": 1500, "readings": {g: dict(read) for g in P.ALL},
            "deals": {g: [1.0, -1.0] * 5 for g in P.ALL}, "prices": {"1": half, "2": half}, "pools": {who: 1500, other: 0},
            "changed": {p: {who: pair, other: dict.fromkeys(pair, 0)} for p in read},
            "what": {a: dict.fromkeys(P.KINDS, 375) for a in ("shipped", "charges", "all", "frequent", "builder")}}


def test_the_rules():
    good, flat, bad = ({g: [m, 0.04] for g in P.ALL} for m in (0.3, 0.0, -0.3))
    assert P.verdict(good, flat, flat) == "PASSES" and P.verdict(flat, good, good) == "NO GAIN SHOWN"
    assert P.verdict(good, bad, flat) == P.verdict(good, flat, bad) == "GAINS, BUT MAY HARM OTHER SETS"
    both = dict.fromkeys(P.TRIED, "PASSES")
    assert P.offer(both, flat) == "all" and P.offer(both, bad) == "frequent" and P.offer({**both, "all": "NO GAIN SHOWN"}, good) == "frequent"
    assert P.offer(dict.fromkeys(P.TRIED, "NO GAIN SHOWN"), good) == "nothing"


def test_the_report_says_it_all_or_nothing():
    sets = ["KTK", "SNC", "TDM", "BLB", "DFT"]
    res = {w: {s: result(s, w) for s in sets} for w in P.WHO}
    lines, out = P.report(res, sets)
    assert out["offer"] == "all" and "| all | 25.0% | 25.0% | 25.0% | 25.0% |" in lines
    res["app"]["BLB"]["read"] = 100
    assert P.report(res, sets)[1] == {"r0": False}
