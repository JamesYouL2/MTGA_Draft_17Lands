"""Report and rules of both stages (PROTOCOL.md), on the lane run's report.

    python repl_report.py --stage tune|confirm --heads HEAD ... --repeated HEAD ... \
        --results RESULTS --prep PREP --src BASE_COPY --judges fit: fit:C.json C.json C+.json D.json \
        --sets ... --drafts 320 --json out.json

The deciding judges are the lane run's two (deck score and C, each plus the deck's
fit) with the value of the deck's nonbasic lands added, read on the judges' half.
"""

import argparse
import contextlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heads as built  # noqa: E402  (before the lane run's folder, which has a heads.py too)

sys.path.insert(0, os.path.join(HERE, "..", "2026-12-24-lane-and-blend"))
import lane_report as lane  # noqa: E402

rep = lane.rep
SPELLS = 23
MISSING = 0.05  # how much further short of 23 spells the decks may be, on average
SMALL = ("floor", "points")
SINGLES, JOINT = ("floor", "r0.0"), "r0.0-floor"  # stage 2
FROZEN_TWO = ("deck score", "C")


def land_credit(lands, spells, colors):
    """Win-rate points a deck of one or two colors gains from its nonbasic lands
    over basics. A land with no rating counts 0."""
    from src import constants
    from src.advisor.deck_builder import active_deck_colors
    from src.mana_cost import mana_color_demand
    from src.utils import normalize_color_string

    active = active_deck_colors(mana_color_demand(spells, colors))
    if not 1 <= len(active) <= 2:
        return 0.0
    pair, total = normalize_color_string("".join(active)), 0.0
    for card in lands:
        if "Basic" in card.get("types", []) or card.get("name") in constants.BASIC_LANDS:
            continue
        for group in (pair, "All Decks"):
            s = card.get("deck_colors", {}).get(group) or {}
            if float(s.get("gihwr") or 0) > 0 and float(s.get("gnswr") or 0) > 0:
                total += card.get("count", 1) * built.LAND_CONSTS["seen"] * (float(s.get("iwd") or 0) - built.LAND_CONSTS["basic"])
                break
    return total


class Grader(lane.Grader):
    """The lane run's deck facts, the lands' value and the spells short of a deck."""

    def facts(self, code, record):
        graded = super().facts(code, record)
        if graded is None:
            return None
        sim = record["sim"]
        spells, lands = rep.grade.split(self.app(code, "b").deck(rep.grade.named(sim["cards"])))
        return dict(
            graded[0],
            land_value=land_credit(lands, spells, sim["full"]["entry"]["colors"]),
            missing=float(max(0, SPELLS - sum(c["count"] for c in spells))),
        ), graded[1]


class WithLands(lane.WithFit):
    def __init__(self, judge):
        super().__init__(judge)
        self.name += " + lands"

    def win(self, facts):
        return [w + f["land_value"] for w, f in zip(super().win(facts), facts)]


def judge(path):
    if path.startswith("fit:"):
        return WithLands(lane.FROZEN(path[4:]) if path[4:] else None)
    return lane.FROZEN(path)


JUDGES = ("deck score + fit + lands", "C + fit + lands")


def twin(head):
    """The head without its land term."""
    return head.replace("-halflands", "").replace("-lands", "")


def tune(value, beats):
    """The heads the confirmation runs. value(h): mean reading of the deciding
    judges, head minus base; beats(a, b): is a clearly better on both?"""
    reps = [h for h in rep.CANDIDATES if h.startswith("r") and twin(h) == h]
    top = max(reps, key=value)
    # Today's scaling and the measured level unless the best is clearly better.
    first = f"r{built.MEASURED}"
    chosen = next((h for h in (first, first + "-points") if not beats(top, h)), top)
    out = [chosen]
    end = "-points" if chosen.endswith("-points") else ""
    land = max((f"{first}-{k}{end}" for k in ("lands", "halflands")), key=value)
    if beats(land, twin(land)):
        out.append(chosen.removesuffix("-points") + "-" + land.split("-")[1] + end)
    small = max(SMALL, key=value)
    if beats(small, rep.BASE):
        out.append(small)
    return out


def confirm(passes, beats, agrees):
    """What is ported (STAGE2.md). agrees(h): the frozen deck score and C see a gain too."""
    ok = {h: passes[h] and beats(h, rep.BASE) and agrees(h) for h in rep.CANDIDATES}
    if ok[JOINT] and all(beats(JOINT, h) for h in SINGLES):
        return f"port {JOINT}"
    floor, fixed = SINGLES
    if ok[floor] and not (ok[fixed] and beats(fixed, floor)):
        return f"port {floor}"
    if ok[fixed]:
        return f"port {fixed}"
    return f"port {JOINT}" if ok[JOINT] else "keep today's deck value"


SEEN = {}
CHECK = rep.check


def check(sets, expected, drafts):
    SEEN["sets"] = sets
    return CHECK(sets, expected, drafts)


def missing(head):
    return rep.combine(rep.paired(SEEN["sets"], head, lambda d: d["graded"]["facts"]["missing"]))


def value(head):
    return sum(rep.combine(rep.paired(SEEN["sets"], head, rep.win(j)))[0] for j in JUDGES) / 2


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--stage", choices=("tune", "confirm"), required=True)
    ap.add_argument("--heads", nargs="+", required=True)
    ap.add_argument("--repeated", nargs="+", required=True)
    args, rest = ap.parse_known_args(argv)
    rep.CANDIDATES, rep.AGAIN = tuple(args.heads), (rep.BASE,) + tuple(args.repeated)
    rep.HEADS = rep.CANDIDATES + (rep.POWER,)
    rep.RULE_JUDGES, rep.FACTS = JUDGES, rep.FACTS + ("land_value", "missing")
    rep.grade.Judge, rep.grade.Grader, rep.check = judge, Grader, check

    def beats(a, b):
        return lane.beats(SEEN["sets"], a, b)

    def agrees(h):
        return all(rep.low(rep.combine(rep.paired(SEEN["sets"], h, rep.win(j)))) > 0 for j in FROZEN_TWO)

    def choose(passes):
        full = {h: passes[h] and rep.high(missing(h)) < MISSING for h in rep.CANDIDATES}
        short = [h for h in passes if h in full and passes[h] and not full[h]]
        say = "confirm " + ", ".join(tune(value, beats)) if args.stage == "tune" else confirm(full, beats, agrees)
        return say + (f" (fail on spells short of a deck: {', '.join(short)})" if short else "")

    rep.choose = choose
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rep.main(rest)
    finally:
        text = out.getvalue()
        for old, new in {
            "# Four rules of the draft advisor: each gone, all gone": f"# Value to the deck over a replacement card: {args.stage}",
            "base and all-four repeated": "base and the repeated heads",
            "(deck score judge; C)": "(the two deciding judges)",
        }.items():
            text = text.replace(old, new)
        print(text, end="")
    # Stage 1 is read even if rank regret has no power on its few drafts.
    if args.stage == "tune":
        print("**Heads for stage 2:** " + ", ".join(tune(value, beats)))


if __name__ == "__main__":
    main()
