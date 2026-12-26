import json
import os
import subprocess
import sys

import pytest

import heads  # before the report: earlier runs' folders have a heads.py too
import lands
import bonus_report as br

APP = os.environ.get("APP_COPY")
ALL = br.LAND + ("both",) + br.WEIGHTS + br.STACKED


def test_heads_are_the_reports():
    assert set(heads.HEADS) == set(ALL) | {"gihwr-only"}
    with pytest.raises(SystemExit):
        heads.edit({heads.ENGINE: "", heads.VALUE: ""}, "bonus")


def test_advisor_and_judge_price_a_land_alike():
    """The advisor's own copy of the land rules against the experiment's, with no value of the land's own."""
    space = {}
    code = heads.LAND_CODE.replace("from src.card_utils import overall_win_rate\n", "").replace("from src.constants import BASIC_LANDS\n", "BASIC_LANDS = []\n")
    exec(code, space)
    texts = ["This land enters tapped.\n{T}: Add {W} or {U}.", "({T}: Add {W}.)\n{3}{W}, {T}: Put a counter.", "{T}: Add {C}.\n{4}, {T}: Look.",
             "{T}, Sacrifice this land: Search your library for a basic land card, put it onto the battlefield tapped."]
    for text, kind in zip(texts, ("dual", "one", "none", "fetch")):
        for iwd in (-2.0, 3.0):
            card = {"name": "X", "types": ["Land"], "oracle_text": text, "deck_colors": {"All Decks": {"gihwr": 55.0, "iwd": iwd}}}
            assert space["land_points"](card, ["W", "U"]) == pytest.approx(lands.points(card, ["W", "U"], {}))
            assert lands.points(card, ["W", "U"], {"X": {kind: 9.0}}) == 9.0
    dual = {"name": "X", "types": ["Land"], "oracle_text": texts[0], "deck_colors": {}}
    assert space["land_points"](dual, ["W", "B"]) == pytest.approx(0.279) and space["land_points"](dual, []) == pytest.approx(0.177)
    assert space["land_points"]({"name": "Bear", "types": ["Creature"]}) is None


def test_own_values_are_pulled_toward_the_prior():
    rows = [{"set": "A", "land": f"L{i}", "kind": "dual", "group": "two colors", "value": 0.177 + x, "se": 0.1} for i, x in enumerate((1.0, -1.0, 1.0, -1.0))]
    out, sd = lands.table([{"lands": rows}], lambda s, n: None)
    assert sd == pytest.approx(0.995, abs=0.01)
    assert 1.1 < out["A"]["L0"]["dual"] < 1.177
    rows = [dict(r, value=0.177 + (r["value"] - 0.177) * 0.05) for r in rows]
    out, sd = lands.table([{"lands": rows}], lambda s, n: None)
    assert sd == 0 and out["A"]["L0"]["dual"] == pytest.approx(0.177)


CODE = '''
import json
from types import SimpleNamespace
from src.advisor.engine import DraftAdvisor
m = SimpleNamespace(get_metrics=lambda *a: (55.0, 4.0))
def card(n, wr, c="W", types=("Creature",), text="", iwd=0.0):
    return {"name": n, "types": list(types), "colors": list(c), "mana_cost": "" if "Land" in types else "{1}{%s}" % c[0], "cmc": 2, "tags": [], "oracle_text": text,
            "deck_colors": {"All Decks": {"gihwr": wr, "iwd": iwd, "alsa": 3.0}}}
pool = [card(f"w{i}", 57.0) for i in range(9)] + [card(f"u{i}", 57.0, "U") for i in range(8)]
pack = [card("Good", 58.0), card("Fine", 55.5), card("Bad", 50.0), card("Temple", 58.0, "W", ("Land",), "({T}: Add {W}.)", 6.8), card("Dual", 55.0, "WU", ("Land",), "{T}: Add {W} or {U}.", 0.7)]
print(json.dumps({r.card_name: r.contextual_score for r in DraftAdvisor(m, pool).evaluate_pack(pack, 5, current_pack=2)}))
'''


@pytest.mark.skipif(not APP, reason="APP_COPY not set")
def test_what_the_heads_do(tmp_path):
    def run(head):
        folder = APP
        if head != "base":
            folder = str(tmp_path / head)
            os.makedirs(folder)
            subprocess.run([sys.executable, heads.__file__, APP, folder, head], check=True)
        r = subprocess.run([sys.executable, "-c", CODE], cwd=folder, capture_output=True, text=True, check=True)
        return json.loads(r.stdout)

    base = run("base")
    got = {h: run(h) for h in ("bonus", "strong", "rating", "both", "both-w0.5", "w2")}
    assert max(base, key=base.get) == "Good"
    for h in ("bonus", "strong", "both"):
        assert max(got[h], key=got[h].get) == "Temple"
    assert got["rating"]["Temple"] > base["Temple"] and got["both"]["Temple"] > got["bonus"]["Temple"]
    gap = lambda s: s["Dual"] - s["Bad"]  # noqa: E731
    assert gap(got["bonus"]) > gap(got["strong"])
    assert base != got["w2"] and got["both"] != got["both-w0.5"]


def test_choose():
    v = {"strong": .10, "bonus": .12, "rating": .05, "both": .15, "w0.5": .03, "w1.5": .04, "w2": .02, "both-w0.5": .10, "both-w1.5": .20}

    def f(ok, *wins, value=v):
        return br.choose({h: h in ok for h in ALL}, value.get, lambda a, b: (a, b) in wins)

    assert f([]) == "keep the advisor as it is"
    assert f(["strong", "bonus"]) == "port bonus"
    assert f(["bonus", "both"]) == "port bonus"
    assert f(["bonus", "both"], ("both", "bonus")) == "port both"
    assert f(["bonus", "both"], ("both", "bonus"), value=dict(v, both=.13)) == "port bonus"
    assert f(["both", "both-w1.5"], ("both-w1.5", "both")) == "port both-w1.5"
    assert f(["both", "both-w1.5"]) == "port both"
    assert f(["w0.5", "w1.5"]) == "port w1.5"
    assert f(["bonus", "w1.5"]).startswith("port bonus; w1.5 won too")
