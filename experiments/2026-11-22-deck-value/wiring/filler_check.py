"""wiring/FILLERS.md: deck value of off-color cards with colorless fillers (as
shipped) and with lane-colored fillers, on drafters' real pools.

    python filler_check.py --src APP --drafts drafts.json.gz \
        --dataset SET_PremierDraft_All_Data.json.gz --limit 120 --out SET.json

APP is a checkout whose src/ has src/advisor/deck_value.py (4.35 or later).
"""

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPLAY = os.path.join(HERE, "..", "..", "..", "Tools", "AdvisorReplay")


def best(full, metrics, dv, db, ds):
    """(score, main pair, fillers played) of the best quick build, as
    deck_value._best_score picks it."""
    builds = []
    for pair in ds.identify_top_pairs(full, metrics, None):
        builds.append((db.build_variant_consistency(full, pair, metrics, None), pair, ()))
        builds.append((db.build_variant_curve(full, pair, metrics, None), pair, ()))
        deck, splash = db.build_variant_greedy(full, pair, metrics, None)
        builds.append((deck, pair + [splash], (splash,)) if splash else (deck, pair, ()))
    deck, colors = db.build_variant_soup(full, metrics, None)
    builds.append((deck, colors[:3] if colors else ["All Decks"], ()))
    out = (0.0, (), 0)
    for deck, colors, splash in builds:
        if not deck:
            continue
        score = db.score_build(deck, colors, len(full), metrics, splash, None)[0]
        if score > out[0]:
            main = tuple(sorted(c for c in colors if c not in splash))
            fill = sum(c.get("count", 1) for c in deck if "Filler" in str(c.get("name", "")))
            out = (score, main, fill)
    return out


def lane_fillers(fillers, lane):
    out = []
    for i, f in enumerate(fillers):
        col = lane[i % 2]
        out.append({**f, "name": f"Lane {i + 1} Filler", "colors": [col],
                    "mana_cost": "{2}{" + col + "}"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--limit", type=int, default=120)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    sys.path.insert(0, os.path.abspath(REPLAY))
    import gzip
    import replay
    from src.advisor import deck_value as dv
    from src.advisor import deck_builder as db
    from src.advisor import deck_scorer as ds
    from src.mana_cost import off_color_requirements

    app = replay.App(args.dataset)
    metrics, name_key = app.metrics, app.constants.DATA_FIELD_NAME
    basics = set(app.constants.BASIC_LANDS)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        data = json.load(f)
    drafts = (data["drafts"] if isinstance(data, dict) else data)[: args.limit]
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
            fa = dv.make_fillers(n_fill, metrics)
            fb = lane_fillers(fa, lane)
            base_a = best(copies + fa, metrics, dv, db, ds)
            base_b = best(copies + fb, metrics, dv, db, ds)
            cards = []
            for c in pack:
                a = best(copies + [c] + fa, metrics, dv, db, ds)
                b = best(copies + [c] + fb, metrics, dv, db, ds)
                cards.append({
                    "name": c[name_key],
                    "off": bool(off_color_requirements(c, lane)),
                    "gihwr": app.gihwr(c),
                    "a": round(a[0] - base_a[0], 4),
                    "b": round(b[0] - base_b[0], 4),
                    "switch_a": a[1] != base_a[1],
                    "fill_a": a[2],
                })
            states.append({"draft": draft["id"], "pack": pack_no, "pick": pick_no,
                           "fillers": n_fill, "lane": lane, "cards": cards})
        print(f"{k + 1}/{len(drafts)} drafts, {len(states)} states, {time.time() - t0:.0f}s", flush=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"states": states, "seconds": time.time() - t0}, f)


if __name__ == "__main__":
    main()
