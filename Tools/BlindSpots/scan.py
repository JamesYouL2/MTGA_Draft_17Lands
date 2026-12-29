"""What the advisor would take where strong players took something else.

    python scan.py --src APP --drafts drafts.json.gz --dataset ratings_a.json.gz --label main --out scan.json

Strong: a 60%+ game win rate over 50 or more games. Picks 1 to 9 of each pack.
Each row is [draft, pack, pick, card taken, the advisor's top card, rank of the card taken].
"""

import argparse
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "AdvisorReplay"))
import replay  # noqa: E402

SKILL, GAMES, LAST_PICK = 0.60, 50, 9


def strong(drafts):
    return [d for d in drafts if (d["skill"] or 0) >= SKILL and (d["games"] or 0) >= GAMES]


def scan(app, draft):
    rows, pool_names = [], []
    for pack_no, pick_no, taken, pack_names, by_card in draft["picks"]:
        pool_names = replay.in_pick_order(pool_names, by_card)
        if pick_no > LAST_PICK:
            continue
        got = app.cards([taken])
        scores = app.advise(app.cards(pack_names), app.cards(pool_names), pack_no, pick_no) if got else {}
        name = got[0]["name"] if got else None
        if name in scores and len(scores) > 1:
            top = min(scores, key=lambda n: -scores[n])
            rows.append([draft["id"], pack_no, pick_no, name, top, replay.rank_of(scores, name)])
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--src", "--drafts", "--dataset", "--label", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--most", type=int, default=300, help="At most this many strong drafts")
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--parts", type=int, default=1)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(a.src))
    app = replay.App(a.dataset)
    with gzip.open(a.drafts, "rt", encoding="utf-8") as f:
        drafts = strong(json.load(f))[: a.most][a.part :: a.parts]
    rows = [r for d in drafts for r in scan(app, d)]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"label": a.label, "drafts": len(drafts), "rows": rows, "unmatched": dict(app.unmatched)}, f)
    print(f"{a.label} {a.part}: {len(drafts)} drafts, {len(rows)} picks")


if __name__ == "__main__":
    main()
