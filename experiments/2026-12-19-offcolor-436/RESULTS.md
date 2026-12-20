# One off-color multiplier on 4.36: results

**Verdict: flat.** From pack 2, one 0.30 multiplier for every off-color card
drafts decks at least as good as 4.36's splash, fixing and double-pip rules.
Both candidates pass, and the protocol prefers flat. It is ported on
`feat/offcolor-one-multiplier`.

Simulations: run 50518168235. Report: run 50570680623 (Amendments 1 and 2).
9,431 decks from 500 fresh drafts in each of 19 sets. Tables:
[reports/report.md](reports/report.md). Every check passed, and the run has
power: win rate alone reads −1.59 and −1.63 points (over 60 SE).

## Against 4.36, win-rate points (SE)

| head | deck score judge | C | C+ | D | rank regret |
|---|---|---|---|---|---|
| **flat** | +0.011 (0.006) | +0.028 (0.008) | +0.026 (0.009) | +0.041 (0.010) | +1.3 SE |
| flat-guard | +0.002 (0.006) | +0.003 (0.007) | +0.004 (0.007) | −0.000 (0.008) | +0.8 SE |
| noguard | +0.006 (0.002) | +0.017 (0.004) | +0.015 (0.004) | +0.027 (0.005) | +1.3 SE |

| rule | flat | flat-guard |
|---|---|---|
| 1. 95% lower bound over −0.05 on both rule judges | yes: −0.002, +0.011 | yes: −0.010, −0.011 |
| 2. rank regret under +2 SE | yes | yes |
| 3. no set worse on both | yes | yes |

flat reads above flat-guard on every judge (+0.009 and +0.025 on the rule
judges), so the exception for flat-guard doesn't apply.

## What it means

- **This is a simplification, not a gain.** The readings favor flat, but by a
  few hundredths of a point.
- **4.36's double-pip guard costs a little.** Removing only the guard (noguard)
  reads better on every judge, 2.6 to 5.4 SE.
- **The price is a few odd-looking picks.** From pack 2, a double-pip off-color
  card with fewer than two fixing cards is the top card in 0.33% of the
  drafters' picks, up from 0.02%. The judges grade the final deck and can't see
  whether a pick looks wrong. flat-guard avoids this and also passes, so it is
  the fallback if those picks aren't wanted.
- The top card changes in 1.8% of picks.

## Fresh drafts

flat was fixed before the run and passed on fresh drafts, as it did in run
47950297831 against the version before 4.36. Nothing was chosen from this
run's readings, so it needs no further confirmation.

## The port

`feat/offcolor-one-multiplier` (5cfa2fe), one commit off 4.36. It replayed the
first 5 drafts of each set, the drafter's picks and its own draft. All 95
drafts are identical to the measured head's records: scores, top cards, decks.
It replaces `feat/offcolor-flat`, which was written before 4.36's guard.
