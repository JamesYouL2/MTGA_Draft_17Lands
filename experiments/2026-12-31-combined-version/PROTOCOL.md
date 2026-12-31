# The version to ship: half the color and rarity correction in, recency and standout out (registered 2026-12-31)

## Question

[Yesterday's run](../2026-12-30-open-questions/RESULTS.md) passed three changes, each tested alone: win rates corrected by half for color and
rarity, no recency when finding the drafter's colors, and no bonus for standing out in the pack. **Do they hold up together, on new drafts?**

## Arms

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | change |
|---|---|
| shipped | none |
| lean | no recency and no standout bonus |
| half | win rates corrected for color and rarity at half strength |
| combined | half and lean together: the version to ship |
| gihwr-only | picks by overall GIH WR alone (known worse, power check) |

The changes are yesterday's own code and amounts. A set's amounts come from the other 18 sets.

## Data and graders

19 sets, 1,000 new drafts each (salt `combo1`), twice yesterday's number. Every arm sees the same packs. The advisor drafts on one half of a
set's games and is graded on the other. **Luck** (with fit and nonbasic lands) and **names** decide, as yesterday. Facts and the frozen judges
are shown, and decide nothing. If a check in the report fails, no reading is shown.

## Rules (fixed now)

Mean of the 19 sets, on luck and names. The SE is the larger of the one within sets and the one from how much sets differ.

1. **Combined** less shipped: *passes* if both 95% intervals (1.96 SEs) are above 0.
2. **Taking the two parts out**: *can go* if both 95% intervals are above -0.10. It is asked twice:
   - on top of the correction: combined less half;
   - without it: lean less shipped.
3. **Half** less shipped: *passes* if both intervals at 2.24 SEs are above 0, since it is the second chance for a gain.

| what passes | what to offer |
|---|---|
| 1, and 2 on top of the correction | all three changes |
| 3, but not that | the correction alone |
| neither row above, but 2 without the correction | the removals alone |
| none | nothing |

If the first row holds, the removals can still be offered alone only if "without it" passes as well.

Nothing is ported without a yes.

## Limits

- The drafts are new, but the games that grade them are the ones used yesterday. A quirk of those games would show up again. So this
  tests whether the changes work together and hold on other packs, not whether they hold on other games.
- An app would use one set of amounts, learned from all the sets. These are learned from 18, and differ a little by set.
