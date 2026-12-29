"""Everything a set's public dumps say about its drafts, as small arrays.

    python extract.py --drafts drafts.csv.gz --games games.csv.gz --half-from Tools/Experiments --out SET.npz

names[i] is card i; 0 is "no card". One row a draft: picks (pack, pick), packs (pack, pick, slot),
deck (copies in the most played build), main and splash colors, skill, wins, losses.
gih_n, gih_w: copies seen in hand and those in won games, by half (0 and 1) of the drafts.
"""

import argparse
import csv
import gzip
import sys

import numpy as np
import pyarrow as pa
import pyarrow.csv as pc

BLOCK = pc.ReadOptions(block_size=1 << 25)


def header(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return next(csv.reader([f.readline()]))


def stream(path, floats, strings):
    types = {**{c: pa.float32() for c in floats}, **{c: pa.string() for c in strings}}
    opts = pc.ConvertOptions(column_types=types, include_columns=list(floats) + list(strings))
    with pc.open_csv(path, convert_options=opts, read_options=BLOCK) as r:
        yield from r


def number(batch, c):
    return np.nan_to_num(batch.column(c).to_numpy(zero_copy_only=False))


def text(batch, c):
    return np.array([x or "" for x in batch.column(c).to_pylist()])


class Rows:
    """Draft IDs to row numbers, in order of first sight."""

    def __init__(self):
        self.of = {}

    def __call__(self, ids):
        u, at = np.unique(ids, return_inverse=True)
        return np.array([self.of.setdefault(i, len(self.of)) for i in u])[at]


def read_drafts(path):
    head = header(path)
    names = [h[10:] for h in head if h.startswith("pack_card_")]
    ix = {n: i + 1 for i, n in enumerate(names)}
    wide = ["pack_card_" + n for n in names]
    meta = ["pack_number", "pick_number", "user_game_win_rate_bucket", "user_n_games_bucket", "event_match_wins", "event_match_losses"]
    rows, parts, facts = Rows(), [], {}
    for b in stream(path, meta + wide, ["draft_id", "pick", "rank"]):
        d = rows(text(b, "draft_id"))
        m = np.stack([number(b, c) for c in wide], 1) > 0
        r, c = np.nonzero(m)
        slot = np.arange(len(r)) - np.searchsorted(r, r)
        pack = np.zeros((len(d), 16), np.uint16)
        keep = slot < 16
        pack[r[keep], slot[keep]] = c[keep] + 1
        took = np.array([ix.get(n, 0) for n in text(b, "pick")], np.uint16)
        parts.append((d, number(b, meta[0]).astype(int), number(b, meta[1]).astype(int), took, pack))
        x = np.stack([number(b, k) for k in meta[2:]], 1)
        rank = text(b, "rank")
        u, first = np.unique(d, return_index=True)
        for i, f in zip(u, first):
            facts.setdefault(i, (*x[f], rank[f]))
    n = len(rows.of)
    d, pk, pn, took, pack = (np.concatenate(p) for p in zip(*parts))
    ok = (pk < 3) & (pn < 15)
    picks, packs = np.zeros((n, 3, 15), np.uint16), np.zeros((n, 3, 15, 16), np.uint16)
    picks[d[ok], pk[ok], pn[ok]] = took[ok]
    packs[d[ok], pk[ok], pn[ok]] = pack[ok]
    f = [facts[i] for i in range(n)]
    return names, rows.of, {"picks": picks, "packs": packs, "skill": np.array([x[0] for x in f], np.float32),
                            "ngames": np.array([x[1] for x in f], np.float32), "wins": np.array([x[2] for x in f], np.int8),
                            "losses": np.array([x[3] for x in f], np.int8), "rank": np.array([x[4] for x in f])}


def read_games(path, names, of, half):
    head = set(header(path))
    have = [n for n in names if "deck_" + n in head]
    at = np.array([names.index(n) + 1 for n in have])
    n = len(of)
    deck, played = np.zeros((n, len(names) + 1), np.uint8), np.zeros(n, np.int16)
    colors, builds = np.full((n, 2), "", dtype="U6"), {}
    won, games = np.zeros(n, np.int16), np.zeros(n, np.int16)
    gn, gw = np.zeros((2, len(names) + 1)), np.zeros((2, len(names) + 1))
    wide = [f"{k}_{c}" for k in ("deck", "opening_hand", "drawn") for c in have]
    for b in stream(path, ["build_index"] + wide, ["draft_id", "won", "main_colors", "splash_colors"]):
        ids = text(b, "draft_id")
        d = np.array([of.get(i, -1) for i in ids])
        w = text(b, "won") == "True"
        dk = np.stack([number(b, "deck_" + c) for c in have], 1)
        seen = np.stack([number(b, "opening_hand_" + c) + number(b, "drawn_" + c) for c in have], 1)
        u, back = np.unique(ids, return_inverse=True)
        h = np.array([half(i) - 1 for i in u])[back]
        for k in (0, 1):
            gn[k, at] += seen[h == k].sum(0)
            gw[k, at] += seen[(h == k) & w].sum(0)
        m, s, build = text(b, "main_colors"), text(b, "splash_colors"), number(b, "build_index").astype(int)
        for i in np.flatnonzero(d >= 0):
            k = (d[i], build[i])
            c = builds[k] = builds.get(k, 0) + 1
            won[d[i]] += w[i]
            games[d[i]] += 1
            if c > played[d[i]]:
                played[d[i]] = c
                if c == 1 or deck_of.get(d[i]) != build[i]:
                    deck[d[i], at] = np.minimum(dk[i], 255)
                    colors[d[i]] = m[i], s[i]
                    deck_of[d[i]] = build[i]
    return {"deck": deck, "main": colors[:, 0], "splash": colors[:, 1], "gwon": won, "games": games, "gih_n": gn, "gih_w": gw}


deck_of = {}


def main():
    ap = argparse.ArgumentParser()
    for k in ("--drafts", "--games", "--half-from", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    sys.path.insert(0, a.half_from)
    from ratings import half

    names, of, out = read_drafts(a.drafts)
    out.update(read_games(a.games, names, of, half))
    out["half"] = np.array([half(i) - 1 for i in of], np.int8)
    np.savez_compressed(a.out, names=np.array([""] + names), **out)
    print(a.out, len(of), "drafts;", int((out["games"] > 0).sum()), "with games;", len(names), "cards")


if __name__ == "__main__":
    main()
