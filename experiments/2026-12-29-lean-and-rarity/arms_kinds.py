"""A card's color and rarity as numbers."""

KINDS = ("W", "U", "B", "R", "G", "gold", "uncommon", "rare")


def kinds(card):
    """1 or 0 for each of KINDS. A land has none."""
    if "Land" in (card.get("types") or []):
        return [0] * len(KINDS)
    colors = card.get("colors") or []
    return [int(colors == [c]) for c in "WUBRG"] + [int(len(colors) > 1), int(card.get("rarity") == "uncommon"),
                                                    int(card.get("rarity") in ("rare", "mythic"))]
