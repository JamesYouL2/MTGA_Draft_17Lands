"""Deck rule heads: each edit must match exactly the stated number of times."""
import os, shutil, sys
B, C, M = "deck_builder.py", "deck_scorer.py", "mana_base.py"
SPLASH_OLD = '''    deck_spells = main_spells[:23]
    needed = 23 - len(deck_spells)
    if needed > 0:
        deck_spells.extend(valid_splashes[: min(needed, splash_cap)])
        if sum(c.get("count", 1) for c in deck_spells) < 20:
            # Even a capped splash can't make this pair a real deck.
            return None, ""
    elif valid_splashes:
        deck_spells = main_spells[:22] + [valid_splashes[0]]
'''
SPLASH_NEW = '''    rated = [(get_card_rating(c, colors, metrics, tier_data), c) for c in main_spells]
    rated += [(r, c) for c, col, r in splash_candidates if col == best_splash_col][:splash_cap]
    rated.sort(key=lambda x: x[0], reverse=True)
    deck_spells = [c for _, c in rated[:23]]
    if not any(c is s for c in deck_spells for s in valid_splashes[:splash_cap]):
        return None, ""
    if len(deck_spells) < 20:
        return None, ""
'''
H = {
 "no-fixing-price": [(C, '"missing_fixing": -2.5', '"missing_fixing": 0.0', 1)],
 "fixing-price-x2": [(C, '"missing_fixing": -2.5', '"missing_fixing": -5.0', 1)],
 "spells-price-half": [(C, '"missing_spells": -10.0', '"missing_spells": -5.0', 1)],
 "spells-price-x2": [(C, '"missing_spells": -10.0', '"missing_spells": -20.0', 1)],
 "no-soup-bonus": [(B, "return base + 5.0 if is_fixer else base", "return base", 1)],
 "no-soup": [(B, "    if not spells:\n        return None, []\n", "    return None, []\n", 1)],
 "no-splash-bar": [(B, "global_mean - (global_std * 0.5)", "0.0", 1)],
 "splash-by-rating": [(B, SPLASH_OLD, SPLASH_NEW, 1)],
 "no-double-splash": [(B, "len(off_color) == 2 and get_functional_cmc(card) >= 5", "False", 1)],
 "splash-unfixed": [(B, "rating > best_rating and total_fixing >= 1", "rating > best_rating", 1)],
 "splash-cap-3": [(B, "splash_cap = 3 if fixing_sources.get(best_splash_col, 0) >= 3 else 2", "splash_cap = 3", 1)],
 "no-min-20": [(B, "for c in deck_spells) < 20:", "for c in deck_spells) < 0:", 1)],
 "all-pairs": [(C, "sorted_c[:4]", "sorted_c[:5]", 1)],
 "no-land-bar": [(M, "if gihwr >= (baseline_wr - 2.0) or gihwr == 0.0:", "if True:", 1)],
 "no-colorless-cap": [(M, "if len(colorless_lands) > 2:", "if False:", 1)],
 "lands-16": [(B, "candidates[:23]", "candidates[:24]", 2), (B, "main_spells[:23]", "main_spells[:24]", 1), (B, "23 - len(deck_spells)", "24 - len(deck_spells)", 1), (B, "main_spells[:22]", "main_spells[:23]", 1)],
}
def build(src, out, head):
    shutil.copytree(os.path.join(src, "src"), os.path.join(out, "src"))
    for f, a, b, n in H.get(head, []):
        p = os.path.join(out, "src", "advisor", f)
        t = open(p, encoding="utf-8").read()
        if t.count(a) != n: raise SystemExit(f"{head}: {a[:50]!r} matches {t.count(a)}, not {n}")
        open(p, "w", encoding="utf-8").write(t.replace(a, b))
if __name__ == "__main__":
    src, out = sys.argv[1:3]
    for h in ["base", *H]:
        build(src, os.path.join(out, h), h)
    print(len(H), "heads")
