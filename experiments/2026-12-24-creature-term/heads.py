"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, SCORER = "engine.py", "deck_scorer.py"

WEIGHT_AT = '    "splash_spells": -0.4,\n'
FEATURE_AT = '    splash = set(splash_colors)\n'
COUNT = ('    features["{name}"] = sum(\n'
         '        c.get("count", 1) * ({what}) for c in spells\n'
         "    ) - {usual}\n\n")
CREATURE = 'constants.CARD_TYPE_CREATURE in c.get("types", [])'
REMOVAL = '"removal" in c.get("tags", [])'


def term(name, weight, what, usual):
    """A deck score term: weight for each card counted, against a usual deck's count.
    The usual count moves every full deck's score alike."""
    return [(SCORER, WEIGHT_AT, WEIGHT_AT + f'    "{name}": {weight},\n'),
            (SCORER, FEATURE_AT, COUNT.format(name=name, what=what, usual=usual) + FEATURE_AT)]


FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"
# (name, weight, what a card counts, a usual deck's count). A creature that is
# removal counts twice, as in the fit.
TERMS = {
    "roles": ("creatures_and_removal", 0.26, f"({CREATURE}) + ({REMOVAL})", 20),
    "creatures": ("creatures", 0.15, CREATURE, 14),
}
HEADS = {
    "roles": term(*TERMS["roles"]),
    "creatures": term(*TERMS["creatures"]),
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
    for name in (ENGINE, SCORER):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            texts[name] = f.read()
    for name, text in edit(texts, head).items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])
