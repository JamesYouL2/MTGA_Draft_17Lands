"""The kinds of card a blind spot could be about. Fixed before any result is read."""

import re


def is_land(card):
    return "Land" in (card.get("types") or [])


def groups(card):
    """The kinds one card belongs to; most cards are in several."""
    types, tags = card.get("types") or [], card.get("tags") or []
    subtypes, colors = card.get("subtypes") or [], card.get("colors") or []
    pips = re.findall(r"\{([^}]*)\}", card.get("mana_cost") or "")
    out = [str(card.get("rarity"))]
    if is_land(card):
        return ["land", f"{'colorless' if not colors else min(len(colors), 2)}-color land".replace("colorless-color", "colorless")]
    out += [t.lower() for t in ("Creature", "Instant", "Sorcery", "Artifact", "Enchantment", "Planeswalker") if t in types]
    if "Artifact" in types and "Creature" not in types:
        out.append("noncreature artifact")
    out.append(("colorless", "one color", "two colors", "three or more colors")[min(len(colors), 3)])
    if any("/" in p for p in pips):
        out.append("hybrid")
    if "X" in pips:
        out.append("X spell")
    cost = int(card.get("cmc") or 0)
    out.append(f"cost {min(max(cost, 1), 6)}{'+' if cost >= 6 else ''}")
    out += [s.lower() for s in ("Equipment", "Aura") if s in subtypes]
    return out + [f"tag: {t}" for t in tags]
