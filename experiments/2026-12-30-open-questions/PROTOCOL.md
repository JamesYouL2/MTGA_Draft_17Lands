# Recency, and open questions 2 to 6 (registered 2026-12-30)

## Questions

From docs/06-known-gaps.md (branch docs/engine-v6), plus one about the lane.

1. **Recency.** To find the drafter's colors, the advisor counts a late pick up to three times as much as the first. Is that needed?
2. **The pair's win rate in a card's own score.** Value to the deck now counts fit to the pair too. Is it still needed there?
3. **Fit and strong lands.** Each was tested without the other. Does each still add something with the other in place?
4. **Color and rarity.** The full correction didn't pass, and its amounts were learned without counting fit. Does a smaller one, or one
   with better amounts?
5. **The pair's own strength.** Fit leaves it out on purpose. Should it count when choosing colors?
6. **The standout bonus.** It read about 0.05 points. Is it worth keeping?

## Arms

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | change |
|---|---|
| shipped | none |
| no-recency | every pick counts the same when finding the drafter's colors |
| no-pair-base | a card's own score uses its overall GIH WR, never the pair's |
| no-standout | no bonus for standing out in the pack |
| simple | those three together |
| no-fit | fit to the pair counts 0 in the deck score |
| no-lands | strong lands add nothing to value to the deck |
| neither | both of those |
| kinds-full | win rates corrected for color and rarity, by amounts learned with fit counted |
| kinds-half | half of that |
| strength-extra | a point of the pair's strength counts as 0.55 points of card rating in the deck score, as fit does |
| strength-learned | it counts as what players' decks say, about -0.25 |
| gihwr-only | picks by overall GIH WR alone (known worse, power check) |

**Amounts** ([amounts.json](amounts.json)) come from the other 18 sets, never the set drafted.

- *Color and rarity:* relearned with fit counted, they barely change (red 1.32 to 1.19, rares 2.09 to 1.87).
- *A pair's strength* is how much better its cards do in it than overall, on average. Among players' decks with the same deck score and
  fit, a stronger pair won **less** in 16 of 19 sets. A card's overall win rate already carries the strength of the pairs it is played
  in, and a bit too much of it. So strength-learned takes some away. This was known before registering. Drafting by it is what is new.

## Data

19 sets, 500 new drafts each (salt `openq1`), every arm on the same packs. The advisor drafts on one half of a set's games and is graded
on the other.

## Graders

Both come from real game results, and both must agree unless a rule below says otherwise.

- **Luck:** what each card adds by the luck of the draw, with fit to the pair counted. **New here:** nonbasic lands count too, at what each
  adds over a basic ([land_values.json](land_values.json), from the land regrade). KTK and TDM have no land read well enough by itself, so
  lands there get the average for their kind. Luck can't see how strong a pair is, or a deck that can't cast its spells.
- **Names:** deck facts, main colors and card names, with who played the deck held fixed.
- Facts and the frozen judges are shown, and decide nothing.

If a check in the report fails, no reading is shown.

## Rules (fixed now)

Mean of the 19 sets. An interval is 1.96 SEs, or 2.24 where two arms get a chance to pass. The SE is the larger of the one within sets
and the one from how much sets differ.

- **no-recency, no-pair-base, no-standout, simple:** *can go* if both intervals are above -0.10. *Keep* if that fails and either interval
  is wholly below 0. Otherwise *not settled*, and the part stays. If simple can go, offer to take out all three. If not, offer the single
  ones that can, and say they weren't tested together.
- **Fit and strong lands** (question 3): shipped less the arm without it. *Earns its place* if both intervals are above 0. *Hurts* if
  either is wholly below 0. Otherwise *not settled*, and it stays. How much fit adds with the lands less without them is shown.
- **Color and rarity** (2.24): passes if both intervals are above 0. If both arms pass, the one with the higher lower reading.
- **The pair's strength** (2.24): judged on names alone, with and without who played the deck held fixed, because luck can't see it. Both
  intervals must be above 0. Luck then shows only what it costs in cards. One kind of evidence is weaker than two, so a pass is a lead to
  confirm, not a port.

Nothing is ported without a yes.

## Limits

- Fit's weight, the lands' values and the color and rarity amounts come from these sets' game results. The drafts are new, but the games
  that grade them aren't.
- Luck's lands come from a prior plus each land's own reading, with their SEs added as if unrelated to the spells'. That makes luck's
  SEs a little too large.
- Lane changes can lead to decks that are harder to cast. Only names sees part of that.
