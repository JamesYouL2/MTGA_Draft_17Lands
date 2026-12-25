# Colors in the advisor, and the deck builder's 70/30 blend (2026-12-24)

**Verdict: keep both rules. No head passes, so nothing is ported.** Run 51688885564,
19 sets, 1,000 fresh drafts each, on the app with the shrink (6cf3b38). All checks
passed, and the power check read 1.8 points worse, as it should.

Head minus base, win-rate points (SE) on the two deciding judges:

| head | deck score + fit | C + fit | rank regret | sets worse on both |
|---|---|---|---|---|
| count-lane | -0.119 (0.008) | -0.136 (0.010) | -0.7 SE | 10 of 19 |
| pair-only | -0.060 (0.006) | -0.052 (0.007) | +0.4 | 1 |
| both | -0.189 (0.010) | -0.200 (0.012) | -0.2 | 15 |
| deck-lane | -0.079 (0.009) | -0.067 (0.012) | -1.8 | 4 |
| deck-lane-both | -0.138 (0.010) | -0.124 (0.013) | -1.4 | 6 |
| deck-in-lane | -0.156 (0.009) | -0.228 (0.011) | **+3.4** | 10 |

To pass, a head needed 95% lower bounds above -0.05 on both.

## Reading

- **Lane by card count** costs 0.12 to 0.14 points, below zero in all 19 sets. The win
  rates and recency in today's rule earn their place.
- **One pair for picks and decks** doesn't help, either way round. Forcing deck value
  into the lane is the worst change here: worse in all 19 sets on both judges, and the
  only head to fail rank regret. Letting the best build set the lane costs 0.07 to 0.08.
  So the disagreement is useful: deck value keeps a second pair open.
- **deck-lane depends on the set:** TDM (+0.18 and +0.17) and LTR (+0.08 and +0.07) gain,
  while BLB, DFT and SOS lose about 0.2 to 0.3. Counting that spread, its interval is about
  -0.13 to -0.03. It wasn't registered as a rule for some sets, and picking those out now
  would be reading luck.
- **The blend** is the closest call: dropping it costs 0.05 to 0.06, even on judges that
  count pair fit. The estimate itself is just past the bar.

## Limits

- The ratings hold half of each dump's games, so pair rates are noisier than the live
  app's late in a format, which favors the blend. The protocol said a narrow failure of
  pair-only might not hold there. It stays untested.
- Models graded the decks. These are not game results.
- The intervals in the rules use the error within sets. With the spread between sets
  instead, every head still fails (computed afterwards).

## What follows

The app stays as it was for the next run, the creature and removal term
(`exp/creature-term`): 6cf3b38. Tables: [reports/report.md](reports/report.md).
