# Good players' biggest mistakes: results (2026-12-29)

19 sets, 384,000 drafts by strong players, picks 1 to 9 of each pack. Tables: [readings](reports/readings.md),
[stricter checks](reports/stricter.md), [the advisor](reports/advisor.md), [examples](reports/examples.txt).

**The model can be trusted on what others would take.** On drafts it never saw, the card it gives 71% was taken 69% of the time,
and it expected 2.05 picks against the grain a draft where there were 2.19.

## Bottom line

A strong player goes against the grain 2.2 times a draft. About 1.5 of those are for a card with a win rate 1+ points lower.
Each such pick goes with 0.64 (0.04) points less win rate for the draft, so about 1 point a draft. 28% of drafts have none.

| mistake | a draft | cost each (SE) | with two clear colors |
|---|---|---|---|
| a weaker card, same colors (4 points lower on average) | 0.61 | -0.87 (0.05) | -0.76 (0.09) |
| leaving the colors | 0.80 | -0.85 (0.05) | -0.73 (0.10); in pack 1 -1.19 (0.19) |
| a rare over a better common or uncommon, any colors | 0.09 | -1.19 (0.13) | |
| a dual outside the pair, over a spell | 0.15 | -0.71 (0.12) | |

The rows overlap: the rare row counts picks that are also in the first two. Cards from "leaving the colors" with two clear colors
made the deck 35% of the time, rares over better cards 43%, the usual card 89%.

## What is not a mistake

- **An equal or better card in the same colors that others wouldn't take**: -0.06 (0.10) when level, -0.11 (0.19) when 1+ points
  better. In the same colors, GIH WR can be trusted over the crowd's taste. It also says that players who go against the grain
  aren't just worse players.
- **Staying in the colors when others would leave.** The first reading was the largest of all (-1.58), but it was wrong: those who
  took the outside card were often in its color already, as a third color. With two clear colors it reads +0.32 (0.20), in 8 sets.
- **Creature or removal**: taking a creature over removal (-0.63) costs about what the reverse does (-0.59). No bias to fix.
- A colorless land over a spell: -0.36 (0.19), and the halves disagree.

## Leaving the colors costs even for a better card

| the outside card's GIH WR against the usual card's | cost (SE) |
|---|---|
| 3+ points lower | -1.43 (0.10) |
| 1 to 3 lower | -0.82 (0.07) |
| level or better | -0.49 (0.07) |

## The advisor on the same packs and pools (5,532 drafts, no win rates read)

| against the grain, a draft | players | advisor |
|---|---|---|
| a weaker card, same colors (rarer cards included) | 0.76 | 0.23 |
| a land over a spell | 0.20 | 0.05 |
| **leaving the colors in pack 1** | 0.21 | **0.45** |
| leaving the colors in packs 2 and 3 | 0.60 | 0.49 |
| an equal or better card, same colors (not a mistake) | 0.18 | 0.69 |

The advisor avoids most of these mistakes. The exception is the known one: it leaves its colors in pack 1 twice as often as
strong players do. **Tested since, on `exp/lean-and-rarity`: making it stay does not help** (-0.15 (0.03) and -0.04 (0.04) points on real
results). So for the advisor this is a difference from players, not a mistake.

## Limits

- A matched comparison, not a random one. Placebo readings are zero, except for lands over spells (-0.03 (0.01) points of GIH WR).
- The model sees colors and cards, not synergy, curve or what the player knew of the table. Some picks against the grain are right.
- "The usual card" is what most strong players take. For rares that includes collecting them.
- The stricter checks, the rare row and the split of land picks were added after the first readings.
- Sizes a draft are frequency times cost, not a test of removing the mistakes.
