# Results: the bonus for standing out in the pack (2026-12-29)

[Run 52583737717](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/52583737717), 19 sets, 500 drafts each. Every check
passed. Full tables: [reports/report.md](reports/report.md).

**Registered verdict: remove the bonus, and don't double it.** The bonus does help, but only by about 0.05 points of game win rate.

| less shipped, points (SE) | facts | names | luck | sets below zero |
|---|---|---|---|---|
| no-bonus | -0.056 (0.016) | -0.045 (0.021) | -0.069 (0.028) | 16, 14 and 13 of 19 |
| double-bonus | +0.017 (0.007) | +0.007 (0.010) | +0.020 (0.009) | |

- **Both halves of the rule hold.** All three upper bounds for no-bonus are under 0, so the loss is real. All three lower bounds are
  above -0.15 (the lowest is -0.124), so it is too small to matter. The protocol said that means remove.
- **Doubling** gains 0.02 at most, against a bar of 0.30.
- 37% of final decks differ without the bonus, 16% with it doubled.
- BLB loses most (-0.23, -0.32, -0.47). Without it the means are about -0.05, -0.03 and -0.05.
- The frozen judges, which don't decide, agree: -0.045 to -0.052 without the bonus.

The bonus also widens the pack's spread of scores, which sets how far value to the deck moves a card. This run can't tell whether the
small gain comes from the bonus itself or from that.

Tested with raw GIH WR, not with the color and rarity correction.
