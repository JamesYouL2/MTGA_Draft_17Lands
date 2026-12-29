"""What each spell is worth, from the luck of the draw.

Which of a deck's spells turn up is chance: among one deck's opening hands with s
spells, copies of a card average s x copies / spells, whoever plays the deck and
whatever else is in it. So wins are regressed on each card's copies ABOVE that
average, in the opening hand and drawn later. A strong deck or player can't make a
card look good here, as it can in its GIH WR. (The method of
experiments/2026-12-26-land-value on fork branch exp/land-value.)

A card's value: win-rate points a copy in the deck adds over the set's average
spell, in the decks that play it.
"""

import numpy as np

KINDS = ("deck", "opening_hand", "drawn")
LEAST = 1500     # copies in kept opening hands, in a half, for a card to be read by itself
CHUNK = 50000


def read_games(path, spells):
    """Arrays over a game dump's games. spells: the names (front faces or full) to read."""
    import gzip

    import pyarrow as pa
    import pyarrow.csv as pc

    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        import csv

        header = next(csv.reader([f.readline()]))
    names = [h[5:] for h in header if h.startswith("deck_") and h[5:] in spells]
    cards = [h for h in header if h.startswith("deck_")]
    meta = ["draft_id", "won", "on_play", "num_mulligans", "user_game_win_rate_bucket"]
    wide = [f"{k}_{n}" for k in KINDS for n in names]
    types = {**{c: pa.float32() for c in set(wide) | set(cards)}, "draft_id": pa.string(), "won": pa.string(),
             "on_play": pa.string(), "num_mulligans": pa.float32(), "user_game_win_rate_bucket": pa.float32()}
    opts = pc.ConvertOptions(column_types=types, include_columns=list(dict.fromkeys(meta + wide + cards)))
    out = {k: [] for k in KINDS + ("draft", "won", "play", "mulligans", "skill", "size")}
    with pc.open_csv(path, convert_options=opts, read_options=pc.ReadOptions(block_size=1 << 26)) as reader:
        for batch in reader:
            col = lambda n: np.nan_to_num(batch.column(n).to_numpy(zero_copy_only=False))  # noqa: E731
            for k in KINDS:
                out[k].append(np.stack([col(f"{k}_{n}") for n in names], 1).astype(np.uint8))
            out["size"].append(sum(col(c) for c in cards).astype(np.int16))
            out["draft"].append(np.array(batch.column("draft_id").to_pylist()))
            for k, c in (("won", "won"), ("play", "on_play")):
                out[k].append(np.array([x == "True" for x in batch.column(c).to_pylist()]))
            out["mulligans"].append(col("num_mulligans"))
            out["skill"].append(100 * col("user_game_win_rate_bucket"))
    return {**{k: np.concatenate(v) for k, v in out.items()}, "names": names}


def excess(got, have):
    """Copies of each card among those got, over the average for that many."""
    got, have = got.astype(np.float32), have.astype(np.float32)
    n = have.sum(1, keepdims=True)
    return got - got.sum(1, keepdims=True) * np.divide(have, n, out=np.zeros_like(have), where=n > 0)


def noise_cut(d, at):
    """Wins less what was fixed before the hand's cards were known: player, play, spells in hand."""
    s, n = d["skill"][at] - 55, np.clip(d["opening_hand"][at].sum(1), 0, 7).astype(int)
    x = np.column_stack([np.eye(8)[n], s, s * s, d["play"][at], s == -55]).astype(float)
    y = d["won"][at].astype(float)
    return y - x @ (np.linalg.pinv(x.T @ x) @ (x.T @ y))


def usable(d):
    ok = (d["mulligans"] == 0) & (d["size"] == 40)
    return ok & (d["opening_hand"] <= d["deck"]).all(1) & (d["opening_hand"].astype(int) + d["drawn"] <= d["deck"]).all(1)


def gihwr(d, at, prior=500):
    """Each card's win rate when in hand or drawn, over the games at, and the copies seen.
    Thin cards are pulled to the mean by `prior` copies."""
    seen = d["opening_hand"][at].astype(np.float32) + d["drawn"][at]
    n, w = seen.sum(0), (seen * d["won"][at][:, None]).sum(0)
    mean = w.sum() / n.sum()
    return 100 * (w + prior * mean) / (n + prior), n


def values(d, at):
    """(names, value of each, covariance) from the games at. Cards too thin to read share one column."""
    at = np.where(at)[0]
    at = at[np.argsort(d["draft"][at], kind="stable")]
    seen = d["opening_hand"][at].sum(0)
    own = np.where(seen >= LEAST)[0]
    J = len(own)
    y = noise_cut(d, at)

    def columns(ix):
        deck, hand, draw = (d[k][ix] for k in KINDS)
        parts = []
        for e in (excess(hand, deck), excess(draw, deck - hand)):
            parts.append(np.column_stack([e[:, own], e.sum(1) - e[:, own].sum(1)]))
        return np.hstack(parts).astype(np.float64)

    p = 2 * (J + 1)
    A, c = np.zeros((p, p)), np.zeros(p)
    for i in range(0, len(at), CHUNK):
        x = columns(at[i : i + CHUNK])
        A += x.T @ x
        c += x.T @ y[i : i + CHUNK]
    inv = np.linalg.pinv(A, rcond=1e-9, hermitian=True)
    b = inv @ c
    # Draft-clustered: a draft's games are next to each other, so carry the last draft over.
    B, left, last = np.zeros((p, p)), np.zeros(p), None
    for i in range(0, len(at), CHUNK):
        ix = at[i : i + CHUNK]
        x = columns(ix)
        s = x * (y[i : i + CHUNK] - x @ b)[:, None]
        _, first = np.unique(d["draft"][ix], return_index=True)
        sums = np.add.reduceat(s, np.sort(first), axis=0)
        ids = d["draft"][ix][np.sort(first)]
        if last is not None:
            if ids[0] == last:
                sums[0] += left
            else:
                B += np.outer(left, left)
        left, last, sums = sums[-1], ids[-1], sums[:-1]
        B += sums.T @ sums
    B += np.outer(left, left)
    V = inv @ B @ inv
    copies = d["deck"][at].sum()
    # A copy opened can't be drawn later, so b's first half is the effect of opening it
    # less the chance of drawing it anyway (pd) times the effect of that. Adding that back,
    # a copy is worth po x b_open + pd x b_drawn, with pd over the copies not opened.
    po = d["opening_hand"][at].sum() / copies
    pd = d["drawn"][at].sum() / copies / (1 - po)
    L = 100 * np.hstack([po * np.eye(J + 1), pd * np.eye(J + 1)])
    v, C = L @ b, L @ V @ L.T
    # Only differences are known: measure from the mean over copies played.
    w = d["deck"][at].sum(0).astype(float)
    w = np.r_[w[own], w.sum() - w[own].sum()]
    M = np.eye(J + 1) - np.outer(np.ones(J + 1), w / w.sum())
    v, C = M @ v, M @ C @ M.T
    return [d["names"][j] for j in own], v[:J], C[:J, :J]
