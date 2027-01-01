"""One simple drafter that can be kept to two colors, to three, or left free to choose (PROTOCOL.md).

It picks as the app does: GIH WR on the score scale, x0.3 for a card outside its colors from pack 2 on, plus one SD of the pack's scores for
each SD of value to the deck. Only value to the deck is its own: the best deck of the pool and average cards, over every pair of colors and,
if it may, every third color and number of cards in it, each less what its colors cost it in stranded spells. That price comes from the
luck of the draw on the half of the games it drafts with (mana_fit.py), times SCALE. So lands that make its colors have value too.
"""

import json
import os
from itertools import combinations
from math import comb

import numpy as np

COLORS = "WUBRG"
LANDS, SPELLS, PIPS, TURNS_MOST = 17, 23, 3, 18
SCALE = 0.7         # a count at the end of a game overstates the cost 1.3 to 1.5 times
REAL = 4            # cards outside the two main colors that make a deck three colors
THIRD_MOST, DUALS_MOST = 12, 8
MISSING = -2.0      # a slot nothing fills, in SDs, for a finished deck
PAIRS = list(combinations(range(5), 2))
MODES = ("two", "three", "free")


def rating_mark(cards):
    """A number that tells one half's ratings from the other's. A card with several printings counts once, by its last."""
    one = {c["name"]: c for c in cards}
    return round(sum(float((c.get("deck_colors", {}).get("All Decks") or {}).get("gihwr") or 0) for c in one.values()), 4)


def hands(p, lands, seen):
    """The chance that `seen` of 17 lands, `lands` of them sources, hold fewer than p sources. 0 with too few lands for it."""
    if seen < p:
        return 0.0
    return sum(comb(lands, k) * comb(LANDS - lands, seen - k) for k in range(p)) / comb(LANDS, seen)


def price(half):
    """[pips - 1][sources]: points that a spell with that many pips of a color costs, by the deck's sources of it."""
    c, rate = half["costs"], half["mulligans"][0] * half["mulligans"][1]
    parts = ((min(0.0, SCALE * c["hand"]), half["hand"]), (min(0.0, SCALE * c["seen"]), half["seen"]), (min(0.0, rate), half["random"]))
    out = np.zeros((PIPS, LANDS + 1))
    for p in range(1, PIPS + 1):
        for s in range(LANDS + 1):
            out[p - 1, s] = sum(cost * sum(n * k / SPELLS * hands(p, s, min(L, LANDS)) for L, (n, k) in enumerate(zip(*how)))
                                for cost, how in parts)
    return out


class Know:
    """What the drafter reads off one half's ratings, once."""

    def __init__(self, app, halves):
        from src.card_utils import overall_win_rate
        from src.mana_cost import color_requirements
        from value import makes

        cards = list(app.dataset.get_card_ratings().values())
        mark = rating_mark(cards)
        mine = [h for h in ("1", "2") if abs(halves[h]["mark"] - mark) < 1e-3]
        if len(mine) != 1:
            raise SystemExit("mana.json was not made from these ratings")
        self.price, self.slope = price(halves[mine[0]]), halves[mine[0]]["quality"]
        self.mean, self.sd = app.metrics.get_metrics("All Decks", "gihwr")
        self.row, n = {}, len(cards)
        self.z, self.land = np.full(n, MISSING), np.zeros(n, bool)
        self.solid, self.hybrid, self.source = np.zeros((n, 5), int), [[] for _ in range(n)], np.zeros((n, 5), int)
        for i, c in enumerate(cards):
            self.row[c["name"]] = i
            rate = overall_win_rate(c)
            if rate:
                self.z[i] = (rate - self.mean) / self.sd
            self.land[i] = "Land" in c.get("types", [])
            if self.land[i]:
                if "Basic" not in c["types"]:
                    self.source[i, [COLORS.index(x) for x in makes(c)[0]]] = 1
                continue
            for s in color_requirements(c):
                s = [COLORS.index(x) for x in s if x in COLORS]
                if len(s) == 1:
                    self.solid[i, s[0]] += 1
                elif s:
                    self.hybrid[i].append(s)
        self.asks = {}

    def need(self, colors):
        """(which spells these colors can cast, their pips of each color). A symbol two of the colors can pay is taken as free."""
        if colors not in self.asks:
            inside = np.isin(np.arange(5), colors)
            pips, ok = self.solid.copy(), ~self.land & (self.solid[:, ~inside].sum(1) == 0)
            for i, symbols in enumerate(self.hybrid):
                for s in symbols:
                    pay = [x for x in s if inside[x]]
                    ok[i] &= bool(pay)
                    if len(pay) == 1:
                        pips[i, pay[0]] += 1
            self.asks[colors] = ok, np.minimum(pips, PIPS)
        return self.asks[colors]


def counts(pips):
    """Running totals over cards in order: [cards taken][color][pips - 1] spells that ask for that many."""
    hot = (pips[:, :, None] == np.arange(1, PIPS + 1)).astype(float)
    return np.concatenate([np.zeros((1, 5, PIPS)), np.cumsum(hot, axis=0)])


def running(z):
    return np.r_[0.0, np.cumsum(z)]


def basics(asks, sources, left, table):
    """Basic lands for many decks at once, each to the color it helps most: ([deck][color] basics, points that the colors cost)."""
    got, decks, color = np.zeros_like(sources), np.arange(len(asks)), np.arange(5)
    # cost[deck][color] with s sources
    by = np.einsum("dcp,ps->dcs", asks, table)
    for step in range(int(left.max(initial=0))):
        now = np.minimum(LANDS, sources + got)
        gain = by[decks[:, None], color, np.minimum(LANDS, now + 1)] - by[decks[:, None], color, now]
        tie = asks.sum(2) / (1 + now)  # sources past all need go by how much each color is asked for
        best = np.argmax(gain + 1e-6 * tie, axis=1)
        got[decks, best] += step < left
    now = np.minimum(LANDS, sources + got)
    return got, by[decks[:, None], color, now].sum(1)


class Builds:
    """Every deck that a mode may make of a pool, with its worth in points over an average deck."""

    def __init__(self, know, rows, mode, finished=False):
        self.k, self.rows, self.finished = know, np.asarray(rows, int), finished
        self.what, asks, sources, left, quality = [], [], [], [], []
        spells = self.rows[~know.land[self.rows]] if len(self.rows) else self.rows
        lands = self.rows[know.source[self.rows].sum(1) > 1] if len(self.rows) else self.rows
        spells = spells[np.argsort(-know.z[spells], kind="stable")]
        for a, b in PAIRS:
            ok, pips = know.need((a, b))
            main = spells[ok[spells]]
            z_main, n_main = self.padded(know.z[main], pips[main], (a, b), SPELLS)
            if mode != "three":
                self.add((a, b), None, main, None, 0, lands, z_main, n_main, None, None, asks, sources, left, quality)
            if mode == "two":
                continue
            for c in range(5):
                if c in (a, b):
                    continue
                ok3, pips3 = know.need(tuple(sorted((a, b, c))))
                off = spells[ok3[spells] & ~ok[spells]]
                if mode == "three":
                    z_off, n_off = self.padded(know.z[off], pips3[off], (c,), REAL)
                    ks = range(REAL, min(THIRD_MOST, max(REAL, len(off))) + 1)
                else:
                    z_off, n_off = running(know.z[off]), counts(pips3[off])
                    ks = range(1, min(THIRD_MOST, len(off)) + 1)
                for k in ks:
                    self.add((a, b), c, main, off, k, lands, z_main, n_main, z_off, n_off, asks, sources, left, quality)
        asks, self.sources, left = np.array(asks), np.array(sources), np.array(left)
        self.basics, mana = basics(asks, self.sources, left, know.price)
        self.worth = know.slope * np.array(quality) / SPELLS + mana - 1e-6 * (asks.sum(2) > 0).sum(1)  # a tie goes to fewer colors
        if mode == "three":
            used = np.array([[i in (*pair, third) for i in range(5)] for pair, third, *_ in self.what])
            real = np.where(used, asks.sum(2), REAL).min(1) >= REAL   # no main color with next to nothing in it
            if real.any():
                self.worth[~real] = -np.inf

    def padded(self, z, pips, colors, size):
        """The cards, then average ones that ask for a pip of these colors in turn, best first."""
        fill = np.zeros((size, 5), int)
        fill[np.arange(size), np.resize(colors, size)] = 1
        z, pips = np.r_[z, np.full(size, MISSING if self.finished else 0.0)], np.vstack([pips, fill])
        order = np.argsort(-z, kind="stable")
        return running(z[order]), counts(pips[order])

    def add(self, pair, third, main, off, k, lands, z_main, n_main, z_off, n_off, asks, sources, left, quality):
        colors = list(pair) + ([third] if third is not None else [])
        made = self.k.source[lands][:, colors].sum(1) if len(lands) else np.zeros(0, int)
        use = lands[np.argsort(-made, kind="stable")][: min(DUALS_MOST, int((made > 1).sum()))]
        got = np.zeros(5, int)
        got[colors] = self.k.source[use][:, colors].sum(0) if len(use) else 0
        self.what.append((pair, third, main[: SPELLS - k], off[:k] if k else main[:0], use))
        asks.append(n_main[SPELLS - k] + (n_off[k] if k else 0))
        quality.append(z_main[SPELLS - k] + (z_off[k] if k else 0.0))
        sources.append(got)
        left.append(LANDS - len(use))

    def best(self):
        return int(np.argmax(self.worth))


KNOWN = {}


def know(app):
    if id(app) not in KNOWN:
        with open(os.environ["MANA"], encoding="utf-8") as f:
            KNOWN[id(app)] = (Know(app, json.load(f)), app)  # keep app: its id must stay its own
    return KNOWN[id(app)][0]


def own(k, cards):
    return [k.row[c["name"]] for c in cards if c["name"] in k.row for _ in range(c.get("count", 1))]


def advisor(mode):
    def advise(app, pack, pool, pack_no, pick_no):
        k, have = know(app), own(know(app), pool)
        base = Builds(k, have, mode)
        pair, third, *_ = base.what[base.best()]
        ok, _ = k.need(tuple(sorted((*pair, *(() if third is None else (third,))))))
        v0, score, value = base.worth.max(), {}, {}
        for n in sorted({c["name"] for c in pack if c["name"] in k.row}):
            i = k.row[n]
            score[n] = max(0.0, 50 + 15 * k.z[i]) * (0.3 if pack_no > 1 and not k.land[i] and not ok[i] else 1.0)
            value[n] = max(0.0, Builds(k, have + [i], mode).worth.max() - v0)
        v, s = np.array(list(value.values())), np.std(list(score.values()))
        if len(score) > 1 and v.std() > 0:
            score = {n: score[n] + s * (value[n] - v.mean()) / v.std() for n in score}
        return score

    return advise


def builder(mode):
    def deck(app, pool):
        from src.advisor.mana_base import create_basic_lands
        from src.card_utils import stack_cards

        k = know(app)
        made = Builds(k, own(k, pool), mode, finished=True)
        i = made.best()
        pair, _, main, off, lands = made.what[i]
        name = {r: n for n, r in k.row.items()}
        spells = app.cards([name[r] for r in (*main, *off)])
        duals = app.cards([name[r] for r in lands])
        plain = [c for j, n in enumerate(made.basics[i]) for c in create_basic_lands(COLORS[j], int(n))]
        short = 40 - len(spells) - len(duals) - len(plain)
        return stack_cards(spells + duals + plain + create_basic_lands(COLORS[pair[0]], short))

    return deck
