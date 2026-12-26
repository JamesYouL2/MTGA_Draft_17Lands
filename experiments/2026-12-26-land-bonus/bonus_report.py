"""Report and rules (PROTOCOL.md), on the replacement-value run's report.

    python bonus_report.py --lands lands.json --heads HEAD ... --repeated HEAD ... --results RESULTS --prep PREP \
        --src BASE_COPY --judges fit: fit:C.json C.json C+.json D.json lands:D.json --sets ... --drafts 1000 --json out.json
"""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lands as priced  # noqa: E402

spec = importlib.util.spec_from_file_location("level_report", os.path.join(HERE, "..", "2026-12-25-replacement-level", "level_report.py"))
level = importlib.util.module_from_spec(spec)
spec.loader.exec_module(level)
rr = level.rr
rep = rr.rep

LAND = ("strong", "bonus", "rating")
WEIGHTS = ("w0.5", "w1.5", "w2")
STACKED = ("both-w0.5", "both-w1.5")
SURE = 3.0    # SEs: about 20 comparisons, 5% in all
WORTH = 0.02  # points a more complex choice must add over a simpler one
GUARDED = ("C+", "D + lands")
KNOWN, NOW = {}, {}


def land_credit(cards, spells, colors):
    from src.advisor.deck_builder import active_deck_colors
    from src.mana_cost import mana_color_demand

    active = active_deck_colors(mana_color_demand(spells, colors))
    if not 1 <= len(active) <= 2:
        return 0.0
    return sum(c.get("count", 1) * priced.points(c, active, KNOWN.get(NOW["set"], {})) for c in cards)


class Grader(rr.Grader):
    def facts(self, code, record):
        NOW["set"] = code
        return super().facts(code, record)


class DWithLands:
    def __init__(self, judge):
        self.judge, self.name = judge, judge.name + " + lands"

    def win(self, facts):
        return [float(w) + f["land_value"] for w, f in zip(self.judge.win(facts), facts)]


JUDGE = rr.judge


def judge(path):
    return DWithLands(rr.lane.FROZEN(path[6:])) if path.startswith("lands:") else JUDGE(path)


def verdict(all_sets, per_set, rank):
    """The four rules, with D counting the lands too: alone it can't see them."""
    worse = sorted(c for c in per_set["C"] if all(rep.high(per_set[j][c]) < -rep.MARGIN for j in rep.RULE_JUDGES))
    out = {"1. not worse": all(rep.low(all_sets[j]) > -rep.MARGIN for j in rep.RULE_JUDGES),
           "2. rank regret": rank[0] < 2 * rank[1] or rank[0] <= 0,
           "3. no set worse": not worse,
           "4. C+ and D guard": all(rep.low(all_sets[j]) > -rep.GUARD for j in GUARDED)}
    return out, all(out.values()), worse


def choose(ok, value, beats):
    """ok[h]: passes and surely beats base. value(h): mean of the deciding judges, head minus base.
    beats(a, b): surely better on both?"""
    def adds(a, b):
        return ok[a] and (b is None or (beats(a, b) and value(a) - value(b) >= WORTH))

    land = max((h for h in LAND if ok[h]), key=value, default=None)
    if adds("both", land):
        land = "both"
    weight = max((h for h in WEIGHTS if ok[h]), key=value, default=None)
    if land == "both":
        best = max((h for h in STACKED if adds(h, "both")), key=value, default=None)
        return f"port {best or 'both'}"
    if land and weight:
        return f"port {land}; {weight} won too, and needs a test on top of it"
    return f"port {land or weight}" if land or weight else "keep the advisor as it is"


def main(argv=None):
    argv = list(argv if argv is not None else sys.argv[1:])
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--lands", required=True)
    args, rest = ap.parse_known_args(argv)
    with open(args.lands, encoding="utf-8") as f:
        KNOWN.update(json.load(f))

    def reading(h, j, base=rep.BASE):
        return rep.combine(rep.paired(rr.SEEN["sets"], h, rep.win(j), base=base))

    def beats(a, b):
        return all(rep.z(reading(a, j, b)) > SURE for j in rr.JUDGES)

    def value(h):
        return sum(reading(h, j)[0] for j in rr.JUDGES) / 2

    def confirm(full, *_):
        # The weights change no land, so the frozen deck score and C must see their gain too.
        ok = {h: full[h] and beats(h, rep.BASE) and (h not in WEIGHTS or all(rep.low(reading(h, j)) > 0 for j in rr.FROZEN_TWO)) for h in full}
        return choose(ok, value, beats)

    rr.land_credit, rr.Grader, rr.judge, rr.confirm, rep.verdict = land_credit, Grader, judge, confirm, verdict
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rr.main(["--stage", "confirm"] + rest)
    finally:
        print(out.getvalue().replace("# Value to the deck over a replacement card: confirm", "# Lands in the advisor, and the weight of value to the deck"), end="")


if __name__ == "__main__":
    main()
