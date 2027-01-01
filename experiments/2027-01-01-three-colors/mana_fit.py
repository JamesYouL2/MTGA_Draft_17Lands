"""What a deck's colors cost it, from the luck of which lands turn up, and each spell's worth beside it.

    python mana_fit.py --set KTK --games games.csv.gz --prep prep/KTK --deals 4

A spell is stranded when the lands seen so far are enough in number but not in color. How many lands a game shows depends on a lot, but
which of the deck's lands they are is chance. So the stranded spells of a game, less what its deck averages with that many lands and spells,
say what stranding costs, whoever plays and whatever the deck. Three numbers a game: stranded in the opening hand, stranded among all the
cards seen by the end, and tapped lands seen. They are fit beside every spell's own worth (../2026-12-29-one-rating/one_fit.py).

A game that goes badly ends sooner, so the second number overstates: 1.3 to 1.5 times on simulated games with a known cost. PROTOCOL.md says
how that is used.

Writes PREP/mana.npz: for each half h and deal, names{h}, v{h}_{deal} and C{h}_{deal} as luck_two.npz has them, then the three costs as the
last entries; and PREP/mana.json: the same costs, what mulligans add, and what the drafters in arms.py need.
"""

import argparse
import csv
import gzip
import json
import os
import sys
from math import comb
from multiprocessing import get_context

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for path in ((".",), ("..", "2026-12-29-one-rating"), ("..", "2026-12-30-open-questions"), ("..", "2026-12-28-set-facts"),
             ("..", "..", "Tools", "BlindSpots"), ("..", "..", "Tools", "Experiments"), ("..", "..")):
    sys.path.insert(0, os.path.join(HERE, *path))
import one_fit  # noqa: E402
import value  # noqa: E402
from drafter import rating_mark  # noqa: E402
from games_fit import Decks  # noqa: E402

pair_fit = one_fit.pair_fit
COSTS = ("hand", "seen", "tapped")
SHUFFLES = 32
MOST = 18  # lands seen, at most, that a deck's table goes to


class Cards:
    """Which of a list of cards are lands, what those make, and what the spells ask for."""

    def __init__(self, names, of):
        """of: {name: card}. A card missing from it, like a basic land, is read by its name."""
        from src.mana_cost import color_requirements

        cards = [of.get(n) for n in names]
        plain = [n.replace("Snow-Covered ", "") for n in names]
        self.basic = np.array([n in value.BASIC for n in plain])
        self.land = np.array([b or bool(c and "Land" in c["types"]) for b, c in zip(self.basic, cards)])
        makes = [({value.BASIC[n]}, False) if b else value.makes(c) if c and land else (set(), False)
                 for n, c, b, land in zip(plain, cards, self.basic, self.land)]
        self.tapped = np.array([bool(c and land and not b and not fetch and "tapped" in (c.get("oracle_text") or ""))
                                for c, b, land, (_, fetch) in zip(cards, self.basic, self.land, makes)])
        asks = [[] if land or not c else [frozenset(o) & frozenset("WUBRG") for o in color_requirements(c)]
                for c, land in zip(cards, self.land)]
        self.symbols = sorted({s for a in asks for s in a}, key=sorted)
        self.need = np.array([[a.count(s) for s in self.symbols] for a in asks], np.int16).reshape(len(names), len(self.symbols))
        self.source = np.array([[bool(m & s) for s in self.symbols] for m, _ in makes], np.int16).reshape(self.need.shape)
        self.spell, self.colored = ~self.land, ~self.land & (self.need.sum(1) > 0)

    def stranded(self, got):
        """For rows of copies seen: the spells whose colors the lands among them lack, though there are lands enough."""
        got = got.astype(np.int16)
        made, lands, out = got @ self.source, got[:, self.land].sum(1), np.zeros(len(got))
        for j in np.flatnonzero(self.colored):
            at = np.flatnonzero(got[:, j])
            if len(at):
                out[at] += got[at, j] * ((made[at] < self.need[j]).any(1) & (lands[at] >= self.need[j].max()))
        return out

    def table(self, deck, rng):
        """The share of a deck's spells that are stranded with 0, 1, ... MOST of its lands seen."""
        out = np.zeros(MOST + 1)
        lands, spells = np.repeat(np.flatnonzero(self.land), deck[self.land]), deck[self.spell].sum()
        own = np.flatnonzero(self.colored & (deck > 0))
        if not len(lands) or not len(own):
            return out
        order = np.argsort(rng.random((SHUFFLES, len(lands))), axis=1)[:, :MOST]
        made = np.cumsum(self.source[lands[order]], axis=1)                       # shuffle, lands seen, symbol
        asks, which = np.unique(self.need[own], axis=0, return_inverse=True)
        copies = np.bincount(which.ravel(), deck[own], len(asks))
        n = made.shape[1]
        short = (made[:, :, None, :] < asks[None, None]).any(3) & (np.arange(1, n + 1)[None, :, None] >= asks.max(1)[None, None])
        out[1 : n + 1] = (short @ copies).mean(0) / spells
        out[n + 1 :] = out[n]
        return out


_JOB = {}


def _tables(job):
    decks, seed = job
    rng = np.random.default_rng(seed)
    return np.array([_JOB["cards"].table(d, rng) for d in decks])


def tables(cards, decks, workers=4):
    """Cards.table() of every deck. Same numbers however many workers."""
    _JOB["cards"] = cards
    jobs = [(x, i) for i, x in enumerate(np.array_split(decks, max(1, len(decks) // 1000)))]
    if workers < 2 or len(jobs) < 2:
        return np.vstack([_tables(j) for j in jobs])
    with get_context("fork").Pool(workers) as pool:
        return np.vstack(pool.map(_tables, jobs))


def look(hand, drawn, cards):
    """(lands, spells) in the hand, and among all cards seen."""
    seen = hand + drawn
    return [np.minimum(MOST, x[:, cards.land].sum(1)).astype(int) if k == 0 else x[:, cards.spell].sum(1).astype(int)
            for x in (hand, seen) for k in (0, 1)]


def surprises(d, at, cards, T, which):
    """COSTS for each game: what it showed, less what its deck averages with that many lands and spells."""
    out = []
    for i in range(0, len(at), 50000):
        ix = at[i : i + 50000]
        hand, drawn, deck, t = d["opening_hand"][ix], d["drawn"][ix], d["deck"][ix], T[which[i : i + 50000]]
        lh, sh, la, sa = look(hand, drawn, cards)
        row, seen = np.arange(len(ix)), hand + drawn
        share = deck[:, cards.tapped].sum(1) / np.maximum(1, deck[:, cards.land].sum(1))
        out.append(np.column_stack([cards.stranded(hand) - sh * t[row, lh], cards.stranded(seen) - sa * t[row, la],
                                    seen[:, cards.tapped].sum(1) - seen[:, cards.land].sum(1) * share]))
    return np.vstack(out)


def values(d, at, points, pair, costs):
    """one_fit.values on the games at, in draft order, with costs' columns beside the rest: (names, values, covariance), the costs last."""
    import luck

    spells = d["spells"]
    take = lambda k, ix: d[k][ix][:, spells]  # noqa: E731
    own = np.flatnonzero(take("opening_hand", at).sum(0) >= luck.LEAST)
    J, m, e = len(own) + 1, len(points), costs.shape[1]
    hand_all = {"opening_hand": take("opening_hand", at)}
    y = luck.noise_cut({**{k: d[k][at] for k in ("skill", "play", "won")}, **hand_all}, np.arange(len(at)))

    def columns(lo, hi):
        ix = at[lo:hi]
        deck, hand, drawn = (take(k, ix) for k in luck.KINDS)
        parts = []
        for x in (luck.excess(hand, deck), luck.excess(drawn, deck - hand)):
            parts.append(np.column_stack([x[:, own], x.sum(1) - x[:, own].sum(1), *((x * t.T[pair[ix]]).sum(1) for t in points)]))
        return np.hstack([*parts, costs[lo:hi]]).astype(np.float64)

    blocks = range(0, len(at), luck.CHUNK)
    p = 2 * (J + m) + e
    A, c = np.zeros((p, p)), np.zeros(p)
    for i in blocks:
        x = columns(i, i + luck.CHUNK)
        A += x.T @ x
        c += x.T @ y[i : i + luck.CHUNK]
    inv = np.linalg.pinv(A, rcond=1e-9, hermitian=True)
    b = inv @ c
    who = np.unique(d["draft"][at], return_inverse=True)[1]
    sums = np.zeros((who.max() + 1, p))
    for i in blocks:
        x = columns(i, i + luck.CHUNK)
        r = x * (y[i : i + luck.CHUNK] - x @ b)[:, None]
        first = np.r_[0, np.flatnonzero(np.diff(who[i : i + luck.CHUNK])) + 1]
        sums[who[i : i + luck.CHUNK][first]] += np.add.reduceat(r, first, axis=0)
    V = inv @ (sums.T @ sums) @ inv
    copies, hand = take("deck", at).sum(0).astype(float), hand_all["opening_hand"].sum()
    po = hand / copies.sum()
    pd = take("drawn", at).sum() / copies.sum() / (1 - po)
    L = np.zeros((J + m + e, p))
    L[: J + m, : J + m], L[: J + m, J + m : 2 * (J + m)] = po * np.eye(J + m), pd * np.eye(J + m)
    L[J + m :, 2 * (J + m) :] = np.eye(e)
    w = np.r_[copies[own], copies.sum() - copies[own].sum()]
    M = np.eye(J + m + e)
    M[:J, :J] -= np.outer(np.ones(J), w / w.sum())  # only differences between cards are known
    L = 100 * M @ L
    keep = np.r_[np.arange(J - 1), J : J + m + e]
    return [d["names"][spells[j]] for j in own], (L @ b)[keep], (L @ V @ L.T)[np.ix_(keep, keep)]


def typical(lands, spells, size):
    """How often a game shows each number of lands, and the spells seen with it, for a deck's expected stranded spells."""
    n = np.bincount(lands, minlength=size).astype(float)
    return (n / n.sum()).tolist(), (np.bincount(lands, spells, size) / np.maximum(1, n)).tolist()


def expected(T, how):
    """Stranded spells a deck averages: how = typical()."""
    return T[..., : len(how[0])] @ (np.array(how[0]) * np.array(how[1]))


def mulligans(d, ok, short):
    """[mulligans a game for each spell a random hand strands, points lost a mulligan], at equal skill."""
    s = d["skill"][ok] - 55
    base = np.column_stack([np.ones(len(s)), s, s * s, s == -55, d["play"][ok]])
    gone = (d["mulligans"][ok] > 0).astype(float)
    solve = lambda x, y: np.linalg.lstsq(np.column_stack([x, base]).astype(float), y, rcond=None)[0][0]  # noqa: E731
    return [float(solve(short[ok], gone)), float(100 * np.linalg.lstsq(np.column_stack([gone, short[ok], base]).astype(float),
                                                                       d["won"][ok].astype(float), rcond=None)[0][0])]


def quality_slope(prep, h):
    """Points of win rate for a point of a deck's mean card rating (in SDs), on half h's games, at equal skill and equal colors."""
    D = Decks(os.path.join(prep, "decks.npz"))
    X = D.facts[:, [D.names.index(k) for k in ("q_mean", "off2_spells", "duals", "src_short")]]
    b, _, p = D.fit(h, X, np.full(X.shape[1], 1e-3))
    return float(100 * p * (1 - p) * b[0])


def main(argv=None):
    import luck
    from ratings import DumpNames, half

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--set", "--games", "--prep"):
        ap.add_argument(k, required=True)
    ap.add_argument("--deals", type=int, default=4)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    csv.field_size_limit(1 << 30)
    of = {}
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(a.prep, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            of[h] = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
    front = DumpNames()
    for n in of[1]:
        front.setdefault(n.split(" // ")[0], n)
        front.setdefault(n, n)
    with gzip.open(a.games, "rt", encoding="utf-8", newline="") as f:
        dump = [h[5:] for h in next(csv.reader([f.readline()])) if h.startswith("deck_")]
    d = luck.read_games(a.games, set(dump))
    d["names"] = [front.get(n) or n for n in d["names"]]
    cards = Cards(d["names"], of[1])
    unknown = [n for n, b in zip(d["names"], cards.basic) if not b and n not in of[1]]
    if len(unknown) > 3:
        raise SystemExit(f"{len(unknown)} cards without data: {unknown[:5]}")
    d["spells"] = np.array([j for j in np.flatnonzero(cards.spell) if d["names"][j] in of[1]])
    colors = np.array([[c in (of[1][d["names"][j]].get("colors") or []) for c in "WUBRG"] for j in d["spells"]])
    pair = np.concatenate([pair_fit.deck_pairs(d["deck"][i : i + luck.CHUNK][:, d["spells"]], colors)
                           for i in range(0, len(d["won"]), luck.CHUNK)])
    ids, who = np.unique(d["draft"], return_inverse=True)
    halves = np.array([half(i) for i in ids])[who]
    whole, ok = d["size"] == 40, luck.usable(d)
    rows = np.ascontiguousarray(d["deck"]).view(np.dtype((np.void, d["deck"].shape[1]))).ravel()
    _, first, which = np.unique(rows, return_index=True, return_inverse=True)
    T, which = tables(cards, d["deck"][first], a.workers), which.ravel()
    names = [d["names"][j] for j in d["spells"]]
    won, out, price = d["won"].copy(), {}, {"set": a.set}
    for h in (1, 2):
        at = np.flatnonzero(ok & (halves == h))
        at = at[np.argsort(d["draft"][at], kind="stable")]
        costs = surprises(d, at, cards, T, which[at])
        points = [pair_fit.table(fit(of[3 - h].values()), names) for fit in one_fit.FITS]
        for deal in range(a.deals + 1):
            d["won"] = np.random.default_rng(deal).permutation(won) if deal else won
            got, v, C = values(d, at, points, pair, costs)
            out.update({f"names{h}": np.array(got), f"v{h}_{deal}": v, f"C{h}_{deal}": C})
        d["won"] = won
        lh, sh, la, sa = (np.concatenate(x) for x in zip(*(look(d["opening_hand"][at[i : i + 50000]], d["drawn"][at[i : i + 50000]], cards)
                                                          for i in range(0, len(at), 50000))))
        # a random seven cards of a 17-land deck, before anyone keeps or throws it back
        random7 = ([comb(17, k) * comb(23, 7 - k) / comb(40, 7) for k in range(8)], [7 - k for k in range(8)])
        short = expected(T, random7)[which]
        price[str(h)] = {"costs": dict(zip(COSTS, out[f"v{h}_0"][-len(COSTS):].tolist())),
                         "SE": dict(zip(COSTS, np.sqrt(np.diag(out[f"C{h}_0"]))[-len(COSTS):].tolist())),
                         "hand": typical(lh, sh, 8), "seen": typical(la, sa, MOST + 1), "random": random7,
                         "mulligans": mulligans(d, np.flatnonzero(whole & (halves == h)), short),
                         "quality": quality_slope(a.prep, h), "mark": rating_mark(of[h].values())}
    np.savez_compressed(os.path.join(a.prep, "mana.npz"), deals=a.deals, **out)
    with open(os.path.join(a.prep, "mana.json"), "w", encoding="utf-8") as f:
        json.dump(price, f, indent=1)
    for h in ("1", "2"):
        p = price[h]
        print(f"{a.set} half {h}: " + ", ".join(f"{k} {p['costs'][k]:+.2f} ({p['SE'][k]:.2f})" for k in COSTS)
              + f"; mulligans {p['mulligans'][0]:+.3f} a stranded spell x {p['mulligans'][1]:+.1f}; quality {p['quality']:.1f}")


if __name__ == "__main__":
    main()
