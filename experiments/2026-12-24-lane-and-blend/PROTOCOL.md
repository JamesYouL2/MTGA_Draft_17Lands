# How should the advisor choose its colors, and can the deck builder drop its 70/30 blend? (registered 2026-12-24)

> **Amended 2026-12-24, before the run started** and before any reading: three heads
> were added that make the advisor and the deck value agree on the color pair
> (deck-lane, deck-lane-both, deck-in-lane), with their rules. The rules for passing
> are unchanged.

## Why

Two rules are left in the advisor that were never tested with a measure able to
settle them, and a third question came up while this was being written. As with the rules that went in 4.39, the question is whether decks
stay as good without them, not whether they get better.

- **Lane detection** weighs each color's cards by win rate and by how recent the
  picks are, needs a color to pass a bar, and changes its rule at 15 cards. In
  November the two colors with the most cards named drafters' final colors better
  (+3.5 points), but the replay of drafters' picks was too noisy to say if picks
  got worse (`../2026-11-15-lane-by-count/RESULTS.md`).
- **The blend:** the deck builder rates a card 0.7 × its win rate in the pair +
  0.3 × its overall one. The advisor's own score uses the pair's rate alone.
- **Two answers to "what colors am I?"** The lane decides the pair whose win rates
  the advisor uses and which cards are off-color. Value to the deck looks for the
  best build in any pair. On drafters' own pools in six sets, the two named
  different pairs 25 to 59% of the time (40% on average) at 15 cards and 7 to 40%
  (20%) at 30. In packs 2 and 3, the card that value to the deck liked best was
  marked off-color in 21% of packs. Most were close calls: at 15 cards the lane's
  own best build was typically 0.4 to 0.7 deck score points behind.

## Heads

| head | change |
|---|---|
| base | none |
| count-lane | the lane is the two colors with the most nonland cards, from the first card; ties go to the color picked first |
| pair-only | where both rates exist, the deck builder and value to the deck rate a card at the pair's alone |
| both | the two together |
| deck-lane | the lane is the main colors of the pool's best quick build, the one value to the deck compares with. Colors that no pool spell in it needs are left out, so an early lane can have one color or none |
| deck-lane-both | deck-lane and pair-only together |
| deck-in-lane | today's lane, but from pack 2, when the off-color cut starts, value to the deck compares only builds in the lane's pair, with or without a splash |
| gihwr-only | overall win rate alone, value to the deck off: known worse, power check |

**The app** is 4.39 with #327 (estimates for unrated cards) and #329 (no on-lane
bonus). If the run in `../2026-12-24-shrink-whole-format` passes by its own rule,
the shrink of pair rates is in the base too, and in every head. That is decided by
that run's verdict alone, before this one starts:

| shrink run | app commit |
|---|---|
| passes | `exp/lane-and-blend-app` |
| anything else | `simplify/no-on-lane-bonus-v2` (0b43e49) |

## Data

- 19 sets, 1,000 newly sampled drafts each (salt `lane1`), none among the
  composition run's 3,000 a set (51207799580). Their games are in no rating.
- The advisor and Suggest Deck use rating half A, the judges half B. Each draft is
  scored on the drafter's picks and drafted by the advisor.
- Heads with the same deck value code share deck values, as in the four-rule run.

## Judges

The frozen judges (deck score, C, C+, D) rate every card by its **overall** win rate.
They can't see a deck whose cards do better in its own pair, so they lean toward the
blend and against pair-only. Game results do see it: with the color pair controlled,
a point of fit was worth 1.29 (1.20 to 1.39) times a point of overall rating, and
over 1 in all 19 sets counted (`../2026-11-08-pair-parts/RESULTS.md`).

So the two **deciding** judges are the deck score and C, each plus 2.9 win-rate points
for each point of the deck's mean fit:

- a card's fit is its win rate in the pair less its overall one, less the pair's
  games-weighted average of that, on half B;
- the pair is the deck's first two colors; a card not rated in it counts 0;
- 2.9 is that experiment's price of a point of overall rating within a pair. It is
  cautious: fit measured higher, and the 4.39 score's own slope is 3.8.

A pair's general strength is left out of fit, as it was worth nothing there. The
frozen judges are shown too, and rule 4 uses two of them.

## Checks (R0: if one fails, no reading is shown)

- 19 sets, 1,000 drafts each, the same drafts and scored picks in every head.
- base, both and deck-in-lane, repeated without sharing on 40 drafts a set, match
  exactly.
- At most 2% of a set's simulated decks are left ungraded for any head.

**Power.** gihwr-only must read worse than base by 3 SEs on both deciding
judges, and by 2 SEs on rank regret. Otherwise the run is void.

## Rules

The four-rule run's. Each head minus base, paired by draft, equal weight for each
set. A head **passes** if all of these hold:

1. The 95% lower bound is above −0.05 points on both deciding judges.
2. Rank regret is under +2 SE.
3. In no set are both of those judges' 95% upper bounds below −0.05.
4. The 95% lower bound is above −0.10 on C+ and on D.

What follows:

- **The lane.** If deck-lane passes, it is ported: it removes the lane rule and the
  disagreement. The exception is if count-lane passes too and beats it, with a 95%
  lower bound above 0 on both deciding judges. If deck-lane fails, count-lane is
  ported if it passes. If neither passes, the lane rule stays.
- **The blend.** pair-only is ported, as its own PR, if it passes alone and
  together with the lane that is ported (both, or deck-lane-both). If no lane is
  ported, passing alone is enough.
- **deck-in-lane** adds a rule, so not being worse isn't enough. It must pass and
  beat base, with a 95% lower bound above 0 on both deciding judges. If something
  else is ported as well, it needs a test on top of that first.

## Known before registering

- In November `count` changed the top card on 8% of picks and read +0.5 SE worse on
  regret. The lane mattered more then: the on-lane bonus and more off-color rules
  read it. It now sets only the pair and which cards are off-color.
- With the shrink in the base, a pair's rate already leans on the overall one, so
  the blend would pull it twice.
- The disagreement figures above, and nothing about how the new heads' decks grade.
- The smoke runs used HOB and eight drafts of an earlier sample. Their readings were
  shown (every SE over 0.1, so they say nothing). The deciding judges were set
  before they ran.

## Limits

- deck-lane and deck-in-lane move picks towards what the deck score likes, and the
  deck score is one of the judges. C has to agree, but it reads the deck score too.
- The judges grade the final deck by models. These are not game results.
- Fit was priced on finished decks drafters built, not in a controlled trial.
- Half A holds half the dump's games, so pair rates are noisier than the live
  app's late in a format. That also favors the blend. If pair-only fails narrowly,
  the live app might still not need it.

## Files

`heads.py`, `lane_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/lane-and-blend.yml`), and the four-rule run's
`shared_replay.py` and `four_report.py`.
