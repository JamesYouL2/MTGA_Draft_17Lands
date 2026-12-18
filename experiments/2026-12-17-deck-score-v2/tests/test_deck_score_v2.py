"""E3's bad decks, the sign-constrained fit, and the report's checks and rules."""

import copy

import numpy as np

import guard
import v2_fit
import v2_report
from test_same_pool import fake_record

import same_pool

REQUIRED = [r for r in same_pool.ROLES if r not in same_pool.OPTIONAL]


# ---------------------------------------------------------------- guard.py

def spell(name, wr, cmc, colors=("W",)):
    return {"name": name, "types": ["Creature"], "colors": list(colors), "cmc": cmc, "wr": wr, "count": 1}


def basic(color):
    return {"name": guard.BASIC_OF[color], "types": ["Land", "Basic"], "colors": [color], "count": 1}


def deck_and_sideboard():
    spells = [spell(f"s{i}", 50 + i, 1 + i % 5) for i in range(23)]
    deck = spells + [dict(basic("W"), count=9), dict(basic("B"), count=8)]
    sb = [spell("good", 70, 2), spell("bad", 40, 7), spell("worse", 39, 6), spell("blue", 80, 1, ("U",)),
          spell("fine", 60, 3)]
    return deck, sb


def run_changes(deck, sb):
    return guard.changes(deck, sb, ["W", "B"], lambda c: c["wr"], lambda c: c["cmc"],
                         lambda c, cols: set(c["colors"]) <= set(cols), basic)


def count(cards, test=lambda c: True):
    return sum(c["count"] for c in cards if test(c))


def test_every_change_keeps_40_cards_and_makes_its_land_count():
    deck, sb = deck_and_sideboard()
    out = run_changes(deck, sb)
    assert set(out) == set(guard.CHANGES)
    land = lambda c: "Land" in c["types"]
    for change, cards in out.items():
        assert count(cards) == 40, change
    assert count(out["15 lands"], land) == 15
    assert count(out["19 lands"], land) == 19
    assert count(out["weak filler"], land) == count(out["top-heavy"], land) == 17


def test_changes_use_castable_sideboard_spells_the_right_way():
    deck, sb = deck_and_sideboard()
    out = run_changes(deck, sb)
    names = lambda change: {c["name"] for c in out[change]}
    assert "blue" not in set().union(*(names(c) for c in out))  # off-color, never added
    assert {"good", "fine"} <= names("15 lands")  # the two best castable
    assert {"bad", "worse"} <= names("weak filler") and not {"s22", "s21"} & names("weak filler")
    assert {"bad", "worse"} <= names("top-heavy")
    assert not {"s0", "s1"} & names("19 lands")  # the two weakest left


def test_no_change_without_sideboard_spells():
    deck, _ = deck_and_sideboard()
    out = run_changes(deck, [])
    assert set(out) == {"19 lands"}


# ---------------------------------------------------------------- v2_fit.py

def test_the_sequence_is_nested_and_ends_with_cplus_columns():
    seq = v2_fit.sequence()
    names = list(seq)
    assert names == ["V1", "V2", "V3", "V4", "V5"]
    for a, b in zip(names, names[1:]):
        assert seq[b][:len(seq[a])] == seq[a]
    from frozen import BLOCKS, columns

    assert set(seq["V5"]) == set(columns(BLOCKS["C+"][1]))
    assert set(seq["V4"]) == set(columns(BLOCKS["C"][1]))


class FakeDecks:
    """n decks, one cell each; wins depend on score (+), q_mean (+) and q_sd (+, a wrong sign)."""

    def __init__(self, n=4000, seed=0):
        from judge2 import TERMS
        from judge3 import LAND_FACTS, SPELL_FACTS

        rng = np.random.default_rng(seed)
        self.n = n
        self.score = rng.normal(0, 5, n)
        self.terms = rng.normal(0, 1, (n, len(TERMS)))
        self.spell = rng.normal(0, 1, (n, len(SPELL_FACTS)))
        self.land = rng.normal(0, 1, (n, len(LAND_FACTS)))
        q_sd = self.spell[:, list(SPELL_FACTS).index("q_sd")]
        q_mean = self.spell[:, list(SPELL_FACTS).index("q_mean")]
        p = 1 / (1 + np.exp(-(0.08 * self.score + 0.4 * q_sd + 0.2 * q_mean)))
        self.c_deck = np.arange(n)
        self.c_games = np.full(n, 20.0)
        self.c_wins = rng.binomial(20, p).astype(float)

    def block(self, name):
        return self.score[:, None] if name == "score" else {"terms": self.terms, "spell": self.spell,
                                                           "land": self.land}[name]


def test_fit_drops_a_wrong_signed_column_and_keeps_the_rest():
    S = FakeDecks()
    ctrl = np.ones((S.n, 1))
    spec = v2_fit.fit_v(S, "V", ["score", "q_sd", "q_mean"], ctrl)
    assert spec["dropped"] == ["q_sd"]
    assert spec["columns"] == ["score", "q_mean"]
    assert spec["beta"][0] > 0
    free = v2_fit.fit_v(S, "V", ["score", "q_sd"], ctrl, signs={"score": +1})
    assert free["dropped"] == [] and free["beta"][1] > 0


def test_v0_puts_the_deck_score_on_its_own_scale():
    S = FakeDecks(n=50)
    spec = v2_fit.v0_spec(S)
    part = v2_fit.part_of(spec, S)
    np.testing.assert_allclose(part, v2_fit.POINT * S.score)
    # rating = 75 + (part - part_mean) / POINT: the deck score less a constant.
    rating = 75 + (part - spec["part_mean"]) / v2_fit.POINT
    np.testing.assert_allclose(np.diff(rating), np.diff(S.score))


# ---------------------------------------------------------------- v2_report.py

def record(i, first_cards, first_win, guard_v=None, guard_win=None):
    r = fake_record(i, {r: 50.0 for r in REQUIRED})
    r["decks"][r["roles"]["first"]]["cards"] = dict(first_cards)
    r["decks"][r["roles"]["first"]]["win"] = {
        g: {j: first_win for j in same_pool.JUDGE_NAMES} for g in same_pool.GRADINGS}
    r["guard"], r["guard_v"] = {}, {}
    for change, v in (guard_v or {}).items():
        r["decks"].append({"cards": {"G": 40}, "roles": [], "guard": change, "n_cards": 40, "judged": True,
                           "from_pool": True, "win": {
            g: {j: guard_win[change] for j in same_pool.JUDGE_NAMES} for g in same_pool.GRADINGS}})
        r["guard"][change] = len(r["decks"]) - 1
        r["guard_v"][change] = v
    return r


def runs(per_label):
    """The runs as the report holds them: each output checked and slimmed (v2_report.load)."""
    wrap = lambda recs, label: {"MKM": v2_report.prepare(
        {"set": "MKM", "records": copy.deepcopy(recs), "sampled": {"main": len(recs)}, "left_out": [],
         "decks_only": False, "label": label, "scorer": None if label == "V0" else f"{label}.json",
         "guard_spec": "V0.json" if label == "V0" else f"{label}.json"}, v2_report.slim)}
    return {label: wrap(recs, label) for label, recs in per_label.items()}


FIT = {"split": {"development ids sha256": "a", "evaluation ids sha256": "b"},
       "V": {v: {} for v in v2_report.LABELS}, "E1": {v: {} for v in v2_report.LABELS}}


def test_p0_passes_when_every_v_has_the_same_pools_and_builds():
    recs = [record(0, {"A": 23, "Plains": 17}, 50.0)]
    assert v2_report.p0(runs({v: recs for v in v2_report.LABELS}), ["MKM"], FIT) == []


def test_p0_catches_a_missing_scorer_different_builds_and_a_shared_split():
    recs = [record(0, {"A": 23, "Plains": 17}, 50.0)]
    r = runs({v: recs for v in v2_report.LABELS})
    r["V2"]["MKM"]["scorer"] = None
    assert any("V2 MKM: scorer" in f for f in v2_report.p0(r, ["MKM"], FIT))
    other = [record(0, {"A": 23, "Plains": 17}, 50.0)]
    other[0]["decks"][other[0]["roles"]["human"]]["cards"] = {"H": 23, "Swamp": 17}
    other[0]["generated"] = [other[0]["roles"]["human"]]
    r = runs({**{v: recs for v in v2_report.LABELS}, "V3": other})
    assert any("builds different decks" in f for f in v2_report.p0(r, ["MKM"], FIT))
    same = dict(FIT, split={"development ids sha256": "a", "evaluation ids sha256": "a"})
    assert any("same" in f for f in v2_report.p0(runs({v: recs for v in v2_report.LABELS}), ["MKM"], same))


def test_paired_reading_is_first_v_minus_first_v0():
    base = [record(i, {"A": 23, "Plains": 17}, 50.0) for i in range(3)]
    head = [record(i, {"B": 23, "Plains": 17}, 51.0 + i) for i in range(3)]
    d = v2_report.paired(runs({"V0": base, "V1": head}), "V1", "V0", "C", "rule", ["MKM"])
    np.testing.assert_allclose(d["MKM"], [1.0, 2.0, 3.0])


def test_e3_shares_and_its_ceiling():
    recs = [record(i, {"A": 23, "Plains": 17}, 50.0,
                   guard_v={"15 lands": 1.0 if i < 3 else -1.0, "19 lands": -1.0},
                   guard_win={"15 lands": 49.0, "19 lands": 51.0 if i == 0 else 49.0}) for i in range(10)]
    sh = v2_report.e3(runs({"V1": recs}), "V1", ["MKM"])
    assert sh["15 lands"] == {"pools": 10, "V": 0.3, "C+": 0.0, "deck score": 0.0}
    assert sh["19 lands"]["V"] == 0.0 and sh["19 lands"]["C+"] == 0.1
    ok = v2_report.e3_pass(sh)
    assert ok == {"15 lands": False, "19 lands": True}
    # The ceiling is 2x the judges' share when that is above 10%.
    assert v2_report.e3_pass({"x": {"V": 0.5, "C+": 0.3, "deck score": 0.0}}) == {"x": True}
    assert v2_report.e3_pass({"x": {"V": 0.1, "C+": 0.0, "deck score": 0.0}}) == {"x": True}


def test_choice_is_the_smallest_v_near_the_best_gain():
    rule = lambda q, gain, c=None: {"qualifies": q, "gain (mean of C_e, C+_e)": gain,
                                    "C_e": gain if c is None else c}
    rules = {"V1": rule(True, 0.20), "V2": rule(True, 0.30), "V3": rule(False, 0.90),
             "V4": rule(True, 0.35), "V5": rule(True, 0.36)}
    assert v2_report.choose(rules)[1] == "V2"  # 0.30 >= 0.8 x 0.36
    verdict, chosen = v2_report.choose({**rules, "V2": rule(True, 0.30, c=0.05)})
    assert chosen is None and "V2" in verdict and "no practical gain" in verdict
    assert v2_report.choose({v: rule(False, 1.0) for v in rules})[1] is None
    assert v2_report.choose({v: rule(v == "V1", 0.2) for v in rules})[1] == "V1"
