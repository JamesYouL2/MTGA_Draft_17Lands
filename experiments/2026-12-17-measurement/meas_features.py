"""Deck facts of sampled decks under both rating halves (PROTOCOL.md).

    python meas_features.py --src APP_COPY --decks decks.json.gz \
        --a ratings_a.json.gz --b ratings_b.json.gz --set FDN --out FDN.npz

A deck's clean ratings are the other half's (by fold_ratings.py's draft
split); its own are its half's. The score and the spell facts use clean
ratings; score_own is the same score on own ratings, for the leakage check.
seq holds the deck's games in match order, 2 x on the play + won, -1 after the
last.
"""

import argparse
import gzip
import inspect
import json
import os
import sys
from collections import Counter
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit")
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
from decks import deck_hash  # noqa: E402
from judge3 import LAND_FACTS, SPELL_FACTS, land_facts, spell_facts, split  # noqa: E402

FOLD_SALT = "p3fold"  # fold_ratings.SALT
COMP = ("creatures", "removal", "early", "heavy")
MAX_GAMES = 12  # an event has at most 9 games (7-2); a few dumps' decks have more


def half(key):
    """1 (A) or 2 (B), as fold_ratings.py splits drafts."""
    return 1 + deck_hash(key.rsplit(":", 1)[0], FOLD_SALT) % 2


def halves(key):
    """(own, clean) rating halves of a deck: its draft's half, and the other one."""
    h = half(key)
    return h, 3 - h


POOL_SIZE = 45  # features.POOL_SIZE: a full pool, so a finished deck is never short


def score(app, deck, colors, splash):
    """The app's deck score, told which colors are a splash if the app takes them."""
    params = inspect.signature(app.scorer.deck_features).parameters
    kwargs = {"splash_colors": splash} if "splash_colors" in params else {}
    f = app.scorer.deck_features(deck, colors, POOL_SIZE, app.metrics, **kwargs)
    if f is None or f.get("missing_spells"):
        return None
    return app.scorer.BASE_SCORE + sum(app.scorer.WEIGHTS[k] * v for k, v in f.items() if k in app.scorer.WEIGHTS)


def wildcard_names(app):
    """Some dumps lose non-ASCII letters to "?" ("Bespoke B?"): map such a name
    to the one dataset name it can be, as App.deck's front-face map does."""
    import re

    names = list(app.full_names)

    class Names(dict):
        def get(self, name, default=None):
            if name in self or "?" not in name:
                return super().get(name, default)
            pat = re.compile("^" + ".".join(map(re.escape, name.split("?"))) + "$")
            hits = [n for n in names if pat.match(n)]
            return super().get(hits[0], default) if len(hits) == 1 else default

    app.full_names = Names(app.full_names)


def epoch(s):
    try:
        return datetime.fromisoformat(s).timestamp()
    except ValueError:
        return float("nan")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--decks", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    from features import App  # noqa: E402

    apps = {1: App(args.a), 2: App(args.b)}
    for app in apps.values():
        wildcard_names(app)
    with gzip.open(args.decks, "rt", encoding="utf-8") as f:
        decks = json.load(f)

    cols = {k: [] for k in ("id", "half", "time", "skill", "experience", "rank", "cells",
                            "score", "score_own", "comp", "spell", "land", "seq")}
    skipped = Counter()
    for d in decks:
        h, other = halves(d["id"])
        own, clean = apps[h], apps[other]
        deck_c, deck_o = clean.deck(d["cards"]), own.deck(d["cards"])
        if deck_c is None or deck_o is None:
            skipped["card not in dataset"] += 1
            continue
        colors = list(d["main_colors"] + d["splash_colors"])
        splash = list(d["splash_colors"])
        s_c, s_o = score(clean, deck_c, colors, splash), score(own, deck_o, colors, splash)
        if s_c is None or s_o is None:
            skipped["no score or short of spells"] += 1
            continue
        spells, lands = split(deck_c)
        rc = clean.rule_counts(deck_c, d["main_colors"], d["splash_colors"])
        sf, lf = spell_facts(clean, spells), land_facts(clean, spells, lands)
        cols["id"].append(d["id"])
        cols["half"].append(h)
        cols["time"].append(epoch(d["draft_time"]))
        cols["skill"].append(d["skill"])
        cols["experience"].append(d["experience"])
        cols["rank"].append(d["rank"])
        cols["cells"].append(d["play"] + d["draw"])
        seq = d["seq"][:MAX_GAMES]
        cols["seq"].append([2 * p + w for p, w in seq] + [-1] * (MAX_GAMES - len(seq)))
        cols["score"].append(s_c - 75.0)
        cols["score_own"].append(s_o - 75.0)
        cols["comp"].append([rc[k] for k in COMP])
        cols["spell"].append([sf[k] for k in SPELL_FACTS])
        cols["land"].append([lf[k] for k in LAND_FACTS])

    np.savez_compressed(
        args.out,
        set=np.array(args.set),
        id=np.array(cols["id"]), half=np.array(cols["half"], dtype=np.int8),
        time=np.array(cols["time"]),
        skill=np.array(cols["skill"]), experience=np.array(cols["experience"]), rank=np.array(cols["rank"]),
        cells=np.array(cols["cells"], dtype=np.int16).reshape(-1, 4),
        seq=np.array(cols["seq"], dtype=np.int8).reshape(-1, MAX_GAMES),
        score=np.array(cols["score"]), score_own=np.array(cols["score_own"]),
        comp=np.array(cols["comp"], dtype=float).reshape(-1, len(COMP)),
        spell=np.array(cols["spell"], dtype=float).reshape(-1, len(SPELL_FACTS)),
        land=np.array(cols["land"], dtype=float).reshape(-1, len(LAND_FACTS)),
        spell_names=np.array(SPELL_FACTS), land_names=np.array(LAND_FACTS), comp_names=np.array(COMP),
    )
    print(f"{args.set}: {len(cols['id'])} decks, skipped {dict(skipped)}, "
          f"unmatched {dict(apps[1].unmatched.most_common(5))}")


if __name__ == "__main__":
    main()
