"""p3_decomp.py, also saving each simulated deck's lands (wiring/LANDS.md).

    python land_decomp.py <p3_decomp.py's arguments>

Each draft's sim "parts" gains:
- "lands": the deck's nonbasic lands, as "count name";
- "pool_lands": the nonbasic lands in the simulated pool, by name.

Nothing else changes: the advice, the decks and their grades are p3_decomp.py's.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p3_decomp  # noqa: E402  (patches simulate.py on import)
import simulate  # noqa: E402

_parts = p3_decomp.deck_parts


def nonbasic(card):
    types = card.get("types", [])
    return "Land" in types and "Basic" not in types


def deck_parts(app, deck, pool_size):
    out = _parts(app, deck, pool_size)
    if out is None:
        return None
    name = app.constants.DATA_FIELD_NAME
    out["lands"] = sorted(f'{c.get("count", 1)} {c[name]}' for c in deck["deck_cards"] if nonbasic(c))
    out["pool_lands"] = sorted(c[name] for c in p3_decomp.LAST.get("pool", []) if nonbasic(c))
    return out


simulate.deck_parts = deck_parts

if __name__ == "__main__":
    p3_decomp.main()
