# Results: an empty slot stays an average card (2026-12-26)

**Verdict: keep the average.** Run
[51898966592](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/51898966592), 18,875
fresh drafts in 19 sets, all checks and power checks passed. Table:
[`reports/report.md`](reports/report.md). Win-rate points against the average level (SE):

| level, SDs from the mean | deck score | C | C+ | D | deck score + fit + lands | C + fit + lands | passes |
|---|---|---|---|---|---|---|---|
| -0.15 | -0.035 (0.005) | -0.038 (0.008) | -0.087 (0.008) | -0.087 (0.010) | -0.135 (0.010) | -0.137 (0.011) | no |
| +0.15 | -0.011 (0.006) | -0.004 (0.008) | +0.050 (0.009) | +0.046 (0.010) | +0.130 (0.010) | +0.138 (0.012) | yes |
| +0.30 | -0.094 (0.007) | -0.078 (0.011) | +0.013 (0.011) | +0.018 (0.013) | +0.171 (0.013) | +0.187 (0.015) | no |
| +0.45 | -0.228 (0.009) | -0.186 (0.012) | -0.069 (0.013) | -0.064 (0.015) | +0.126 (0.015) | +0.168 (0.018) | no |
| by picks left | -0.002 (0.006) | +0.006 (0.008) | +0.045 (0.009) | +0.056 (0.011) | +0.111 (0.011) | +0.119 (0.012) | yes |
| by picks left and pool | -0.099 (0.007) | -0.083 (0.010) | +0.010 (0.011) | +0.011 (0.014) | +0.173 (0.013) | +0.189 (0.015) | no |

- **Below average loses on every judge**, even a little below and with the floor at zero.
- **Slightly above average is a tie on the frozen deck score and C.** +0.15 and picks-left pass
  the four rules and win on the deciding judges, but the third condition (a gain on the
  frozen deck score and C as well) isn't met, so nothing is ported.
- **Most of their gain is lands.** The land term is +0.12 of +0.15's gain of +0.13 to +0.14, and
  +0.09 of picks-left's +0.11 to +0.12. The value of a land is the least certain part of the
  judges. C+ and D do read +0.05 for both, so a small real gain isn't ruled out.
- **Following picks left does no better than a fixed +0.15. Adding the pool's quality is
  worse,** and reads much like a fixed +0.30.

## After the fact: a level for each set

Sets differ in how good the cards that fill a slot are (-0.2 to +0.45 SDs, as measured in
`fill_level.py`). That doesn't predict where a higher level helps: over 19 sets, the correlation
with +0.15's reading is +0.11, +0.07, -0.05 and +0.03 on the deck score, C, C+ and D. No reason to test it.

## Limits

Models grade the decks; these are not game results. Measured with the value of a card to the
deck at weight 1.

## Read again with measured land values (2026-12-26)

[Land value](../2026-12-26-land-value/RESULTS.md) found the land term far too large. With the measured
values, +0.15's gain on the deciding judges is +0.04 and +0.05 instead of +0.13 and +0.14. The verdict is the same.
