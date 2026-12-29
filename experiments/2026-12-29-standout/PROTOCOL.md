# The bonus for standing out in the pack (registered 2026-12-29)

## Question

A card more than half a standard deviation above the pack's mean GIH WR gets 10 extra points for each standard deviation. GIH WR
is already the card's base score. **Does counting it again draft better decks?**

## Arms

The app is main at 12fe15e. Only the 10 in that line changes. The bonus also widens the spread of the pack's scores, which sets how
far value to the deck moves a card, so that shifts a little too, as it would if the line were removed.

| arm | points for each SD |
|---|---|
| shipped | 10 |
| **no-bonus** | 0 |
| double-bonus | 20 |
| gihwr-only | picks by overall GIH WR alone (known worse, power check) |

## Data and graders

19 sets, 500 new drafts each (salt `standout1`), drafted on one half of a set's games and graded on the other. The graders are facts,
names and luck, as in [lean and rarity](../2026-12-29-lean-and-rarity/PROTOCOL.md), all from real game results, in points of game
win rate with equal weight for each set. All three decide here: the arms don't change how a card is rated or cast.

## Checks (if one fails, no reading is shown)

The same as there: all sets, 90% of the drafts read, results dealt at random read zero with fair SEs, gihwr-only is worse on facts and
names by 3 SEs, and worth by the luck of the draw rises with GIH WR.

## Verdict (fixed now)

**The bonus**, from no-bonus less shipped:

- **Remove it:** the 95% lower bound is above -0.15 on all three graders. The line then does nothing worth having.
- **Keep it:** the 95% upper bound is under 0 on two or more.
- **Not settled, so keep it:** anything else.

If the first two both hold, the loss is real but under 0.15, and the verdict is to remove it.

**Doubling it** works if it gains 0.30 or more with the interval above 0 on all three, and is dropped if an upper bound is under 0.30.

## Known before registering

- On 168 real NEO picks, removing the bonus changed 5 top picks and doubling it changed 1. So the effect is probably small.
- The last run's SEs for an arm this close to shipped were 0.03 to 0.04. With no true difference, "remove it" should pass nearly always.
- A trial on HOB with results dealt at random was used to see that the steps run.

## Limits

- Tested with raw GIH WR, not with the color and rarity correction, which isn't in the app yet.
- Drafters chose their decks. The controls catch only part of that. The frozen judges are shown and don't decide.
