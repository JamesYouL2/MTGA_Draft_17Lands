"""Copies of the app, each with one deck rule changed (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_FOLDER

Every edit must match exactly the stated number of times.
"""

import os
import shutil
import sys

B, C, M = "deck_builder.py", "deck_scorer.py", "mana_base.py"
SPLASH = '''    deck_spells = main_spells[:23]
    needed = 23 - len(deck_spells)
    if needed > 0:
        deck_spells.extend(valid_splashes[: min(needed, splash_cap)])
        if sum(c.get("count", 1) for c in deck_spells) < 20:
            # Even a capped splash can't make this pair a real deck.
            return None, ""
    elif valid_splashes:
        deck_spells = main_spells[:22] + [valid_splashes[0]]
'''
# Splash cards compete with the pair's own on rating, up to the same cap, whether or
# not the pair is short of playables.
BY_RATING = '''    rated = [(get_card_rating(c, colors, metrics, tier_data), c) for c in main_spells]
    rated += [(r, c) for c, col, r in splash_candidates if col == best_splash_col][:splash_cap]
    rated.sort(key=lambda x: x[0], reverse=True)
    deck_spells = [c for _, c in rated[:23]]
    if len(deck_spells) < 20 or not any(c is s for c in deck_spells for s in valid_splashes[:splash_cap]):
        return None, ""
'''
HEADS = {
    "no-soup-bonus": [(B, "return base + 5.0 if is_fixer else base", "return base", 1)],
    "soup-bonus-10": [(B, "return base + 5.0 if is_fixer else base", "return base + 10.0 if is_fixer else base", 1)],
    "no-soup": [(B, "    if not spells:\n        return None, []\n", "    return None, []\n", 1)],
    "splash-by-rating": [(B, SPLASH, BY_RATING, 1)],
    # Four splash limits that each change under 0.4% of decks.
    "rare-gone": [
        (B, "global_mean - (global_std * 0.5)", "0.0", 1),
        (B, "len(off_color) == 2 and get_functional_cmc(card) >= 5", "False", 1),
        (B, "splash_cap = 3 if fixing_sources.get(best_splash_col, 0) >= 3 else 2", "splash_cap = 3", 1),
        (B, "for c in deck_spells) < 20:", "for c in deck_spells) < 0:", 1)],
    "no-fixing-price": [(C, '"missing_fixing": -2.5', '"missing_fixing": 0.0', 1)],
    "no-land-bar": [(M, "if gihwr >= (baseline_wr - 2.0) or gihwr == 0.0:", "if True:", 1)],
    "no-colorless-cap": [(M, "if len(colorless_lands) > 2:", "if False:", 1)],
    # Known worse: every build leaves out its best card.
    "best-card-out": [(B, "candidates[:23]", "candidates[1:24]", 2), (B, "main_spells[:23]", "main_spells[1:24]", 1),
                      (B, "main_spells[:22]", "main_spells[1:23]", 1)],
}


def edited(texts, head):
    texts = dict(texts)
    for name, old, new, n in HEADS[head]:
        if texts[name].count(old) != n:
            raise SystemExit(f"{head}: {old[:60]!r} matches {texts[name].count(old)} times in {name}, not {n}")
        texts[name] = texts[name].replace(old, new)
    return texts


def main(src, out):
    for head in HEADS:
        to = os.path.join(out, head)
        shutil.copytree(os.path.join(src, "src"), os.path.join(to, "src"))
        folder = os.path.join(to, "src", "advisor")
        texts = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in (B, C, M)}
        for name, text in edited(texts, head).items():
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(text)
    print(f"{len(HEADS)} copies in {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
