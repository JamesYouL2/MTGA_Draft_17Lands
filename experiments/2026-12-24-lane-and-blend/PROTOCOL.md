# Can lane detection be a count, and can the deck builder drop its 70/30 blend? (registered 2026-12-24)

## Why

Two rules are left in the advisor that were never tested with a measure able to
settle them. As with the rules that went in 4.39, the question is whether decks
stay as good without them, not whether they get better.

- **Lane detection** weighs each color's cards by win rate and by how recent the
  picks are, needs a color to pass a bar, and changes its rule at 15 cards. In
  November the two colors with the most cards named drafters' final colors better
  (+3.5 points), but the replay of drafters' picks was too noisy to say if picks
  got worse (`../2026-11-15-lane-by-count/RESULTS.md`).
- **The blend:** the deck builder rates a card 0.7 × its win rate in the pair +
  0.3 × its overall one. The advisor's own score uses the pair's rate alone.

## Heads

| head | change |
|---|---|
| base | none |
| count-lane | the lane is the two colors with the most nonland cards, from the first card; ties go to the color picked first |
| pair-only | where both rates exist, the deck builder and value to the deck rate a card at the pair's alone |
| both | the two together |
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
- base and both, repeated without sharing on 40 drafts a set, match exactly.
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

- **both and each single pass:** port the two, as separate PRs.
- **Otherwise** a single that passes is ported alone. If both singles pass but
  together they don't, count-lane is ported, as it removes more code.
- **No single passes:** both rules stay, even if both passes.

## Known before registering

- In November `count` changed the top card on 8% of picks and read +0.5 SE worse on
  regret. The lane mattered more then: the on-lane bonus and more off-color rules
  read it. It now sets only the pair and which cards are off-color.
- With the shrink in the base, a pair's rate already leans on the overall one, so
  the blend would pull it twice.
- The smoke run used HOB and eight drafts of an earlier sample. Its readings were
  shown (every SE over 0.1, so they say nothing). The deciding judges were set
  before it ran.

## Limits

- The judges grade the final deck by models. These are not game results.
- Fit was priced on finished decks drafters built, not in a controlled trial.
- Half A holds half the dump's games, so pair rates are noisier than the live
  app's late in a format. That also favors the blend. If pair-only fails narrowly,
  the live app might still not need it.

## Files

`heads.py`, `lane_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/lane-and-blend.yml`), and the four-rule run's
`shared_replay.py` and `four_report.py`.
