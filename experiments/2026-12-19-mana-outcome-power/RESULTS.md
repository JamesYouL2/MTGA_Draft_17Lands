# The smallest gain an outcome check of the protected land search could show

**With every three-or-more-color deck in the 19 dumps, the check could show a
gain of about 0.1 points of game win rate. With a quarter of them, 0.2 points.**
No game result was looked at: the pool files used here hold none.

Run locally on 2026-12-19. Tables: [reports/power.md](reports/power.md).

## How the check would work

Compare drafters' decks that have the same spells but better or worse lands.
Each deck's shortfall is how much the protected search (M3,
`../2026-12-19-mana-allocation-guarded/`) could improve its lands from the same
pool. Regress the result of each game on that shortfall, with controls for set,
player and spells. The slope, times what the search adds to the app's own decks,
is the gain.

How precise that is depends on the number of games and on how much the shortfall
varies between decks. The second was measured on 4,275 random drafters' decks
(150 a set with three or more colors, 75 with two; 40-card decks only).

## Smallest gain, in points of game win rate

Found 80% of the time at 2 standard errors, using every deck in the dumps
(brackets: 95% range from redrawing the sample):

| decks | on turn-3 castability | on the payable share |
|---|---|---|
| three or more colors (1.25 million decks, 5.6 million games) | 0.054 (0.052 to 0.058) | **0.099 (0.095 to 0.107)** |
| two colors (1.35 million decks, 6.1 million games) | 0.022 (0.021 to 0.025) | 0.045 (0.043 to 0.050) |

The payable share is the better reading for the check, though it is the less
precise one. It is what the search raises, and it counts late spells; turn-3
castability would miss them.

Decks of three or more colors needed, on the payable share:

| smallest gain | decks |
|---|---|
| 0.05 | 4.9 million, four times what exists |
| **0.1** | **1.23 million, nearly all of them** |
| 0.2 | 308,000 |
| 0.3 | 137,000 |
| 0.5 | 49,000 |

## Seen in the sample

- The search changes the lands of 68% of drafters' decks with three or more
  colors and 35% of two-color decks.
- It adds less to drafters' decks (+0.86 payable share with three or more colors)
  than to the app's (+1.76), so drafters already build better mana than the app.
- The shortfall is about the same for strong and weak players. That helps: skill
  is the first thing that could pass for an effect of lands.
- A few decks carry the test: the 5% furthest from the average hold about half
  of the spread.

## Limits

- This is the limit from chance alone. Drafters who build better mana may also
  play better in ways the controls miss, and more games don't fix that. An
  estimate near 0.1 would be weak evidence for that reason.
- It assumes a point of payable share is worth the same everywhere, and the same
  in drafters' decks as in the app's.
- Several decks from one draft are counted as separate. Earlier work found almost
  no deck-to-deck spread left after the player controls, so this should matter
  little.
