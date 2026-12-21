# Which change to Suggest Deck's ranking keeps bestC+'s gain? (registered 2026-12-20)

## Question

On fresh TDM and SNC pools, the build judge C+ likes best beat the deck the app
rates highest (`../2026-12-20-multicolor-confirm/RESULTS.md`), and drafters' own
results sided with it: +0.59 points of game win rate a pool in TDM, +0.54 in SNC
(`../2026-12-20-judge-disagreement/RESULTS.md`). The deck score charges too much
for extra colors there, or credits too little of what they bring.

Which change to Suggest Deck's ranking keeps that gain without harming the
other sets, and is the simplest that does?

## Arms

All change Suggest Deck's ranking alone, while it builds; draft advice and
Auto-Optimize keep the shipped score. In order of simplicity (`arms.py`):

| arm | change |
|---|---|
| shipped | 4.37 |
| no color terms | the deck score's four color terms (splash, splash spells, three colors, four colors) are dropped |
| half color terms | the four color terms are halved |
| supported | the four color terms are charged only for the share of fixing a deck lacks: a deck of three colors or more pays nothing with one fixing card per color beyond the first, the full price with none, and its share in between. The deck score already counts these cards (missing_fixing) |
| bestC+ | of every build Suggest Deck makes, the one frozen judge C+ rates highest, as in the confirmation |

No arm was fitted. The missing fixing term (−2.5 a card) stays in every arm.

## Pools

17Lands Premier Draft game dumps, sampled by draft hash with the kit's
`pools.py`. Left out everywhere: every draft in the four earlier pool samples
(`pool1` to `pool4`). Counted before any build by run 50699794378, which read
draft IDs only (`sizes.json`):

- **TDM and SNC, for the judges:** every draft left outside the judges'
  training, **6,704 TDM and 13,917 SNC** (salt `pool5`). None will be left in
  either set afterwards.
- **TDM and SNC, for the simulator:** those pools plus unused drafts from the
  judges' training, to **20,000 TDM and 40,000 SNC** (salt `pool5-extra`). The
  simulator learned nothing from any draft, and SNC's color screw bound needed
  40,000 pools last time.
- **The other 17 sets:** 10,000 drafts no earlier sample used, or every one
  left: **6,696 KTK and 1,764 TMT**. The judges' training drafts are allowed, as
  in 2B and the V3 confirmation, which had already taken most of the others
  (HOB has none left outside the training). Every arm builds from the same
  pool, so what a judge remembers of a draft falls on both sides of a
  comparison.

## Method

As in the confirmation, now with `Tools/Experiments` (merged in #305):

- **App:** 4.37 with the mana simulator counting tapped lands
  (`fix/simulator-tapped-lands-main` at `4155062`, handed over as a PR). Suggest
  Deck skips the simulator while it builds, so the builds are 4.37's.
- **Builder:** each pool on the rating half its draft is in; the halves are
  those of every earlier experiment (prep run 47858854299).
- **Grades:** frozen judges C and C+ (the kit's) and D
  (`judges/D.json`, the frozen copy, sha256 `83eefe33…`), and the deck score,
  on the other half, missing spells charged by the pool's own size.
- **Casting:** the simulator above, 10,000 hands, where the arms' decks differ.
  Because it now counts tapped lands, turn-3 castability reads lower for decks
  with tapped lands than in the confirmation. Color screw doesn't change.

## Rule

Each arm against shipped, points, where a pool that keeps its deck counts as
zero. An arm **passes** if all of this holds:

1. **TDM and SNC, judges** (`primary.py`), in each set: **C** at least +0.25 at
   3 SEs or more, and **D** at least +0.10 at 3 SEs or more.
2. **TDM and SNC, simulator** (`cast.py`), in each set, where the decks differ:
   the 95% lower bound of **turn-3 castability** above −2 points, and the 95%
   upper bound of **turn-3 color screw** below +2.
3. **The other 17 sets** (`guard.py`), in each set: the 95% lower bounds of **C**
   and of **D** above −0.10 points.

C+ picks bestC+'s deck, so its own reading isn't in the rule.

## Choosing

**The port is the first arm that passes**, in the order above (`verdict.py`).
If none passes, the ranking stays. If only bestC+ passes, the next step is
designing C+ as a second ranking, with its own registration.

The port then goes in as a small PR that changes Suggest Deck's ranking alone.

## Chance of a pass

From the confirmation's spread, the SEs here are about 0.015 (TDM) and 0.009
(SNC) on C, 0.017 and 0.010 on D, so the sizes of 0.25 and 0.10 decide parts 1
and 2, not the SEs. bestC+ read +0.39 and +0.33 on C and +0.23 and +0.27 on D:
it passes part 1 if those hold. SNC's color screw read +1.78 for bestC+; at
40,000 pools a true 1.77 passes part 2 about 98% of the time. The guard's SE is
about 0.015 at 10,000 pools (0.03 in TMT), so an arm whose true reading is
−0.07 or better passes it. Nothing is known yet about the other three arms.

## Checks before any reading

If one fails, no reading is shown:

1. the counts of drafts left are still those registered (`sizes.json`);
2. no pool was in an earlier sample, the TDM and SNC judge pools have no draft
   from the judges' training, and the simulator's extra pools aren't among them;
3. the kit's checks: every set and pool present once, at most 5% left out,
   every deck 40 cards from its pool with a grade from every judge, the same
   pool and rating halves for every arm;
4. the same decks for every arm under another hash seed, on the first 200 pools
   of each part's first shard.

## Reported beside it, with no part in the verdict

C+, the deck score judge, turn-2 and turn-4 castability, the share of decks each
arm changes, and every reading on the simulator's larger TDM and SNC samples.

## Known before registering

- The confirmation's and the outcome check's readings, for bestC+ only.
- A smoke build of 100 pool4 TDM pools (used, not fresh): every arm ran, and
  changed 64 (no color terms), 37 (half), 64 (supported) and 36 (bestC+) of 100
  decks. Their grades went to a check of the report's plumbing; no reading of
  them was looked at.
- Nothing has been built on the new pools.

## Limits

- The judges learned from drafters' decks and results: a pass says they rate
  the decks higher, not that the decks win more. In TDM and SNC the outcome check
  backs C over the deck score for bestC+'s switches, not for these arms'.
- C, C+ and D share facts and training, and the guard sets include training
  drafts.
- The three simple arms were written down, not fitted, so a failure doesn't
  show that no simple fix exists.
- After this, TDM and SNC have no fresh pools outside the judges' training.
