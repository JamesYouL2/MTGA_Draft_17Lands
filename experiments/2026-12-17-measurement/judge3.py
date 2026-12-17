"""Deck facts for the evaluator bake-off (PROTOCOL.md, "Deck facts").

spell_facts() reads only a deck's spells, so it works on simulated decks too;
land_facts() needs the lands, which only real decks have. Both take card
dicts with "count", as Tools/DeckScoreFit/features.App.deck() returns them, and
an App for the set's ratings and card data.
"""

from collections import Counter

COLORS = "WUBRG"

SPELL_FACTS = (
    "q_mean", "q_sd", "q_top3", "q_bottom3", "q_max", "q_min", "q_bombs", "q_weak", "q_unrated",
    "cmc1", "cmc2", "cmc3", "cmc4", "cmc5", "cmc6", "cmc_mean",
    "noncreature", "fixing_spells", "n_colors", "off2_spells", "off2_pips",
    "cheap_double", "max_pips", "pips_top2",
)
LAND_FACTS = (
    "lands", "basics", "nonbasics", "duals", "src_small", "src_large", "src_off2", "src_short",
)


def _norm(app):
    mean, std = app.metrics.get_metrics("All Decks", "gihwr")
    return (mean if mean > 0 else 54.0), (std if std > 0 else 4.0)


def symbols(app, card):
    """The card's required colored symbols, each a frozenset of the colors that can pay it."""
    return [frozenset(c for c in options if c in COLORS) for options in app.color_requirements(card)]


def top_two(app, spells):
    """The deck's colors by spell copies with a one-color symbol of them, most first."""
    need = Counter()
    for c in spells:
        for col in {next(iter(s)) for s in symbols(app, c) if len(s) == 1}:
            need[col] += c["count"]
    # Ties go in WUBRG order. (Before 2026-12-18 they went in set order, which
    # changes with Python's hash seed: Phase 1's facts carry that tie-break.)
    return sorted(need, key=lambda col: (-need[col], COLORS.index(col)))


def spell_facts(app, spells):
    mean, std = _norm(app)
    z, unrated = [], 0
    curve = Counter()
    noncreature = fixing = off2_spells = cheap_double = 0
    off2_pips = pips_top2 = 0.0
    max_pips = 0.0
    order = top_two(app, spells)
    top2 = set(order[:2])
    n = 0
    cmc_sum = 0.0
    for c in spells:
        k = c["count"]
        n += k
        g = app.gihwr(c)
        if g > 0:
            z += [(g - mean) / std] * k
        else:
            unrated += k
        cmc = app.get_functional_cmc(c)
        cmc_sum += cmc * k
        curve[min(max(cmc, 1), 6)] += k
        types = c.get("types", [])
        tags = c.get("tags", [])
        if "Creature" not in types:
            noncreature += k
        if "fixing_ramp" in tags:
            fixing += k
        sy = symbols(app, c)
        outside = sum(1 for x in sy if not x & top2)  # symbols the top two colors can't pay
        if outside:
            off2_spells += k
        off2_pips += k * outside
        pips_top2 += k * (len(sy) - outside)
        most = max(Counter(next(iter(x)) for x in sy if len(x) == 1).values(), default=0)
        max_pips = max(max_pips, most)
        if cmc <= 3 and most >= 2:
            cheap_double += k
    z.sort(reverse=True)
    m = sum(z) / len(z) if z else 0.0
    sd = (sum((x - m) ** 2 for x in z) / len(z)) ** 0.5 if z else 0.0
    return {
        "q_mean": m, "q_sd": sd,
        "q_top3": sum(z[:3]) / max(1, len(z[:3])), "q_bottom3": sum(z[-3:]) / max(1, len(z[-3:])),
        "q_max": z[0] if z else 0.0, "q_min": z[-1] if z else 0.0,
        "q_bombs": sum(x >= 1.5 for x in z), "q_weak": sum(x <= -1.0 for x in z), "q_unrated": unrated,
        **{f"cmc{i}": curve[i] for i in range(1, 7)},
        "cmc_mean": cmc_sum / max(1, n),
        "noncreature": noncreature, "fixing_spells": fixing,
        "n_colors": len(order), "off2_spells": off2_spells, "off2_pips": off2_pips,
        "cheap_double": cheap_double, "max_pips": max_pips, "pips_top2": pips_top2,
    }


def land_facts(app, spells, lands):
    order = top_two(app, spells)
    top2, others = order[:2], order[2:]
    src = Counter()
    basics = duals = total = 0
    for c in lands:
        k = c["count"]
        total += k
        cols = [x for x in c.get("colors", []) if x in COLORS]
        if "Basic" in c.get("types", []):
            basics += k
        if len(cols) > 1:
            duals += k
        for x in set(cols):
            src[x] += k
    s = sorted((src[x] for x in top2), reverse=True) + [0, 0]
    return {
        "lands": total, "basics": basics, "nonbasics": total - basics, "duals": duals,
        "src_small": s[1] if len(top2) > 1 else s[0], "src_large": s[0],
        "src_off2": sum(src[x] for x in others),
        "src_short": sum(max(0, 7 - src[x]) for x in top2) + sum(max(0, 3 - src[x]) for x in others),
    }


def split(deck):
    """(spells, lands) of a card-dict deck."""
    spells = [c for c in deck if "Land" not in c.get("types", [])]
    lands = [c for c in deck if "Land" in c.get("types", [])]
    return spells, lands
