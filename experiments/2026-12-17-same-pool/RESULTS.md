# Same-pool decks: results

> **Superseded (2026-12-18).** The ranking verdict no longer holds; the promotion verdict does. See
> [the pool-size re-read](../2026-12-18-pool-size-reread/RESULTS.md): these
> numbers charged short pools for missing spells as if they had 45 cards,
> which Suggest Deck does not do.

Run [50217460472](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/50217460472),
protocol in [PROTOCOL.md](PROTOCOL.md) (registered and amended before any run).
186,994 real pools from 19 sets: 10,000 a set, except HOB, which has only 6,994
drafts outside the judges' training. The headline covers the 17 sets with
kept-out pools, 166,994 pools. Full report: [reports/full.md](reports/full.md).
Readings are head minus base in win-rate points. SEs are 0.003–0.01, so every
reading below is at 10 SEs or more.

## Checks

- **K0, K2 pass.** Every required deck was built and graded, from its own
  pool, with no pool left out. The builds are identical under both hash seeds.
- **K3.** Registered colors match the color rule for 66% of human decks.
  Readings don't move between the three colorings by more than 0.03 points.
- **K4 fails, so KTK and TMT are flagged.** In-training pools read R1 about
  0.06–0.09 higher. The deck score judge, which was never fit on any decks,
  shows the same gap, so the cause is probably which drafts were in Phase 1's
  sample (drafts with several builds were more likely to be), not overfitting.
- **K5 labels nothing extrapolated.** 12–20% of builder decks are atypical,
  against 7% of human decks. Builder land bases (`src_large`) and the deck
  score are the facts most often out of range.

## Verdicts (by the registered rules)

| rule | verdict | reading on C / C+ / D / deck score judge |
|---|---|---|
| **Ranking** (→ 2B, the deck score) | **counts**, for bestC and bestC+ | bestC − first +0.46 / +0.41 / +0.39 / +0.31 |
| **Promotion** (→ promotion rule) | **counts** | first − top, where it fires (6.8% of pools): −1.05 / −0.48 / −1.29 / −1.09 |
| **Generation** (→ candidate generation) | does not count | human − bestC+ −1.26 / −1.79 / −1.24 / −2.13: the builds beat the drafters' decks |
| **Mana** (→ mana optimization) | rule fires for ranking and promotion, but see below | C+'s land block: 58% of bestC+ − first, 113% of the promotion's cost |
| **Close** | no | |
| **Power Up** | on drafters' decks: a gain (+0.46 on C and C+); on the first deck: a small loss (−0.11), neither counting nor neutral | |

### Ranking: real, but concentrated in some sets

- **The deck score judge agrees.** Picking among the builds the app already
  makes by C instead of the deck score gains 0.46 points on C, 0.39 on D, and
  0.31 even on the deck score judge.
  - Every build was rated on the builder's half and graded on the other, so
    the deck score's own pick partly chases noise in its ratings. C's picks
    hold up better on fresh ratings.
- **The gap varies by set.** bestC+ − first is 0.25 points or more on C in 10
  of 19 sets.
  - Largest: TDM +1.21, SNC +0.85, KTK +0.87 (flagged), OTJ +0.66.
  - Near zero on C and D, and negative on the deck score judge: DMU, FDN, HOB,
    LTR and NEO.
  - The three largest are the multicolor sets, the same sets where the
    three-color flag helped. A deck score that prices extra colors
    differently in those formats is the obvious first suspect for 2B.
- **What C+ changes.** When choosing on C+ instead of the first deck, the
  swap is small: 1.4 spells and 1.4 lands per pool, a splash added in 15% of
  pools, more dual lands (+0.21) and fewer basics (−0.29).

### Promotion: costs where it fires

The promotion fires in 6.8% of pools. In 91% of the rest Safe Core is already
the top deck. When it fires, it replaces a soup deck in four of five cases, at
a mean score gap of 1.1 points.

The cost there is −1.05 points on C, −1.29 on D and −1.09 on the deck score
judge. Over all pools that is −0.08 to −0.11 points. C, which has no land
facts, reads it as a cost, so the promotion verdict doesn't depend on the land
facts.

### Mana: the rule fired, but it rests only on C+'s land facts

The mana rule counts C+'s land block, and both times it fired, that block is
a judgment about dual lands.

- **Ranking.** bestC+ gains its land block from more duals and fewer basics.
- **Promotion.** The cost's land block is the soup deck's duals, which the
  promoted two-color deck lacks.
- **The rest of the evidence goes the other way.**
  - Phase 1 found these land facts associational: nonbasics read as better,
    alongside the 16-land selection.
  - C, with no land facts, finds the same ranking and promotion gaps.

By the registered rule, mana counts. My reading is that it isn't established
yet: it needs a check that the land facts' dual-land weight is causal before
any mana work. That is a separate question for a registered follow-up.

### Drafters vs. the app

The first deck beats the drafter's own by +0.91 (C) to +1.91 (deck score
judge). The drafter's deck still rates above every build in 14–20% of pools
(C+, C, D).

Readings by group:
- **Skill.** The gap shrinks with player skill: about +1.7 on C+ for players
  winning under 40%, +1.0 for those over 62%.
- **Pools where the judges disagree.** In 18% of pools, C+ and the deck score
  judge disagree on which deck is better. There C, C+ and D side with the
  drafter, by 0.6–0.8 points.
- **Multicolor sets.** In SNC and KTK, C prefers the drafter's deck outright;
  in TDM the app's edge is small.

Power Up raises drafters' decks by 0.46 points but lowers the app's first deck
by 0.11: swapping the weakest-rated spell for a stronger sideboard card helps a
hand-built deck and slightly hurts one already built on the same ratings.

## What this points to

1. **2B, the deck score refit, as planned.** Ranking is the verdict, and the
   headroom is largest in multicolor formats.
2. **A registered promotion experiment.** For example, drop the promotion, or
   narrow its 6-point allowance, then confirm on whole simulated drafts.
3. **Not yet:** mana optimization (see above) and candidate generation (the
   builds already beat the drafters' decks).
4. **Power Up on the app's own decks** is a measurable small loss. Worth a
   look when Auto-Optimize is next changed.
