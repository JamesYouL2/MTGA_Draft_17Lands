"""Report and rules (PROTOCOL.md), on the replacement-value run's report.

    python level_report.py --heads HEAD ... --repeated HEAD ... --results RESULTS --prep PREP \
        --src BASE_COPY --judges fit: fit:C.json C.json C+.json D.json --sets ... --drafts 1000 --json out.json
"""

import argparse
import contextlib
import importlib.util
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mine = sys.modules.pop("heads", None)  # that folder has its own heads.py
rr = load("repl_report", os.path.join(HERE, "..", "2026-12-25-replacement-value", "repl_report.py"))
sys.modules.pop("heads", None)
if mine:
    sys.modules["heads"] = mine
rep = rr.rep
FIXED = ("down15", "up15", "up30", "up45")
CURVES = ("picks-left", "pool")  # simplest first
SURE = 2.9   # SEs: about 14 comparisons, 5% in all
WORTH = 0.03  # points a curve must add over the simpler choice


def choose(ok, value, beats):
    """ok[h]: passes, beats base and the frozen judges agree. value(h): mean reading
    of the frozen deck score and C, head minus base. beats(a, b): surely better on
    both deciding judges?"""
    fixed = [h for h in FIXED if ok[h]]
    chosen = max(fixed, key=value) if fixed else rep.BASE
    worth = lambda h: 0.0 if h == rep.BASE else value(h)  # noqa: E731
    for h in CURVES:
        if ok[h] and beats(h, chosen) and value(h) - worth(chosen) >= WORTH:
            chosen = h
    if chosen == rep.BASE:
        return "keep the average"
    return f"port {chosen}" + (" (the highest level tested: try higher ones)" if chosen == FIXED[-1] else "")


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--heads", nargs="+", required=True)
    args, _ = ap.parse_known_args(argv)

    def reading(h, judge, base=rep.BASE):
        return rep.combine(rep.paired(rr.SEEN["sets"], h, rep.win(judge), base=base))

    def beats(a, b):
        return all(rep.z(reading(a, j, b)) > SURE for j in rr.JUDGES)

    def value(h):
        return sum(reading(h, j)[0] for j in rr.FROZEN_TWO) / 2

    def confirm(full, *_):
        ok = {h: full[h] and beats(h, rep.BASE) and all(rep.low(reading(h, j)) > 0 for j in rr.FROZEN_TWO) for h in args.heads}
        return choose(ok, value, beats)

    rr.confirm = confirm
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rr.main(["--stage", "confirm"] + (argv if argv is not None else sys.argv[1:]))
    finally:
        print(out.getvalue().replace("# Value to the deck over a replacement card: confirm", "# How good a card an empty slot counts as"), end="")


if __name__ == "__main__":
    main()
