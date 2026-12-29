# Results: the strong lands PR holds on games the advisor didn't see (2026-12-29)

Saved decks of runs 51993264805 (18,845 drafts) and 52364917651 (9,055), graded again. Table: [reports/report.md](reports/report.md).
Win-rate points (SE), #340 as it is now (strong lands plus the two review fixes) less no land value:

| | points | sets above 0 |
|---|---|---|
| spells given up, by the luck of the draw | -0.16 (0.03) | 3 |
| lands, by the luck of the draw on the grading half | +0.28 (0.07) | 18 |
| **both** | **+0.12 (0.04)** | 16 |
| facts, fit on game results | +0.07 (0.03) | 15 |
| names, fit on game results | +0.12 (0.04) | 18 |

**By the rule, the change stays.** The PR had claimed +0.15 with land values partly from the games it drafted on.

- LTR +0.60 and MSH +0.51 lead (before the fixes, which change nothing there). TMT is lowest, -0.09 (0.07).
- On facts alone EOE, FIN and NEO read about 0.1 worse. Facts misprice lands, and the other two measures don't agree.
- **The fetch fix costs something in SNC:** spells and lands -0.07 (0.06), facts -0.31 (0.06), names -0.23 (0.07). It is about zero elsewhere.
  Its fetch lands find three colors and measured 0.35 to 0.60 points in decks that play two of them.

## Limits

- The two runs' effects are added; the PR as it is was not drafted against no land value on the same drafts.
- The drafts predate 4.40. The PR's picks were the same on both in the check at the time.
- The SEs don't include the error in each land's own value, but the spread between sets does.
- This was graded after the PR's result was known. The rule was written before any of these readings.
- `support/` has the scripts that fit the graders; they read local copies of runs' artifacts under `~/.cache`.
