"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, SCORER, VALUE = "engine.py", "deck_scorer.py", "deck_value.py"

LANE = (ENGINE, "        return main_colors[:3], color_counts\n",
        "        seen = [\n"
        "            color for c in self.pool if \"Land\" not in c.get(\"types\", [])\n"
        "            for color in c.get(\"colors\", []) if color in color_counts\n"
        "        ]\n"
        "        # dict.fromkeys keeps the order of the picks, and sorted keeps it on ties.\n"
        "        lane = sorted(dict.fromkeys(seen), key=lambda color: -color_counts[color])\n"
        "        return lane[:2], color_counts\n")
BLEND = (SCORER, "        return (arch_wr * 0.7) + (global_wr * 0.3)\n", "        return arch_wr\n")
# deck-lane: the lane is the main colors of the pool's best quick build, the one
# value to the deck compares with. All in engine.py, so this head shares deck
# values with base.
DECK_LANE = [
    (ENGINE, "from src.advisor.deck_value import marginal_values\n",
     "from src.advisor.deck_value import marginal_values\n"
     "from src.advisor import deck_builder, deck_value\n"
     "from src.advisor.deck_scorer import identify_top_pairs\n"
     "from src.mana_cost import mana_color_demand\n"),
    (ENGINE, "        self.main_colors, self.color_counts = self._identify_main_colors()\n",
     "        self.main_colors, self.color_counts = self._best_deck_colors(), {}\n"),
    (ENGINE, "    def _analyze_pool(self)", '''    def _best_deck_colors(self):
        """The two main colors, most mana symbols first, of the best quick build of
        the pool and its fillers. A color none of the pool's spells in it needs is
        left out, so an early pool can have one or none."""
        cards = deck_value._single_copies(self.pool)
        full = cards + deck_value.make_fillers(deck_value.filler_count(len(cards)), self.metrics)
        builds = []
        for pair in identify_top_pairs(full, self.metrics):
            builds.append((deck_builder.build_variant_consistency(full, pair, self.metrics), pair, ()))
            deck, splash = deck_builder.build_variant_greedy(full, pair, self.metrics)
            if splash:
                builds.append((deck, pair + [splash], (splash,)))
        deck, colors = deck_builder.build_variant_soup(full, self.metrics)
        builds.append((deck, colors[:3] if colors else ["All Decks"], ()))
        builds = [b for b in builds if b[0]]
        if not builds:
            return []
        deck, colors, splash = max(
            builds,
            key=lambda b: deck_builder.score_build(b[0], b[1], len(full), self.metrics, b[2])[0],
        )
        spells = [c for c in deck if "Land" not in c.get("types", [])]
        active = deck_builder.active_deck_colors(mana_color_demand(spells, colors))
        return [c for c in active if c not in splash][:2]

    def _analyze_pool(self)'''),
]
# deck-in-lane: from pack 2, when the off-color cut starts, value to the deck
# compares only builds in the lane's pair (and its splash), not every pair's.
DECK_IN_LANE = [
    (ENGINE, "        self._add_deck_value(deck_candidates, pack_cards)\n",
     "        self.deck_pair = (\n"
     "            tuple(self.main_colors[:2])\n"
     "            if pack_number > 1 and len(self.main_colors) > 1 else None\n"
     "        )\n"
     "        self._add_deck_value(deck_candidates, pack_cards)\n"),
    (ENGINE, "        key = (self.pool, pack_cards)\n", "        key = (self.pool, pack_cards, self.deck_pair)\n"),
    (ENGINE, "                    pack_cards, self.pool, self.metrics\n",
     "                    pack_cards, deck_value.in_lane(self.pool, self.deck_pair), self.metrics\n"),
    (ENGINE, "from src.advisor.deck_value import marginal_values\n",
     "from src.advisor.deck_value import marginal_values\nfrom src.advisor import deck_value\n"),
    (VALUE, "def _best_score(full, metrics, tier_data):\n", '''class in_lane(list):
    """The pool, with the lane its builds are kept to."""

    def __init__(self, pool, pair):
        super().__init__(pool)
        self.pair = pair


def _best_score(full, metrics, tier_data, only=None):
'''),
    (VALUE, "    for pair in identify_top_pairs(full, metrics, tier_data):\n",
     "    for pair in [list(only)] if only else identify_top_pairs(full, metrics, tier_data):\n"),
    (VALUE, "    deck, colors = build_variant_soup(full, metrics, tier_data)\n"
            "    builds.append((deck, colors[:3] if colors else [\"All Decks\"], ()))\n",
     "    if not only:\n"
     "        deck, colors = build_variant_soup(full, metrics, tier_data)\n"
     "        builds.append((deck, colors[:3] if colors else [\"All Decks\"], ()))\n"),
    (VALUE, "    base = _best_score(copies + fillers, metrics, tier_data)\n",
     "    only = getattr(pool, \"pair\", None)\n"
     "    base = _best_score(copies + fillers, metrics, tier_data, only)\n"),
    (VALUE, "_best_score(copies + [card] + fillers, metrics, tier_data) - base",
     "_best_score(copies + [card] + fillers, metrics, tier_data, only) - base"),
]
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"

HEADS = {
    "count-lane": [LANE],
    "pair-only": [BLEND],
    "both": [LANE, BLEND],
    "deck-lane": DECK_LANE,
    "deck-lane-both": DECK_LANE + [BLEND],
    "deck-in-lane": DECK_IN_LANE,
    # Known worse (power check): the card's overall win rate and nothing else.
    "gihwr-only": [
        (ENGINE, FINAL, FINAL + "                final_score = raw_gihwr\n"),
        (ENGINE, "    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 0.0\n"),
    ],
}


def edit(texts, head):
    """{file: text} with the head's edits made."""
    texts = dict(texts)
    for name, old, new in HEADS[head]:
        n = texts[name].count(old)
        if n != 1:
            raise SystemExit(f"{head}: {old!r} matches {n} times in {name}")
        texts[name] = texts[name].replace(old, new)
    return texts


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    folder = os.path.join(out_parent, "src", "advisor")
    texts = {}
    for name in (ENGINE, SCORER, VALUE):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            texts[name] = f.read()
    for name, text in edit(texts, head).items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])
