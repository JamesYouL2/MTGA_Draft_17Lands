# What good drafters do, and what pays: results (2026-12-29)

Every public PremierDraft draft with games in 19 sets: about 2.1 million drafts after filters, 384,000 of them by strong
players (60%+ over 50+ games). Data from fork run 52436914107. All readings: [readings.md](reports/readings.md) and
[lean_check.md](reports/lean_check.md). Win = game win-rate points, with the drafter's record held equal. TLA and TMT have
no first picks in their public files, so first-pick readings use 17 sets.

## Short answers

| question | answer |
|---|---|
| Lean on colors early? | Yes, from pick 2. Leave for a card 3+ points better in GIH WR at picks 2-3, about 5+ later in pack 1. |
| Stay open until late pack 1 or pack 2? | Keep the second color open, not the first. Pairs settled by pick 5 did best. |
| Move late for a bomb? | Rarely done and rarely needed. Taking or splashing it is slightly good; rebuilding around it is rare. |
| One main color, to catch bombs? | One main color is good, but not because of bombs. |
| Bombs or overall quality? | Both. A bomb is worth about as much as making every other spell 0.8 points better. |

## Disagreement

- The advisor and a strong player agree on 46% of picks (1 to 9). Two strong players would agree on about 43% (a choice
  model, so somewhat low). The advisor is no odder than another good player.
- Players split most at picks 2 to 4 of pack 1 (34%), and when the best card is outside their colors (36-39%). They split
  least late in a pack (50%) and when the best card is in their colors by 3+ points (62%). Three-color sets split most.
- **The advisor's difference has a direction.** Share staying in the colors taken so far, same packs:

| the best outside card is | pack 1, picks 4-6: players | advisor | picks 7-10: players | advisor | pack 2, picks 1-4: players | advisor |
|---|---|---|---|---|---|---|
| 1 to 3 points better | 55% | 33% | 62% | 23% | 68% | 76% |
| 3 to 5 better | 35% | 9% | 46% | 4% | 52% | 59% |

  The app has no off-color penalty in pack 1 (`src/advisor/engine.py`, `_calculate_castability_v5`) and a 0.30 multiplier from
  pack 2. So it is looser than players in pack 1 and tighter afterwards.

## Leaning

Win-rate points from taking the in-color card, against drafters who left at the same pick and the same gap:

| the best outside card is | picks 2-3 | picks 4-6 | picks 7-10 | pack 2, 1-4 |
|---|---|---|---|---|
| level | +0.62 (0.05) | +0.68 (0.04) | +0.59 (0.06) | +0.77 (0.05) |
| 1 to 3 points better | +0.13 (0.05) | +0.43 (0.05) | +0.48 (0.05) | +0.55 (0.07) |
| 3 to 5 better | -0.13 (0.08) | +0.20 (0.07) | +0.19 (0.07) | +0.32 (0.09) |
| 5 to 8 better | -0.61 (0.12) | -0.31 (0.11) | -0.15 (0.15) | +0.08 (0.10) |

- Strong players show the same pattern. Holding the drafter's earlier habit of staying equal moves these by 0.03 or less.
  A placebo (the best card in the round 3 opening pack) shows nothing.
- First five picks with 4 or 5 of one color: +1.21 (0.07) over 2 or fewer, with card and pack quality held equal.
- Pairs settled by pick 5: +0.95 (0.14) over picks 11-15. Settled early in pack 2: level. Late in pack 2: -1.15 (0.14).
  In pack 3 or never: -2.11 (0.15). Part of this is luck: a draft that goes well has no reason to move.
- The top color after five picks is in the final deck 91% of the time, after pack 1 95%. The pair after pack 1 is the final
  pair 73% of the time. Nearly all the rest change one color.

**Rough size for the advisor:** it leaves its colors 3.2 times a draft in picks 2-10 of pack 1, against players' 2.2. Priced
with the table (each set with the other 18), that costs 0.68 (0.04) points a draft. This is a ceiling-type estimate: it
prices the advisor's picks with what players' choices were worth, and adds up picks that aren't independent.

## Late bombs (opened packs are random)

Bomb: top 5% of a set's spells by GIH WR, about 6 points above the average card.

| first pack of the round holds | pack 2: wins | pack 3: wins |
|---|---|---|
| a bomb in your colors | +2.65 (0.16) | +2.56 (0.15) |
| a one-color bomb outside them | +0.57 (0.10) | +0.33 (0.09) |

- Outside bombs in pack 2: 40% take it, 29% play it, 19% end with it in a main color. In pack 3: 21%, 14%, 4%.
- In pack 3 a color changes in 12.0% of drafts with an outside bomb and 10.2% with none, so the bomb moves about 2 in 100.
  In pack 2: 35.6% against 26.4%, about 9 in 100.
- When an outside bomb is played it adds about half of what one in color does (+1.5 and +1.4, against +3.1 and +3.0).
- Taking it beat passing it by +0.41 (0.13) in pack 2 and +0.45 (0.16) in pack 3. These two compare choices, not chance, and
  the halves differ (+0.17 / +0.66; +0.11 / +0.79).

## One main color

- With quality held equal, a second color as deep as the first costs 0.52 (0.04) per SD at the start of pack 2, and 0.68 (0.07) at
  pack 3. A deep third color costs more: 0.88 and 1.47.
- One-main-color drafters do move into an outside bomb more in pack 2 (24% against 16% for an even pair), but gain no more from
  opening one (+0.51 (0.13) against +0.59 (0.14)).

## Bombs or quality

- One more bomb: +2.01 (0.11). All other spells a point better on average: +2.51 (0.16).
- Across real decks, the others' quality explains more (2.2 points per SD) than the number of bombs (1.6).
- Against the average deck: no bombs but deep +1.7; one or two bombs and average +0.7; three or more and average +4.5;
  no bombs and thin -4.3; three or more and deep +8.1. Three-bomb decks are rare: each of those two groups is about 1% of decks.
- A point of GIH WR counts for more at the top: +0.43 for one of the best three spells, +0.09 to +0.14 for one of the rest.
  This fits the blind-spot finding that GIH WR is too harsh on rares.

## Limits

- The leaning, settling, one-color and deck readings compare drafters who chose differently. Unseen reasons (reading that a color
  is flowing) can remain. Only the opened-bomb readings rest on chance.
- Card quality is GIH WR from the other half of the drafts, which has its own faults by color and rarity.
- "Colors so far" is the two colors with the most quality in the pool, whatever the drafter had in mind. It fits three-color
  sets poorly.
- Exploratory: nothing here was a registered test, and nothing in the app changes from it.

## Next (proposed)

Put a pack 1 lean in the advisor (an off-color multiplier that tightens over picks 2 to 15) and test it in simulated drafts
against the shipped version.
