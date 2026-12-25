# 16 lands or 17? Drafters who swapped one for a spell (registered 2026-12-25)

## Why

Every deck the app suggests has 23 spells and 17 lands. It is the rule that touches the
most decks: with 24 and 16, 95% change. In November decks on 16 won 1.18 points more than
decks on 17, with the cards, curve and player held equal. But the gain was the same for
heavy decks, and new players had none, so it looked like who chooses 16
(`exp/land-count`). It stayed at 17 without an answer.

## The idea

Compare a drafter with themselves. Many change their deck between games. Some cut the
17th land for a spell, others do the reverse. Player, pool and the other 39 cards stay.

People swap after losses, so the games before a swap look bad and those after look
better whatever was swapped. That pushes the two directions opposite ways, so the average
of the two cancels it.

## Data

Premier Draft game dumps, 19 sets. A swap is two builds of a draft played one right after
the other, both 40 cards, with one land less and one spell more, or the reverse. Basics
may be rebalanced and at most one nonbasic land may change. Lands are what the app calls
lands, so a double-faced spell counts as a spell.

Sizing, SNC only, without reading results: 1,389 cut the 17th land and 710 did the
reverse. Over 19 sets that gives an SE near 0.27 on the first reading and 0.15 on the
second.

## Readings: 16 less 17, points of game win rate

1. **Within a draft:** win rate after the swap less before it, for those who cut, and
   the reverse for those who added. The two are averaged with equal weight. Play or
   draw is adjusted.
2. **Games after the swap only:** those who cut at 17 against those who swapped a spell
   for a spell at 17, less those who added at 16 against those who swapped a spell at 16,
   halved. Controlled for the record at the swap, the last result, play or draw, the
   player's win rate and games buckets. It doesn't use the games before, so it can't have
   their fault.

Drafts are clusters. Sets are weighted by precision, and the SE grows by how far they
disagree. Intervals use 2.10 SEs.

## Checks

Every set there, no swap twice, and both readings average zero with spread one when
results are dealt at random. On simulated players who swap after losses, both readings
give zero with no effect, and find an effect that is put in (`tests/`).

## Rules (fixed now)

- **16 is better:** both readings are +0.30 or more, with intervals above 0.
- **17 is better:** both are -0.30 or less, with intervals below 0.
- **17 stays:** both intervals are below +0.30.
- **Not settled:** anything else, and 17 stays.

If 16 is better, the next step is a 24-spell build, first checked on pools against
today's. Curve and experience groups and 17 against 18 are shown but decide nothing.

## Limits

- It prices one land against the spell a drafter wanted in, not the app's 24th card.
- Drafters who swap may know something about their deck. If those who cut and those who
  add are both right, the average holds for neither. The groups by curve may show that.
- An effect under about 0.5 points can be missed.

## Files

`swaps.py`, `land_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/land-swap.yml`).
