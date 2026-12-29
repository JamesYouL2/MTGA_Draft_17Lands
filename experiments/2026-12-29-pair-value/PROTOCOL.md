# Value to the deck by each card's fit to the color pair (registered 2026-12-29)

## Question

Value to the deck asks how much a card adds to the best deck the pool can build. It rates every card by its overall GIH WR,
whatever that deck's colors are. But when players took the lower GIH WR card, they were right mostly where it was the better one in
their color pair (+0.32 points a pick), and the advisor makes that pick only 6 to 7% of the time. **Does rating a card by its fit to
the pair, inside value to the deck, draft better decks?**

## Fit

A card's **fit** to a pair is its GIH WR in decks of that pair less its overall GIH WR, less the average of that over the pair's
cards (by copies seen), times n / (n + 1000) for n copies seen. A strong pair lifts no card, so this is not the pair rate the deck
score used to have, which over-rewarded strong pairs. A build that is not in two colors uses its first two, as the app does already.

## Arms

The app is main at 12fe15e. Only the line that rates a card in the deck score changes: overall GIH WR, plus fit.

| arm | the deck score counts fit |
|---|---|
| shipped | nowhere |
| **pair-picks** | in value to the deck, while drafting |
| **pair-picks-and-deck** | there, and when Suggest Deck builds the final deck |
| gihwr-only | picks by overall GIH WR alone (known worse, power check) |

## Data

19 sets, 500 new drafts each (salt `pairvalue1`). Every arm drafts, and works out fit, on one half of a set's games. Results come
from the other half.

## Graders

All three are fit on real game results. The earlier versions could not see a color pair, so each gets fit too:

- **luck**: a deck's cards at their worth by the luck of the draw, plus its fit at its worth. Both come from one regression: each card
  has its own worth, and one number says what a point of fit adds a copy. A strong player or pair can't fake it.
- **names**: deck facts, main colors, card names, colors and rarities, with the player controlled for, plus the deck's mean fit.
- **facts**: deck facts with the player controlled for, plus the deck's mean fit.

Fit always comes from the half the results are not in. If a card fit a pair only by luck there, the results say so.

Luck and names decide, as they did for the color and rarity correction. Facts is shown.

## Checks (if one fails, no reading is shown)

All sets are there. 90% of the drafts are read. Results dealt at random read zero with fair SEs. gihwr-only is worse on facts and
names by 3 SEs. Worth by the luck of the draw rises with GIH WR. A point of fit is worth more than zero by 3 SEs over the sets.

## Verdict (fixed now), for each of the two arms less shipped

Points of game win rate, equal weight for each set. The SE is the larger of the one from the sets' own SEs and the one from how
much the sets differ.

- **Works:** +0.30 or more on both, with both 95% intervals above 0.
- **Real but small:** both intervals above 0, but not +0.30 on both.
- **Drop it:** neither of those, and an upper bound is under 0.30.
- **Not settled:** anything else.

If both arms work, the one to offer is pair-picks-and-deck only if it also beats pair-picks with the interval above 0 on both graders.
Nothing is ported without a yes.

## Known before registering

- What a point of fit is worth a copy, by half, on three sets' real results: HOB +0.27 and +0.26, TMT +0.15 and +0.23, KTK +0.01 and
  +0.05. A point of overall GIH WR is worth about 0.33. So fit is used at full strength, and it will probably do little in KTK.
- On 40 HOB drafts, pair-picks changed about 7 of 45 picks and raised the deck's mean fit from -0.03 to +0.18 a spell.
- The steps were tried on those drafts with results dealt at random, so no real reading of an arm was seen. The frozen judges were:
  they read pair-picks about 0.5 points lower there. They rate cards by overall GIH WR alone, so they see what it gives up and not
  what it gains. They don't decide.

## Limits

- Fit is one number for a card and pair. It doesn't know why the card fits.
- Late in a real format there are many games behind each pair. Early on there are few, and fit is pulled toward zero.
- Drafters chose their decks. The controls catch only part of that. Luck doesn't have that problem, but it can't see casting.
