# The budget (M1) and power (M4)

1071539 decks, 4832683 games, 4.51 games a deck, game win rate 0.5531.

## Game win rate by tracked record before the game

| wins-losses before | games | win rate |
|---|---|---|
| 0-0 | 1,071,539 | 55.8 |
| 0-1 | 358,651 | 56.0 |
| 0-2 | 114,349 | 56.3 |
| 1-0 | 552,186 | 55.4 |
| 1-1 | 389,382 | 55.4 |
| 1-2 | 190,017 | 55.4 |
| 2-0 | 292,432 | 55.4 |
| 2-1 | 316,635 | 55.2 |
| 2-2 | 208,190 | 54.7 |
| 3-0 | 155,208 | 55.3 |
| 3-1 | 228,218 | 54.8 |
| 3-2 | 188,192 | 54.8 |
| 4-0 | 81,637 | 55.3 |
| 4-1 | 151,611 | 54.7 |
| 4-2 | 151,719 | 54.7 |
| 5-0 | 41,480 | 55.1 |
| 5-1 | 93,542 | 54.2 |
| 5-2 | 111,279 | 54.0 |
| 6-0 | 18,360 | 55.3 |
| 6-1 | 48,961 | 54.4 |
| 6-2 | 69,087 | 54.2 |

## Deck-to-deck spread left at each level

Record terms and the spread fit together; s is in log-odds against opponents of the same record.

| level | s, log-odds (SE) | win-rate points | scale c | wins-before terms (1..6) | losses-before (1, 2) |
|---|---|---|---|---|---|
| set + play | 0.2464 (0.2672) | 6.09 | 1.055 | -0.04 -0.08 -0.12 -0.15 -0.19 -0.21 | +0.03 +0.06 |
| + player | 0.0137 (0.0447) | 0.34 | 1.000 | -0.08 -0.14 -0.20 -0.24 -0.31 -0.34 | +0.06 +0.10 |
| + score (A) | 0.0049 (0.0285) | 0.12 | 1.000 | -0.09 -0.16 -0.23 -0.29 -0.36 -0.40 | +0.07 +0.13 |
| + composition (B) | 0.0050 (0.0276) | 0.12 | 1.000 | -0.09 -0.16 -0.23 -0.29 -0.36 -0.40 | +0.07 +0.13 |
| + C out of set | 0.0027 (0.0219) | 0.07 | 1.000 | -0.09 -0.17 -0.24 -0.30 -0.37 -0.42 | +0.07 +0.13 |
| + D out of set | 0.0043 (0.0258) | 0.11 | 1.000 | -0.09 -0.17 -0.24 -0.30 -0.37 -0.42 | +0.07 +0.13 |
| + D+ out of set | 0.0030 (0.0243) | 0.07 | 1.000 | -0.09 -0.17 -0.24 -0.30 -0.38 -0.42 | +0.07 +0.13 |
| reversed: + B's deck facts, no player | 0.2922 (0.0165) | 7.22 | 1.067 | -0.07 -0.14 -0.20 -0.26 -0.33 -0.37 | +0.06 +0.12 |
| reversed: + D out of set, no player | 0.3129 (0.0152) | 7.74 | 1.078 | -0.08 -0.15 -0.23 -0.29 -0.37 -0.42 | +0.07 +0.14 |

The player buckets explain 99.7% of the set-and-play spread (s^2); the spread left after them is within 2 SEs of zero.

Share of the spread left after the player buckets that each deck part explains (only readable where the spread is clear of zero):

- + score (A): 87.4% (its spread is within 2 SEs of zero)
- + composition (B): 86.7% (its spread is within 2 SEs of zero)
- + C out of set: 96.1% (its spread is within 2 SEs of zero)
- + D out of set: 90.1% (its spread is within 2 SEs of zero)
- + D+ out of set: 95.2% (its spread is within 2 SEs of zero)

Deck parts first, before the player (share of the set-and-play spread):

- reversed: + B's deck facts, no player: -40.6%
- reversed: + D out of set, no player: -61.3%

## Power (M4)

Decks per arm to see a difference in mean game win rate at 2 SEs between two groups of real decks, from the spread of deck residuals (game results less a plain fit) after each level:

| residuals after | 0.25 pts | 0.5 pts | 1 pt | 2 pts |
|---|---|---|---|---|
| set + play | 116,774 | 29,194 | 7,299 | 1,825 |
| + player | 112,304 | 28,076 | 7,019 | 1,755 |
| + composition (B) | 111,423 | 27,856 | 6,964 | 1,741 |
