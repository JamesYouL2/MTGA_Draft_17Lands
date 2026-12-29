"""Every game's lands from a 17Lands game dump: in the deck, in the opening hand, drawn.

    python hands.py --games SET.csv.gz --dataset DATASET.json.gz --out SET.npz
"""

import argparse
import csv
import gzip
import hashlib
import json

import numpy as np

BASICS = {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G"}
KINDS = ("deck", "opening_hand", "drawn", "tutored")


def lands_of(dataset):
    """{name: card} of the set's lands, basics included."""
    out = {}
    for card in dataset["card_ratings"].values():
        if "Land" in card.get("types", []):
            out.setdefault(card["name"].split(" // ")[0], card)
    return out


def number(text):
    return int(float(text)) if text else 0


def read(lines, lands):
    """Arrays over the dump's games. Lands are the dump's land columns, in name order."""
    lines = iter(lines)
    header = next(csv.reader([next(lines)]))
    col = {n: i for i, n in enumerate(header)}
    names = sorted(n[5:] for n in header if n.startswith("deck_") and (n[5:] in lands or n[5:].replace("Snow-Covered ", "") in BASICS))
    # NEO's and SNC's dumps have no tutored cards; nothing here needs them.
    where = {k: [col.get(f"{k}_{n}") if k == "tutored" else col[f"{k}_{n}"] for n in names] for k in KINDS}
    rows = {k: [] for k in KINDS}
    meta, colors = [], []
    draft, build = col["draft_id"], col["build_index"]
    for line in lines:
        f = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
        for k in KINDS:
            rows[k].append(bytes(min(255, number(f[i])) if i is not None else 0 for i in where[k]))
        key = int.from_bytes(hashlib.blake2b(f[draft].encode(), digest_size=7).digest(), "big")
        meta.append((key, number(f[build]), f[col["won"]] == "True", f[col["on_play"]] == "True",
                     number(f[col["num_mulligans"]]), number(f[col["num_turns"]]),
                     float(f[col["user_game_win_rate_bucket"]] or 0) * 100))
        colors.append((f[col["main_colors"]], f[col["splash_colors"]]))
    out = {k: np.frombuffer(b"".join(rows[k]), dtype=np.uint8).reshape(-1, len(names)) for k in KINDS}
    m = list(zip(*meta))
    out.update(names=np.array(names), draft=np.array(m[0], dtype=np.int64), build=np.array(m[1], dtype=np.int16),
               won=np.array(m[2]), play=np.array(m[3]), mulligans=np.array(m[4], dtype=np.int8),
               turns=np.array(m[5], dtype=np.int16), skill=np.array(m[6], dtype=np.float32),
               main=np.array([c[0] for c in colors]), splash=np.array([c[1] for c in colors]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for n in ("--games", "--dataset", "--out"):
        ap.add_argument(n, required=True)
    a = ap.parse_args()
    with gzip.open(a.dataset, "rt", encoding="utf-8") as f:
        lands = lands_of(json.load(f))
    with gzip.open(a.games, "rt", encoding="utf-8", newline="") as f:
        out = read(f, lands)
    np.savez_compressed(a.out, **out)
    print(a.out, len(out["won"]), "games", len(out["names"]), "lands")


if __name__ == "__main__":
    main()
