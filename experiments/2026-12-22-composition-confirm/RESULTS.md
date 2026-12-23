# Can the draft advisor drop its composition multipliers? Results

**Verdict: yes.** no-composition passes all four rules on fresh drafts, and the
power check holds this time. Ported on `simplify/no-composition-multipliers`.

Run 51207799580: 19 sets, 1,000 fresh drafts each, 18,837 graded pairs of decks.
Every check passed. Tables: [reports/report.md](reports/report.md).

## no-composition minus main, win-rate points (SE)

| deck score | C | C+ | D | rank regret | top card changed |
|---|---|---|---|---|---|
| +0.041 (0.004) | +0.017 (0.006) | -0.030 (0.007) | +0.034 (0.008) | +1.1 SE | 2.12% |

| rule | result |
|---|---|
| 1. 95% lower bound over -0.05 on the deck score and C | yes: +0.032, +0.005 |
| 2. rank regret under +2 SE | yes: +1.1 |
| 3. no set worse on both | yes: none |
| 4. C+ lower bound over -0.10 | yes: -0.043 |

**Power:** win rate alone reads -1.44 and -1.50 points, and +4.4 SE on rank
regret.

## What it means

- **This is a simplification.** The gains are a few hundredths of a point.
- **C+ still disagrees, slightly.** It counts creatures and removal, and reads
  0.030 lower.
- **Decks hardly change shape:** 0.011 fewer creatures, 0.025 fewer removal
  spells and 0.027 fewer dual lands a deck. In five sets (KTK, LTR, NEO, TLA,
  TMT; 2,480 decks a head, looked at after the run), decks with fewer than 10
  creatures went from 32.3% to 32.6%, and decks with no removal from 0.7% to
  0.9%.

## Correction to the protocols

This protocol and the ablation's say the deck score has terms for creatures,
removal and the curve. It doesn't: it counts card quality, colors, missing
fixing and missing spells. So after the port nothing in the advisor asks for
creatures, removal or 2-drops as such. The decks came out as good anyway. The
rules and readings don't depend on that claim.

## The port

Branch `simplify/no-composition-multipliers`, off 4.38. It repeated the first
2 drafts of KTK, LTR, NEO, TLA and TMT: all 10 drafts, 392 scored picks and the
decks, are identical to the measured head's records. #309 was still open, so
the check on top of it is still to do if it merges first.
