# Results (2026-12-29, fork run 52632828035)

**pair-picks: DROP IT. pair-picks-and-deck: NOT SETTLED.** Nothing is ported. All checks passed. The full tables are in
[reports/report.md](reports/report.md).

Points of game win rate against shipped, 19 sets (SE):

| arm | luck (decides) | names (decides) | facts |
|---|---|---|---|
| pair-picks | +0.117 (0.073) | +0.264 (0.055) | +0.333 (0.050) |
| pair-picks-and-deck | +0.156 (0.080) | +0.303 (0.061) | +0.391 (0.057) |
| the second less the first | +0.039 (0.014) | +0.039 (0.012) | +0.058 (0.013) |

All three graders read a gain for both arms. On luck, neither 95% interval clears zero. For pair-picks its upper end is +0.26, under
the +0.30 the rule asks for. For pair-picks-and-deck the interval is -0.001 to +0.313, so the rule leaves it open.

## Why the gain is small

- By luck, a point of fit is worth +0.189 (0.017) a copy, and a point of overall GIH WR +0.34. The arms counted them the same. They
  gained 4.5 points of fit a deck (+0.87) and gave up about 0.7 of that in the cards' own worth.
- So fit was real but weighed too heavily. The ratio says about 0.55.

## Not registered: read after seeing the results

- A point of fit was worth almost nothing in KTK (+0.03) and TDM (+0.04), and little in SNC (+0.10), the three-color sets. The second
  arm reads +0.07 facts, +0.01 names and -0.40 luck there, and +0.45, +0.36 and +0.26 in the other 16 sets. These sets were picked
  out after the fact, so this is a lead, not a finding.
- The weight of 0.55 comes from the same results. It needs a test on new drafts.
