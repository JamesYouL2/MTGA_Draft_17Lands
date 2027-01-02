# A third color at the price that real drafts paid (registered 2027-01-01)

## Question

From pack 2 on, the advisor counts a card outside its top two colors for 0.3 of its score, whatever the pool looks like. The
[last test](../2027-01-01-three-color-picks/RESULTS.md) replaced that by the chance that the final deck casts the card, as players' drafts end. It lost: it learned what players do, not what pays.
The user's idea: once in two colors, go for a third when a particular trio fits, by its win rate. **Does the advisor draft better if the price of a third color comes from
what real drafts won?**

## The price

In packs 2 and 3 of real drafts, a player with two leading colors (the advisor's own rule) takes either the best card of the two or the best card that one more
color casts. What the draft then won, less what the player's past win rate leads to expect, is fitted on

- the gap: how much better the other card's GIH WR is,
- the trio's win rate on 17Lands, less the pair's,
- the playable cards held that need the third color, and the fixing cards for it,
- the playable cards of the pair, the pack, and whether the card asks for the third color twice.

Held equal within the set: the best card, the pool's quality, the pair, the third color, the pick, the player's past win rate and how often they take such cards in the same draft.
The **price** is the gap at which taking the card breaks even, never below 0. 19 sets, up to 60,000 drafts each. **Each set uses the fit of the other 18** (values/).
On those left-out sets, a point said was 0.3 to 1.7 points won, above 0 in every one ([FIT.md](FIT.md)).

## Arms

On 4510b547, the 4.42 release.

| arm | what it is |
|---|---|
| shipped | 4.42 |
| builds | splash charges 1.1, 0.3 and 0.36, and a deck for each three-color family, as in the last test |
| **priced** | builds. From pack 2 on, a card that one more color casts scores as the pair's best card does, plus the score of (gap less price). Cards that need two more colors keep their penalty. Pack 1 stays as it is |
| no-trio | priced, from a fit without the trio's win rate. Shown only |
| gihwr-only | picks by GIH WR alone (known worse, a check) |

## Data and graders

19 sets, 2,000 new drafts each (salt `value1`). As in the last test: every arm sees the same packs, drafts on one half of a set's games and is graded on the other, by **luck** with colors
paid for and by **names**. Facts and the frozen judges are shown.

## Rules (fixed now)

95% intervals (1.96 SEs), on luck and names, for **priced less builds** and for **priced less shipped**:

- PASSES if in KTK, SNC and TDM (by their own SEs) both are wholly above 0 and facts isn't wholly below 0, and in the other 16 both are above -0.10.
- HURTS if it doesn't gain and either is wholly below 0 in either group.
- NO HARM, NO GAIN SHOWN if both stay above -0.10 in both groups. Otherwise NOT SETTLED.

If a check in the report fails, no reading is shown. If both pass, builds and priced are offered together. If not, the 0.3 stays. Nothing is ported without a yes.

## Speed

Garbage collection is off for most of the run, the results of pure functions are remembered, and versions share a pick while they hold the same cards. The picks are the same
(one draft in each of SNC and TDM with everything off, and the tests).

## Trials before this

14 drafts each in KTK, SNC, TDM and FDN, looking only at colors: 3 of 14 beyond two colors in KTK and in SNC, none in FDN. No grader was looked at.

## Limits

- The fit compares drafts that are alike, not drafts dealt at random. A lean to one's colors in pack 1, found in the same way, didn't help the advisor.
- It prices one pick at a time: it doesn't value the fixing that would make a third color cheaper later.
- Players' pools hold weaker cards of their two colors than the advisor's do.
