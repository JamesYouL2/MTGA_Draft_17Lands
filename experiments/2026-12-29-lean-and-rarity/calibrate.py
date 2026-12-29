"""How strong must the pack 1 multiplier be for the advisor to leave its colors where leaving starts to pay?

    python calibrate.py --src APP --ratings ratings_a.json.gz --drafts drafts.json.gz --first 0 --n 20 --out out.json

Reads picks only, never a result. For each multiplier: at picks 2 to 10 of real first packs, does the advisor's top card
stay in the pool's top two colors, against how much better (points of GIH WR) the best card outside them is? The pool is
the one the shipped advisor drafts from these packs.
"""

import argparse
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("AdvisorReplay", "Experiments"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", p))
import replay  # noqa: E402

import arms  # noqa: E402

MULTIPLIERS = (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--src", "--ratings", "--drafts", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--n", type=int, default=20)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(a.src))
    app = replay.App(a.ratings)
    from src.card_utils import overall_win_rate

    mean = app.metrics.get_metrics("All Decks", "gihwr")[0]
    with gzip.open(a.drafts, "rt", encoding="utf-8") as f:
        drafts = json.load(f)[a.first : a.first + a.n]
    rows = []
    for d in drafts:
        pool = []
        for pack_no, pick, _, names, _ in d["picks"]:
            if pack_no != 1 or pick > 10:
                break
            pack, have = app.cards(names), app.cards(pool)
            shipped = app.advise(pack, have, pack_no, pick)
            pool = pool + [max(shipped, key=shipped.get)]
            if pick == 1:
                continue
            q = {c["name"]: overall_win_rate(c) - mean for c in pack}
            col = {c["name"]: set(c["colors"] or []) for c in pack}
            weight = dict.fromkeys("WUBRG", 0.0)
            for c in have:
                if "Land" not in c["types"]:
                    for x in c["colors"] or []:
                        weight[x] += max(0.2, overall_win_rate(c) - mean + 4) / len(c["colors"])
            lane = {x for x in sorted(weight, key=lambda x: -weight[x])[:2] if weight[x] > 0}
            spells = {c["name"] for c in pack if "Land" not in c["types"] and c["colors"] and overall_win_rate(c)}
            ins, outs = {n for n in spells if col[n] <= lane}, {n for n in spells if not col[n] <= lane}
            if not ins or not outs:
                continue
            gap = max(q[n] for n in outs) - max(q[n] for n in ins)
            tops = []
            for m in MULTIPLIERS:
                with arms.leaning(lambda n, m=m: m):
                    s = app.advise(pack, have, pack_no, pick)
                top = max(s, key=s.get)
                tops.append(None if top not in spells else int(top in ins))
            rows.append([pick, gap, tops])
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rows, f)


if __name__ == "__main__":
    main()
