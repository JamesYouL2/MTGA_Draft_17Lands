"""What a nonbasic land is worth in place of a basic, from the luck of the draw.

Which of a deck's lands are in the opening hand is chance. Among games of one deck
whose opening hand has L lands, the number that are duals averages L x (duals / lands),
whatever the player or the rest of the deck. So wins regressed on the number above that
average give what a dual in hand adds over a basic, with nothing else to control for.
The same holds for the lands drawn later, given how many were.
"""

import re

import numpy as np

COLORS = "WUBRG"
BASIC = {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G"}
WORDS = {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G"}
CLASSES = ("dual", "fetch", "one", "splash", "none")


def makes(card):
    """(the colors a land can make or fetch, is it a fetch)."""
    text = card.get("oracle_text") or ""
    out, fetch = set(), False
    for clause in re.split(r"[\n.]", text):
        if re.search(r"\badd\b", clause, re.I):
            out |= set(re.findall(r"\{([WUBRG])\}", re.split(r"\badd\b", clause, maxsplit=1, flags=re.I)[1]))
            if re.search(r"any (one )?color|any type", clause, re.I) and "only" not in text:
                out |= set(COLORS)
        if re.search(r"search your library", clause, re.I):
            named = {WORDS[w] for w in WORDS if re.search(rf"\b{w}\b", clause)}
            if named or re.search(r"basic land", clause, re.I):
                out |= named or set(COLORS)
                fetch = True
    return out, fetch


def kinds(names, cards, main, splash):
    """Class of each land for a deck: a dual makes both main colors, a fetch finds
    either, "splash" makes one main color and the splash, "one" one main color, "none" neither."""
    out = []
    for n in names:
        if n.replace("Snow-Covered ", "") in BASIC:
            out.append("basic")
            continue
        made, fetch = makes(cards[n])
        both = len(made & set(main)) >= 2
        out.append("fetch" if fetch and both else "dual" if both else
                   "splash" if made & set(main) and made & set(splash) else
                   "one" if made & set(main) else "none")
    return out


def excess(got, have):
    """Lands of each kind among those got, over the average for that many lands."""
    got, have = got.astype(np.float64), have.astype(np.float64)
    n = have.sum(1, keepdims=True)
    return got - got.sum(1, keepdims=True) * np.divide(have, n, out=np.zeros_like(have), where=n > 0)


def by_kind(counts, table):
    """Games x lands counts summed into kinds. table: games -> row of kind indexes."""
    out = np.zeros((len(counts), table.max() + 1))
    for j in range(counts.shape[1]):
        np.add.at(out, (np.arange(len(counts)), table[:, j]), counts[:, j])
    return out


def ols(x, y, group):
    """Coefficients and their covariance, clustered by draft."""
    a = x.T @ x
    inv = np.linalg.pinv(a)
    b = inv @ (x.T @ y)
    score = x * (y - x @ b)[:, None]
    _, g = np.unique(group, return_inverse=True)
    sums = np.stack([np.bincount(g, score[:, k]) for k in range(x.shape[1])], 1)
    return b, inv @ (sums.T @ sums) @ inv


def baseline(d, keep, lands):
    """Win rate expected from what was fixed before the lands' kinds were known:
    player, play or draw, number of lands. Only cuts noise."""
    s = d["skill"][keep] - 55
    lands = np.clip(lands[keep], 0, 7).astype(int)
    x = np.column_stack([np.eye(8)[lands], s, s * s, d["play"][keep], s == -55])
    y = d["won"][keep].astype(float)
    return y - x @ (np.linalg.pinv(x.T @ x) @ (x.T @ y))
