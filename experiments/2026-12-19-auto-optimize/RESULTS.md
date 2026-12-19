# A better Auto-Optimize swap (E4): results

**Verdict: P4.** Trying the 5 lowest-rated spells against the 5 best sideboard
spells, and making the swap that raises the deck score most, beats the current
button on drafters' decks and stops it from hurting the app's own decks. It is
ported on `feat/auto-optimize-score`.

Run locally on 2026-12-19: 166,994 pools, 17 sets. Tables:
[reports/swaps.md](reports/swaps.md). Both checks passed: the current button
rebuilt 2A's deck in 99.95% of cases, and 2A's decks regraded exactly.

## One press, in points of game win rate (every SE is 0.002 or less)

| | drafters' decks: C / C+ / D | app's first suggestion | app's top-rated deck |
|---|---|---|---|
| P0, current button | +0.456 / +0.458 / +0.425 | -0.111 / -0.110 / -0.083 | -0.104 / -0.103 / -0.085 |
| P1, score check | +0.474 / +0.476 / +0.448 | +0.007 / +0.008 / +0.005 | +0.018 / +0.019 / +0.012 |
| P2, score check and protections | +0.361 / +0.364 / +0.347 | +0.004 / +0.004 / +0.003 | +0.011 / +0.011 / +0.008 |
| P3, 25 swaps and protections | +0.604 / +0.612 / +0.587 | +0.104 / +0.105 / +0.079 | +0.118 / +0.120 / +0.094 |
| **P4, 25 swaps** | **+0.638 / +0.644 / +0.619** | +0.100 / +0.101 / +0.075 | +0.117 / +0.120 / +0.092 |
| P4 as ported | +0.638 / +0.644 / +0.617 | +0.093 / +0.093 / +0.064 | +0.111 / +0.113 / +0.082 |

| part of the rule | P1 | P2 | P3 | P4 | as ported |
|---|---|---|---|---|---|
| keeps 95% of P0's gain on drafters' decks | yes | **no** | yes | yes | yes |
| costs the app's decks at most 0.05 | yes | yes | yes | yes | yes |

P4 wins over P1 because it gains far more than the 0.02 needed to pick a more
complex variant. P3 gains less than P4.

## What the parts do

- **The score check alone fixes the harm.** Most swaps on the app's decks came
  from the color pair's win rate disagreeing with the overall one, which the
  deck score reads. With the check, the first suggestion changes 1.7% of the
  time instead of 41%.
- **The wider search brings the gain.**
- **The protections cost more than they save** on drafters' decks. On the app's
  decks they make almost no difference.
- Drafters' decks with three or more colors gain most: +0.74 on C with P4,
  against +0.50 with the current button.

## The port differs in one way

The deck score's average leaves out cards without a win rate, so trading a weak
spell for an unrated one looks like an upgrade. P4 did that in 2.7% of decks
(20% in DSK). The port never brings in an unrated card. Because that changes
the measured variant, the ported button was run on every pool and graded
itself ([reports/port.md](reports/port.md)). It makes the same swap as P4 in
every other deck, and passes the rule.

## Limits

- The judges rate decks; no games were played with the swapped ones. C, C+ and
  D also read the deck score, so part of the gain is the score agreeing with
  itself on the other rating half.
- Only the first press is measured.
