"""wiring/QUALITY.md: deck value with fillers rated at the set mean (shipped),
mean - 0.5 SD and mean - 1 SD, on drafters' real pools.

    python quality_check.py --src APP --drafts drafts.json.gz \
        --dataset SET.json.gz --first 0 --limit 30 --out part0.json
"""

import argparse
import gzip
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPLAY = os.path.join(HERE, "..", "..", "..", "Tools", "AdvisorReplay")
LEVELS = {"mean": 0.0, "m05": 0.5, "m10": 1.0}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--set", default="")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--limit", type=int, default=120)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    sys.path.insert(0, os.path.abspath(REPLAY))
    import replay
    from filler_check import best
    from src.advisor import deck_value as dv
    from src.advisor import deck_builder as db
    from src.advisor import deck_scorer as ds
    from src.mana_cost import off_color_requirements

    app = replay.App(args.dataset)
    metrics, name_key = app.metrics, app.constants.DATA_FIELD_NAME
    mean, sd = metrics.get_metrics("All Decks", "gihwr")
    mean, sd = mean or dv.FILLER_GIHWR_FALLBACK, sd or 4.0
    basics = set(app.constants.BASIC_LANDS)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        data = json.load(f)
    drafts = (data["drafts"] if isinstance(data, dict) else data)[args.first: args.first + args.limit]
    states, t0 = [], time.time()
    for k, draft in enumerate(drafts):
        pool_names = []
        for pack_no, pick_no, taken, pack_names, by_card in draft["picks"]:
            pool_names = replay.in_pick_order(pool_names, by_card)
            if pack_no < 2:
                continue
            pool = app.cards(pool_names)
            lane = app.DraftAdvisor(metrics, pool).main_colors[:2]
            if len(lane) < 2:
                continue
            seen, pack = set(), []
            for c in app.cards(pack_names):
                n = c[name_key]
                if n not in seen and n not in basics:
                    seen.add(n)
                    pack.append({**c, "count": 1})
            if len(pack) < 2:
                continue
            copies = dv._single_copies(pool)
            n_fill = dv.filler_count(len(copies))
            shipped = dv.make_fillers(n_fill, metrics)
            values = {}
            for level, k_sd in LEVELS.items():
                wr = mean - k_sd * sd
                fill = [{**f, "deck_colors": {"All Decks": {"gihwr": wr}}} for f in shipped]
                base = best(copies + fill, metrics, dv, db, ds)[0]
                values[level] = [round(best(copies + [c] + fill, metrics, dv, db, ds)[0] - base, 4)
                                 for c in pack]
            cards = [{"name": c[name_key], "off": bool(off_color_requirements(c, lane)),
                      "gihwr": app.gihwr(c), **{lv: values[lv][i] for lv in LEVELS}}
                     for i, c in enumerate(pack)]
            states.append({"draft": draft["id"], "pack": pack_no, "pick": pick_no,
                           "fillers": n_fill, "lane": lane, "cards": cards})
        print(f"{k + 1}/{len(drafts)} drafts, {len(states)} states, {time.time() - t0:.0f}s", flush=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": args.set, "mean": mean, "sd": sd, "states": states,
                   "seconds": time.time() - t0}, f)


if __name__ == "__main__":
    main()
