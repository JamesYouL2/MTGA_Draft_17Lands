"""Build and grade decks from real pools, one set (PROTOCOL.md).

    PYTHONHASHSEED=0 python same_pool.py --src APP_COPY --pools pools-FDN.json.gz \
        --prep PREP --judges C.json C+.json D.json --set FDN --out sp-FDN.json.gz

For each pool, Suggest Deck (the app at --src) builds on the pool's own rating
half; every deck in the protocol's table is then graded on the other half by the
deck score judge (rebuilt from the cards, the pinned scorer) and the frozen
judges. With --decks-only, only the decks are built and saved, for check K2.

Needs the app's environment (numba), plus numpy and lightgbm for the judges.
"""

import argparse
import gzip
import json
import math
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
MEAS = os.path.join(HERE, "..", "2026-12-17-measurement")
for p in (MEAS, os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"),
          os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"),
          os.path.join(HERE, "..", "..", "Tools", "AdvisorReplay")):
    sys.path.insert(0, p)

BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}
V_BASE, V_POINT = 75.0, 0.05048  # deck_scorer.BASE_SCORE, WIN_LOG_ODDS_PER_POINT (4.36)
# How the graders (and a candidate score's score column) charge for missing
# spells: "full" against a full pool (meas_features.POOL_SIZE, the fit's), or
# "pool" against the pool's own size, as Suggest Deck does
# (experiments/2026-12-18-pool-size-reread). "pool" is the default; runs from
# before 2026-12-18 used "full", and their workflows ask for it. Set by --charge.
CHARGE = "pool"


def charge_size(pool_n):
    """The pool size a Grader charges missing spells against, or None for the full pool."""
    return pool_n if CHARGE == "pool" else None


DECK_SIZE = 40
MIN_SPELLS = 15  # Suggest Deck's minimum
POWER_UP = "Optimized: Power Up"
ROLES = ("human", "first", "top", "safe", "splash", "soup", "first+P", "human+P",
         "bestC", "bestC+", "bestC/shown", "bestC+/shown")
# Decks some pools lack by design: no Safe Core deck (none of at most two
# identity colors), no splash entry, no soup entry.
OPTIONAL = ("safe", "splash", "soup")
JUDGE_NAMES = ("deck score", "C", "C+", "D")
GRADINGS = ("rule", "registered", "builder")


def sig(cards):
    """Suggest Deck's deck signature (deck_builder.process_variant's deck_sig)."""
    return "|".join(sorted(f"{c['name']}:{c.get('count', 1)}" for c in cards))


def named(cards):
    out = Counter()
    for c in cards:
        out[c["name"]] += c.get("count", 1)
    return dict(sorted(out.items()))


class Half:
    """One rating half: the builder's App (replay.App) and the facts App (features.App)."""

    def __init__(self, path):
        import features
        import replay
        from meas_features import wildcard_names

        self.b = replay.App(path)
        self.f = features.App(path)
        wildcard_names(self.b)
        wildcard_names(self.f)

    def canon(self, name):
        """The dataset's name for a dump name, or None if the card isn't in it."""
        if name in BASICS:
            return name
        full = self.b.full_names.get(name, name)
        return full if self.b.dataset.get_data_by_name([full]) else None

    def card(self, name, count):
        return dict(self.b.dataset.get_data_by_name([name])[0], count=count)


class Builder:
    """Suggest Deck with every variant it builds and the colors it scored each in."""

    def __init__(self):
        from src.advisor import deck_builder
        from src.mana_cost import mana_color_demand
        from src.utils import normalize_color_string

        self.db, self.demand, self.norm = deck_builder, mana_color_demand, normalize_color_string
        self.built = {}
        self.scorer = None  # a candidate deck score (2B): (Judge, part_mean), or None
        self.half = self.grader = None
        original = deck_builder.score_build

        def recording(deck, colors, pool_size, metrics, splash=(), tier_data=None):
            self.built[sig(deck)] = (list(colors), list(splash))
            score, breakdown = original(deck, colors, pool_size, metrics, splash=splash, tier_data=tier_data)
            if self.scorer is not None:
                score = self.rating(self.scorer, deck, colors, splash)
            return score, breakdown

        deck_builder.score_build = recording

    def rating(self, scorer, deck, colors, splash):
        """A candidate score V on the deck score's points, from the deck's facts on
        the builder's half and the colors it was built in."""
        judge, part_mean = scorer
        f = self.grader.facts(named(deck), *built_colors(self, deck, colors, splash))
        return V_BASE + (float(judge.part([f])[0]) - part_mean) / V_POINT

    def suggest(self, half, pool_cards):
        """(shown entries [(label, data)], every variant built [data])."""
        variants = []

        def callback(update):
            if "variant_data" in update:
                variants.append(update["variant_data"])

        self.db.clear_deck_cache()
        self.built.clear()
        self.half, self.grader = half, Grader(half, charge_size(len(pool_cards)))
        decks = self.db.suggest_deck(pool_cards, half.b.metrics, None, "PremierDraft",
                                     progress_callback=callback)
        return list(decks.items()), variants

    def colors(self, cards):
        """A deck's colors from its spells, most pips first (as Auto-Optimize reads them)."""
        spells = [c for c in cards if "Land" not in c.get("types", [])]
        return self.db.active_deck_colors(self.demand(spells))

    def power_up(self, deck, sideboard):
        """(deck, swapped) after optimize_deck, called as Auto-Optimize calls it."""
        colors = self.colors(deck)
        arch = self.norm("".join(colors[:2])) if colors else "All Decks"
        new, _, _, note = self.db.optimize_deck(deck, sideboard, arch, colors)
        return new, note.startswith(POWER_UP)


def sideboard(half, pool, deck):
    """Card dicts for the pool's cards the deck doesn't use."""
    used = named(deck)
    return [half.card(n, k - used.get(n, 0)) for n, k in pool.items() if k - used.get(n, 0) > 0]


class Grader:
    """Deck facts for {name: copies} on one half, under a given coloring."""

    def __init__(self, half, pool_size=None):
        from judge2 import terms
        from judge3 import land_facts, spell_facts, split
        from meas_features import POOL_SIZE

        self.h, self.terms = half, terms
        self.land_facts, self.spell_facts, self.split = land_facts, spell_facts, split
        self.pool_size = POOL_SIZE if pool_size is None else pool_size
        self.memo = {}

    def deck(self, cards):
        return self.h.f.deck(cards)

    def score(self, deck, colors, splash):
        """The deck score, BASE + weighted features (meas_features.score), with any
        missing-spell charge kept: a deck short of spells is charged, not dropped."""
        sc = self.h.f.scorer
        f = sc.deck_features(deck, list(colors), self.pool_size, self.h.f.metrics,
                             splash_colors=list(splash))
        if f is None:
            return None
        return sc.BASE_SCORE + sum(sc.WEIGHTS[k] * v for k, v in f.items() if k in sc.WEIGHTS)

    def facts(self, cards, colors, splash):
        """{column: value} with score = deck score - 75, or None if a card is missing."""
        key = (json.dumps(cards, sort_keys=True), tuple(colors), tuple(splash))
        if key not in self.memo:
            deck = self.deck(cards)
            out = None
            if deck is not None:
                s = self.score(deck, colors, splash)
                if s is not None:
                    spells, lands = self.split(deck)
                    rc = self.h.f.rule_counts(deck, [], [])
                    t = self.terms({k: float(rc[k]) for k in ("creatures", "removal", "early", "heavy")})
                    out = {"score": s - 75.0, **t, **self.spell_facts(self.h.f, spells),
                           **self.land_facts(self.h.f, spells, lands)}
            self.memo[key] = out
        return self.memo[key]


def rule_colors(builder, deck_cards):
    """(colors, splash) by the protocol's one rule: the top two active colors are
    main, the rest splash."""
    active = builder.colors(deck_cards)
    return active, active[2:]


def built_colors(builder, deck_cards, colors, splash):
    """(colors, splash) as score_build priced the deck when Suggest Deck built it."""
    spells = [c for c in deck_cards if "Land" not in c.get("types", [])]
    active = builder.db.active_deck_colors(builder.demand(spells, colors))
    main = [c for c in colors if c not in splash]
    return active, [c for c in active if c not in main]


def registered_colors(p):
    main, splash = list(p["main_colors"]), list(p["splash_colors"])
    return main + splash, splash


def guard_decks(rec, own, builder, names, add, guard_scorer):
    """E3 (2026-12-17-deck-score-v2/guard.py): the first deck changed four bad
    ways; V's rating of each change less the first deck's, on the builder's half."""
    sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-deck-score-v2"))
    import guard

    first = rec_deck = rec["decks"][rec["roles"]["first"]]
    deck = rec_deck["card_dicts"]
    colors = builder.colors(deck)
    built = first.get("built") or (colors[:2], colors[2:])
    basic = lambda col: dict(own.f.create_basic_lands(col, 1)[0], count=1)
    castable = lambda c, cols: own.f.is_castable(c, cols, strict=True)
    made = guard.changes(deck, sideboard(own, names, deck), colors, own.b.gihwr,
                         own.f.get_functional_cmc, castable, basic)
    builder.grader = Grader(own, charge_size(sum(names.values())))
    base = builder.rating(guard_scorer, deck, *built)
    out, v = {}, {}
    for change, cards in made.items():
        out[change] = add(cards, card_dicts=cards, guard=change, built=list(built))
        v[change] = round(builder.rating(guard_scorer, cards, *built) - base, 5)
    return out, v


def build_pool(p, own, builder, judges_sel, guard_scorer=None):
    """Every deck of one pool, built on the own half: (record, problem or None)."""
    names = {}
    for n, k in p["pool"].items():
        c = own.canon(n)
        if c is None:
            return None, "pool card not in the ratings"
        names[c] = names.get(c, 0) + k
    human = {}
    for n, k in p["deck"].items():
        c = own.canon(n)
        if c is None:
            return None, "human deck card not in the ratings"
        human[c] = human.get(c, 0) + k
    pool_cards = [own.card(n, 1) for n, k in names.items() for _ in range(k)]
    spells = sum(1 for c in pool_cards if "Land" not in c.get("types", []))
    if spells < MIN_SPELLS:
        return None, "fewer than 15 spells"
    shown, variants = builder.suggest(own, pool_cards)
    if not shown:
        return None, "no Suggest Deck entry"

    decks, index = [], {}

    def add(cards_list, **info):
        cards = named(cards_list)
        key = json.dumps(cards, sort_keys=True)
        if key not in index:
            index[key] = len(decks)
            decks.append({"cards": cards, "roles": [], **info})
        else:
            for k, v in info.items():
                decks[index[key]].setdefault(k, v)
        return index[key]

    gen = []
    for v in variants:
        b = builder.built.get(sig(v["deck_cards"]))
        i = add(v["deck_cards"], label=v.get("label_prefix"), rating=round(float(v["rating"]), 4),
                built=b, card_dicts=v["deck_cards"])
        gen.append(i)
    shown_idx = []
    for pos, (label, data) in enumerate(shown):
        i = add(data["deck_cards"], label=data.get("label_prefix"), rating=round(float(data["rating"]), 4),
                built=builder.built.get(sig(data["deck_cards"])), card_dicts=data["deck_cards"])
        decks[i]["shown"] = pos
        decks[i]["shown_label"] = label
        shown_idx.append(i)
    roles = {}
    roles["first"] = shown_idx[0]
    roles["top"] = max(shown_idx, key=lambda i: decks[i]["rating"])  # first of equals
    safe = [i for i in shown_idx if "Safe Core" in decks[i]["shown_label"]]
    if safe:
        roles["safe"] = safe[0]
    for role, test in (("splash", lambda d: (d["label"] or "").startswith("Splash")),
                       ("soup", lambda d: d["label"] == "Good Stuff (Soup)")):
        hits = [i for i in shown_idx if test(decks[i])]
        if hits:
            roles[role] = max(hits, key=lambda i: decks[i]["rating"])

    human_cards = own.f.deck(human)
    if human_cards is None:
        return None, "human deck card not in the ratings"
    roles["human"] = add(human_cards, card_dicts=human_cards, human=True)
    first = decks[roles["first"]]
    fp, swapped_f = builder.power_up(first["card_dicts"], sideboard(own, names, first["card_dicts"]))
    roles["first+P"] = add(fp, card_dicts=fp, built=first.get("built"))
    hp, swapped_h = builder.power_up(human_cards, sideboard(own, names, human_cards))
    roles["human+P"] = add(hp, card_dicts=hp, human=True)

    # Selection by C and C+ on the builder's half, colors by the rule.
    sel = Grader(own, charge_size(sum(names.values())))
    for name, pick_from in (("", gen), ("/shown", shown_idx)):
        facts = []
        for i in pick_from:
            colors, splash = rule_colors(builder, decks[i]["card_dicts"])
            facts.append(sel.facts(decks[i]["cards"], colors, splash))
        ok = [(i, f) for i, f in zip(pick_from, facts) if f is not None]
        for j in judges_sel:
            parts = j.part([f for _, f in ok])
            roles[f"best{j.name}{name}"] = ok[int(parts.argmax())][0]

    guard, guard_v = ({}, {}) if guard_scorer is None else guard_decks(
        {"decks": decks, "roles": roles}, own, builder, names, add, guard_scorer)
    for role, i in roles.items():
        decks[i]["roles"].append(role)
    rec = {k: p[k] for k in ("id", "kind", "in_training", "half", "main_colors", "splash_colors",
                             "skill", "experience", "rank")}
    rec.update({"pool": names, "decks": decks, "roles": roles, "generated": gen, "shown": shown_idx,
                "swapped": {"first+P": swapped_f, "human+P": swapped_h},
                "guard": guard, "guard_v": guard_v,
                "fires": roles["first"] != roles["top"],
                "gap": round(decks[roles["top"]]["rating"] - first["rating"], 4)})
    return rec, None


def grade_pool(rec, other, builder, p):
    """Facts on the grading half under the three colorings, per deck."""
    g = Grader(other, charge_size(sum(rec["pool"].values())))
    for d in rec["decks"]:
        cards = d["card_dicts"]
        rc, rs = rule_colors(builder, cards)
        d["n_cards"] = sum(d["cards"].values())
        d["lands"] = named([c for c in cards if "Land" in c.get("types", [])])
        d["rule_colors"] = [rc, rs]
        d["facts"] = g.facts(d["cards"], rc, rs)
        if d.get("human"):
            d["registered_colors"] = list(registered_colors(p))
            f = g.facts(d["cards"], *registered_colors(p))
            d["score_registered"] = None if f is None else f["score"]
        if d.get("built"):
            bc = built_colors(builder, cards, *d["built"])
            d["builder_colors"] = [bc[0], bc[1]]
            f = g.facts(d["cards"], *bc)
            d["score_builder"] = None if f is None else f["score"]
        used = Counter(d["cards"])
        d["from_pool"] = all(k <= rec["pool"].get(n, 0) for n, k in used.items() if n not in BASICS)


def judge_all(records, judges, scorer):
    """Each deck's game win rate on every judge under every coloring."""
    import numpy as np
    from simulate import win_rate

    rows = [(r, d) for r in records for d in r["decks"]]
    for grading in GRADINGS:
        facts, where = [], []
        for k, (r, d) in enumerate(rows):
            f = d["facts"]
            if f is None:
                continue
            alt = d.get("score_registered") if grading == "registered" else (
                d.get("score_builder") if grading == "builder" else None)
            if alt is not None:
                f = dict(f, score=alt)
            facts.append(f)
            where.append(k)
        wins = {"deck score": np.array([win_rate(f["score"] + 75.0, scorer) for f in facts])}
        for j in judges:
            wins[j.name] = j.win(facts) if facts else np.array([])
        for n, k in enumerate(where):
            d = rows[k][1]
            d.setdefault("win", {})[grading] = {name: round(float(w[n]), 5) for name, w in wins.items()}
    for r, d in rows:
        d["judged"] = bool(d.get("win")) and all(
            math.isfinite(v) for v in d["win"]["rule"].values()) and set(d["win"]["rule"]) == set(JUDGE_NAMES)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--pools", required=True)
    ap.add_argument("--prep", required=True, help="PREP/SET/ratings_{a,b}.json.gz")
    ap.add_argument("--judges", nargs="+", required=True, help="Frozen C, C+ and D")
    ap.add_argument("--set", required=True)
    ap.add_argument("--limit", type=int, default=0, help="Only the first N pools of each kind")
    ap.add_argument("--decks-only", action="store_true", help="Build only (check K2)")
    ap.add_argument("--promote-gap", type=float, default=None,
                    help="Set deck_builder.SAFE_DECK_PROMOTE_TO_TOP_GAP (a descriptive head)")
    ap.add_argument("--label", default="", help="The head's name, saved in the output")
    ap.add_argument("--scorer", help="A candidate deck score (2B) that Suggest Deck ranks its builds by")
    ap.add_argument("--guard", type=int, default=0, help="E3 on the first N main pools")
    ap.add_argument("--guard-spec", help="The score E3 rates changes by (default: --scorer)")
    ap.add_argument("--charge", choices=["full", "pool"], default="pool",
                    help="Charge missing spells against a full pool (as fit) or the pool's own size")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    global CHARGE
    CHARGE = args.charge

    sys.path.insert(0, os.path.abspath(args.src))
    from frozen import Judge

    judges = [Judge(p) for p in args.judges]
    if [j.name for j in judges] != ["C", "C+", "D"]:
        raise SystemExit(f"expected judges C, C+, D, got {[j.name for j in judges]}")
    with gzip.open(args.pools, "rt", encoding="utf-8") as f:
        pools = json.load(f)
    halves = {h: Half(os.path.join(args.prep, args.set, f"ratings_{'ab'[h - 1]}.json.gz")) for h in (1, 2)}
    builder = Builder()
    if args.promote_gap is not None:
        if not hasattr(builder.db, "SAFE_DECK_PROMOTE_TO_TOP_GAP"):
            raise SystemExit("--promote-gap: this app copy has no Safe Core promotion")
        builder.db.SAFE_DECK_PROMOTE_TO_TOP_GAP = args.promote_gap
    if args.scorer:
        spec = json.load(open(args.scorer, encoding="utf-8"))
        builder.scorer = (Judge(spec), spec["part_mean"])
    guard_spec = args.guard_spec or args.scorer
    guard_scorer = None
    if args.guard:
        if not guard_spec:
            raise SystemExit("--guard needs --scorer or --guard-spec")
        spec = json.load(open(guard_spec, encoding="utf-8"))
        guard_scorer = (Judge(spec), spec["part_mean"])
    guarded = 0
    plist = pools["pools"]
    if args.limit:
        seen = Counter()
        plist = [p for p in plist if (seen.update([p["kind"]]) or seen[p["kind"]] <= args.limit)]

    start = time.time()
    records, left_out = [], Counter()
    for p in plist:
        own, other = halves[p["half"]], halves[3 - p["half"]]
        use_guard = guard_scorer if (p["kind"] == "main" and guarded < args.guard) else None
        rec, problem = build_pool(p, own, builder, judges[:2], use_guard)
        guarded += use_guard is not None and rec is not None
        if rec is None:
            left_out[(p["kind"], problem)] += 1
            continue
        if not args.decks_only:
            grade_pool(rec, other, builder, p)
        for d in rec["decks"]:
            d.pop("card_dicts", None)
        records.append(rec)
    if not args.decks_only:
        judge_all(records, judges, halves[1].f.scorer)
    seconds = time.time() - start

    out = {"set": args.set, "label": args.label, "promote_gap": args.promote_gap, "scorer": args.scorer,
           "charge": CHARGE,
           "guard_spec": guard_spec if args.guard else None, "seconds": round(seconds, 1), "decks_only": args.decks_only,
           "pythonhashseed": os.environ.get("PYTHONHASHSEED"), "pool_counts": pools["counts"],
           "sampled": dict(Counter(p["kind"] for p in plist)),
           "left_out": [[k, why, n] for (k, why), n in sorted(left_out.items())],
           "unmatched": dict((halves[1].b.unmatched + halves[2].b.unmatched).most_common(10)),
           "records": records}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with gzip.open(args.out, "wt", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"{args.set}: {len(records)} pools in {seconds:.0f}s ({seconds / max(1, len(plist)):.2f}s a pool), "
          f"left out {dict(left_out)}")


if __name__ == "__main__":
    main()
