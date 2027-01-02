"""What a card adds to the deck the draft is heading for (PROTOCOL.md).

For every pair and trio of colors: the best 23 spells by GIH WR among the cards held and the cards still to come, less what the deck score charges for
the colors. What is still to come is what other drafts of the set were shown at the same picks: the best card of those colors from each pack.
A card's worth is how much it raises the best of these decks, in standard deviations of GIH WR, averaged over those drafts."""

import importlib.util
import itertools
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPELLS, FILL, NONE, MOST = 23, -1.5, -50.0, 3   # a deck short of spells plays cards 1.5 SDs below the mean; a splash is of 1 to 3 cards
PAIRS = [frozenset(p) for p in itertools.combinations("WUBRG", 2)]
SPLASHES = [(i, c) for i, p in enumerate(PAIRS) for c in "WUBRG" if c not in p]
TRIOS = [frozenset(t) for t in itertools.combinations("WUBRG", 3)]
NP, NS, NT = len(PAIRS), len(SPLASHES), len(TRIOS)
OF = np.array([i for i, _ in SPLASHES])
_spec = importlib.util.spec_from_file_location("third_color_value", os.path.join(HERE, "..", "2027-01-01-third-color-value", "value.py"))
value = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(value)


class Plan:
    def __init__(self, app, names, packs, weights):
        """packs: (drafts, 3, 15, cards) numbers in names, 0 for none. weights: the deck score's."""
        from src import constants

        self.app = app
        self.mean, self.sd = app.metrics.get_metrics("All Decks", constants.DATA_FIELD_GIHWR_ESTIMATE)
        self.known = {}
        rows = [self.of((app.cards([n]) or [None])[0] if n else None) for n in names]
        v, can = np.array([r[0] for r in rows], np.float32), np.array([r[1] for r in rows])
        packs = packs.astype(int)
        again = np.zeros(packs.shape, bool)
        again[:, :, :7] = (packs[:, :, :7, :, None] == packs[:, :, 8:15, None, :]).any(-1)   # it wheels: take it then
        seen = np.where(can[packs] & ~again[..., None], v[packs][..., None], NONE).max(-2)
        self.seen = seen.reshape(len(packs), 45, -1).astype(np.float32)
        points = SPELLS / weights["card_quality"]   # a point of deck score, in SDs summed over the deck's spells
        self.splash = [-points * (weights["splash"] + k * weights["splash_spells"]) for k in range(1, MOST + 1)]
        self.main, self.missing = -points * weights["three_colors"], -points * weights["missing_fixing"]

    def of(self, card):
        """(SDs above the mean, which kinds of deck can count it: of a pair, as the splash of a pair, of a trio)."""
        from src.card_utils import overall_win_rate
        from src.mana_cost import off_color_requirements as off

        if card is None or value.is_land(card) or overall_win_rate(card) <= 0:
            return NONE, np.zeros(NP + NS + NT, bool)
        key = card["name"]
        if key not in self.known:
            pair = [not off(card, p) for p in PAIRS]
            trio = [not off(card, t) for t in TRIOS]
            splash = [not pair[i] and trio[TRIOS.index(PAIRS[i] | {c})] for i, c in SPLASHES]
            self.known[key] = (overall_win_rate(card) - self.mean) / self.sd, np.array(pair + splash + trio)
        return self.known[key]

    def charges(self, pool):
        """What each kind of deck pays for its colors: pairs, splashes of 1, 2, 3 cards, trios."""
        short = {}
        for i, c in SPLASHES:
            short[i, c] = max(0, 2 - sum(x.get("count", 1) for x in pool if value.fixes(x, c, PAIRS[i] | {c})))
        splash = [[self.splash[k] + self.missing * short[s] for s in SPLASHES] for k in range(MOST)]
        trio = [self.main + self.missing * max(0, 2 - sum(x.get("count", 1) for x in pool if any(value.fixes(x, c, t) for c in t))) for t in TRIOS]
        return np.concatenate([np.zeros(NP), *map(np.array, splash), np.array(trio)])

    def worth(self, pack, pool, slot, settled=False):
        """({card: worth}, the value of the best deck without any, the share of the other drafts in which each kind of deck is the best).
        slot: 0 to 44, this pick. settled: the deck is the one that is best on average. Otherwise it is the best of each of the other drafts, as if the
        drafter knew what is to come."""
        later = self.seen[:, slot + 1:]
        have = [(v, can) for c in pool for v, can in [self.of(c)] * int(c.get("count", 1)) if can.any()]
        mine = np.array([np.where(can, v, NONE) for v, can in have], np.float32).reshape(-1, NP + NS + NT)
        n = len(later)
        fill = np.full((n, SPELLS, NP + NS + NT), FILL, np.float32)
        fill[:, :, NP:NP + NS] = NONE   # a splash isn't made of fillers
        every = np.concatenate([later, np.broadcast_to(mine, (n, *mine.shape)), fill], 1)
        top = -np.sort(-every, 1)[:, :SPELLS]
        total = top.cumsum(1)
        pair, splash, trio = slice(0, NP), slice(NP, NP + NS), slice(NP + NS, None)
        decks = [total[:, -1, pair]]
        for k in range(1, MOST + 1):
            decks.append(total[:, SPELLS - k - 1, pair][:, OF] + total[:, k - 1, splash])
        decks.append(total[:, -1, trio])
        S = np.concatenate(decks, 1) - self.charges(pool)
        best = (lambda x: x.mean(0).max()) if settled else (lambda x: x.max(1).mean())
        base, out = best(S), {}
        for c in pack:
            v, can = self.of(c)
            if not can.any():
                out[c["name"]] = 0.0
                continue
            gain = [np.where(can[pair], np.maximum(0, v - top[:, -1, pair]), 0)]
            for k in range(1, MOST + 1):
                gain.append(np.where(can[pair][OF], np.maximum(0, v - top[:, SPELLS - k - 1, pair][:, OF]), 0)
                            + np.where(can[splash], np.maximum(0, v - top[:, k - 1, splash]), 0))
            gain.append(np.where(can[trio], np.maximum(0, v - top[:, -1, trio]), 0))
            out[c["name"]] = float(best(S + np.concatenate(gain, 1)) - base)
        return out, float(base), np.bincount(S.argmax(1), minlength=S.shape[1]) / n


def load(path):
    with np.load(path) as z:
        return [str(x) for x in z["names"]], z["packs"]
