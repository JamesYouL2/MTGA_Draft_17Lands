"""The four-rule run's report and rules, for this experiment's heads (PROTOCOL.md).

    python lane_report.py --results RESULTS --prep PREP --src BASE_COPY --judges fit: fit:C.json C.json C+.json D.json \
        --sets ... --drafts 1000 --json out.json

The frozen judges rate a card by its overall win rate alone, so they can't see a
deck whose cards do better in its own pair. The two deciding judges here are the
deck score and C, each with that added: FIT_POINTS win-rate points for each point
of the deck's mean fit, measured on the judges' half of the games.
"""

import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-23-simplify-four"))
import four_report as rep  # noqa: E402

FROZEN = rep.grade.Judge
FIT_POINTS = 2.9

JOINTS = {"count-lane": "both", "deck-lane": "deck-lane-both"}  # each lane head with pair-only
WORDS = {"# Four rules of the draft advisor: each gone, all gone": "# The lane, the 70/30 blend, and one color pair for picks and decks",
         "base and all-four repeated": "base, both and deck-in-lane repeated",
         "## By set (deck score judge; C)": "## By set (deck score + fit; C + fit)"}


def fits(app):
    """{pair: {card name: its win rate in the pair minus its overall one, less the
    pair's own average of that}} from one half's ratings."""
    raw = {}
    for card in {c["name"]: c for c in app.dataset.get_card_ratings().values()}.values():
        groups = card.get("deck_colors", {})
        overall = groups.get("All Decks", {}).get("gihwr")
        for colors, s in groups.items():
            if len(colors) == 2 and overall and s.get("gihwr"):
                raw.setdefault(colors, {})[card["name"]] = (s["gihwr"] - overall, s["samples"])
    out = {}
    for colors, cards in raw.items():
        total = sum(n for _, n in cards.values())
        level = sum(x * n for x, n in cards.values()) / total
        out[colors] = {name: x - level for name, (x, _) in cards.items()}
    return out


def deck_fit(table, spells, colors):
    """Mean fit of the deck's spells in its first two colors; a card not rated in
    the pair counts 0."""
    from src.utils import normalize_color_string

    pair = table.get(normalize_color_string("".join(colors[:2])), {}) if len(colors) > 1 else {}
    n = sum(c["count"] for c in spells)
    return sum(pair.get(c["name"], 0.0) * c["count"] for c in spells) / n if n else 0.0


class Grader(rep.grade.Grader):
    """The frozen judges' deck facts, and the deck's fit."""

    tables = None

    def facts(self, code, record):
        graded = super().facts(code, record)
        if graded is None:
            return None
        b = self.app(code, "b")
        self.tables = self.tables or {}
        if code not in self.tables:
            self.tables[code] = fits(b)
        sim = record["sim"]
        spells, _ = rep.grade.split(b.deck(rep.grade.named(sim["cards"])))
        fit = deck_fit(self.tables[code], spells, sim["full"]["entry"]["colors"])
        return dict(graded[0], fit=fit, deck_score_win=graded[1]), graded[1]


class WithFit:
    """A judge plus the value of fit. judge None is the deck score."""

    def __init__(self, judge):
        self.judge, self.name = judge, (judge.name if judge else "deck score") + " + fit"

    def win(self, facts):
        base = self.judge.win(facts) if self.judge else [f["deck_score_win"] for f in facts]
        return [float(w) + FIT_POINTS * f["fit"] for w, f in zip(base, facts)]


def judge(path):
    """A frozen judge from its file; "fit:FILE" with fit added; "fit:" the deck score with it."""
    if path.startswith("fit:"):
        return WithFit(FROZEN(path[4:]) if path[4:] else None)
    return FROZEN(path)


def beats(sets, a, b):
    """Is head a better than head b, by the 95% lower bound on both deciding judges?"""
    return all(rep.low(rep.combine(rep.paired(sets, a, rep.win(j), base=b))) > 0 for j in rep.RULE_JUDGES)


def choose(passes, beats):
    """What the protocol says to do. beats(a, b): is head a better than head b?"""
    lane = "deck-lane" if passes["deck-lane"] else "count-lane" if passes["count-lane"] else None
    if passes["deck-lane"] and passes["count-lane"] and beats("count-lane", "deck-lane"):
        lane = "count-lane"
    ported = [lane] if lane else []
    if passes["pair-only"] and (not lane or passes[JOINTS[lane]]):
        ported.append("pair-only")
    say = "port " + " and ".join(ported) if ported else "keep both rules"
    if passes["deck-in-lane"] and beats("deck-in-lane", rep.BASE):
        say += "; deck-in-lane won too, and needs a test on top of that first" if ported else "; port deck-in-lane"
    return say


SEEN = {}
CHECK = rep.check


def check(sets, expected, drafts):
    """The four-rule run's checks; keeps the sets for choose()."""
    SEEN["sets"] = sets
    return CHECK(sets, expected, drafts)


rep.check, rep.choose = check, lambda passes: choose(passes, lambda a, b: beats(SEEN["sets"], a, b))
rep.CANDIDATES = ("count-lane", "pair-only", "both", "deck-lane", "deck-lane-both", "deck-in-lane")
rep.HEADS, rep.AGAIN = rep.CANDIDATES + (rep.POWER,), (rep.BASE, "both", "deck-in-lane")
rep.RULE_JUDGES, rep.FACTS = ("deck score + fit", "C + fit"), rep.FACTS + ("fit",)
rep.grade.Judge, rep.grade.Grader = judge, Grader


def main(argv=None):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rep.main(argv)
    finally:
        text = out.getvalue()
        for old, new in WORDS.items():
            text = text.replace(old, new)
        print(text, end="")


if __name__ == "__main__":
    main()
