# Which hand-set deck rules earn their place? (registered 2026-12-25)

## Why

Most of the deck score is fit to game results. The rules around it aren't: they were
set by hand or from drafters' choices. This lists all of them and tests those that can
be tested. The flat 17 lands has its own test (`../2026-12-25-land-swap`).

## Every hand-set deck rule, and how often it matters

Measured before registering, on 5,681 of the lane run's pools in 19 sets: how often the
first suggested deck changes with the rule changed. No deck was graded. In 317 picks in
packs 1 to 3, none changed the advisor's top card more than 1.6% of the time, so a test
on pools is enough.

| rule | changed | here |
|---|---|---|
| soup build: best 23 cards of any color | 11.6% of decks without it | tested |
| soup build: +5 points for cards that fix mana | 10.6% | tested, at 0 and 10 |
| splash: added only when the pair is short of 23 cards, else one card | 3.6% by rating instead | tested |
| fixing penalty, -2.5 a card short | 0.5% | tested |
| splash card must rate above mean - 0.5 SD | 0.16% | tested as one |
| two off-color pips only at 5+ mana with two sources | 0.33% | tested as one |
| splash of 3 cards with three sources, else 2 | 0.05% | tested as one |
| no splash deck under 20 spells | 0.07% | tested as one |
| lands more than 2 points under the mean left out | 11.3%, one card | shown, can't decide |
| at most two colorless lands | 1.7%, one card | shown, can't decide |
| Auto-Optimize tries 5 x 5 cards for a swap | 20% of presses, about | tested |
| pairs built from the pool's best four colors | 0.11% | no: it saves time |
| splash needs one source | 0 | no: never fires alone |
| missing spells, -10 each | 0 | no: never fires on a whole pool |
| 23 spells and 17 lands | 95% | own test |

Settled by earlier tests: the 70/30 blend (2026-12-24), basics by color (2026-12-19),
splash and color prices (fit), no creature or curve term (2026-12-24). Rules that only
choose which decks are listed below the first don't change the best deck.

## Arms

The app is 6cf3b38 (4.39 with #327, #329 and #330). Each arm is a copy with one edit
(`heads.py`):

- **Removals:** `no-soup`, `no-soup-bonus`, `rare-gone` (the four rare splash rules,
  with a flat cap of 3 and no double-pip splash), `no-fixing-price`.
- **Changes:** `soup-bonus-10`; `splash-by-rating` (up to the cap, splash cards compete
  with the pair's own on rating).
- **Shown only:** `no-land-bar`, `no-colorless-cap`.
- **Known worse:** `best-card-out`, every build without its best card.
- **Auto-Optimize**, on drafters' own decks: 10 x 10 and all cards, against 5 x 5.

## Data

19 sets, 5,000 real pools each (`sizes.json`), new salt. Decks are built on one half of
the ratings and graded on the other (the lane run's halves).

## Judges

C and C+ decide; D guards. All three learned from drafters' decks. Two blind spots:

- C and C+ read the deck score, which holds the fixing penalty. `no-fixing-price` is
  therefore graded with the penalty out of the score for both arms.
- No judge sees a land's win rate, so the two land rules can't be decided here.

Color screw by turn 3, from the app's mana simulator, is a guard for the decks changed.

## Checks

The kit's (`Tools/Experiments/README.md`), 200 pools a set the same under two hash
seeds, and `best-card-out` worse by 3 SEs on C and C+.

## Rules (fixed now)

Arm less today's app, over all pools, sets with equal weight. The SE is the larger of
the sets' own errors and the spread between sets; intervals use 2.10 SEs.

- **A removal** is made if the lower bounds are above -0.02 on C and C+ and above -0.04
  on D, no set has both C and C+ clearly below -0.05, and color screw rises by no more
  than 2 points on changed decks. It is **not** made if both upper bounds are below 0,
  however small the loss.
- **A change** needs +0.02 or more and a lower bound above 0 on both C and C+, and the
  same D, set and color screw guards. Auto-Optimize's shortlist too.
- If `no-soup` passes, the soup build goes and the other soup arms don't matter.
  Between `no-soup-bonus` and `soup-bonus-10`, a passing change comes first.

Each thing that passes is one small PR. If two pass, the second is first tested on top
of the first. Rules in the builders also feed value to the deck, so each port must also
keep simulated drafts' decks: 19 sets, 500 drafts, C's lower bound above -0.05.

## Known before registering

- The table above, and that game results put the fixing penalty at -0.2 (0.1), not -2.5
  (2026-11-21). Few drafters play such decks, so that couldn't settle it.
- In November and December, multicolor decks beat the first deck in TDM and SNC.
- A smoke run on 60 pools of KTK, SNC and TMT from another sample was shown whole. Its
  SEs were 0.05 to 0.6: no-soup read -0.95, no-soup-bonus +0.11 with color screw +2.1.
  The rules were written before it and haven't changed.

## Limits

- Judges, not games. They learned few decks as odd as some arms' decks.
- Sizes are small by design: a rule in 1% of decks can't move the average by much.

## Files

`heads.py`, `rules.py`, `shortlist.py`, `verdict.py`, `sizing/`, `tests/`, `workflow.yml`
(copied to `.github/workflows/deck-rules.yml`); `presses.py`, `units.py` and D from
`exp/optimize-repeat`.
