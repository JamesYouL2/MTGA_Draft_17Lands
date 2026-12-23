# Should one Auto-Optimize press make several swaps? Results

**Verdict: port "until no swap".** Both candidates pass both parts of the rule.
Until no swap gains 0.15 points more than three presses on drafters' decks,
over the 0.02 margin the protocol asks for.

Run 50727436933: 17 sets, 5,000 pools each, both kinds of deck, on 4.37. Every
check passed. Tables: [reports/](reports/).

## Against one press, win-rate points (SE), mean of sets

| deck | arm | C | C+ | D | deck score (not in the rule) | swaps a deck |
|---|---|---|---|---|---|---|
| drafters' | three presses | +0.517 (0.002) | +0.524 (0.002) | +0.433 (0.003) | +0.823 | 2.66 |
| drafters' | **until no swap** | +0.668 (0.003) | +0.682 (0.003) | +0.523 (0.004) | +1.103 | 3.68 |
| first suggestion | three presses | +0.028 (0.001) | +0.029 (0.001) | +0.004 (0.001) | +0.037 | 0.92 |
| first suggestion | **until no swap** | +0.029 (0.001) | +0.030 (0.001) | +0.004 (0.001) | +0.038 | 0.93 |

One press itself gains 0.70 (C, C+) on drafters' decks and 0.10 on the first
suggestion, so swapping until none helps roughly doubles what the button does
for a drafter's deck. Every set gains on C, C+ and D for drafters' decks. No
deck reached the cap of 40.

## Casting (descriptive), percentage points against one press

From `cast_report.py`, because the kit's report leaves casting out.

| deck | arm | turn 2 | turn 3 | turn 4 | color screw |
|---|---|---|---|---|---|
| drafters' | three presses | -0.05 | -1.19 | -0.35 | +0.04 |
| drafters' | until no swap | -0.20 | -1.69 | -0.60 | +0.06 |
| first suggestion | until no swap | -0.08 | -0.10 | -0.08 | +0.04 |

The swaps cost drafters' decks some turn-3 casting. The rule doesn't count it,
and the judges still rate the decks higher.

## Limits

- These are the judges' estimates, not game results. The deck score chose the
  swaps, and C, C+ and D all read it, so part of the gain is the score agreeing
  with itself on the other rating half.
- On the first suggestion, D reads slightly below zero in six sets (SNC -0.025
  is the lowest). D has no part in that rule.
- More swaps mean more of the drafter's own choices undone: 51% of drafters'
  decks change four or more cards. The note names each swap.

## The port

Branch `feat/auto-optimize-repeat`, off main after #308 and #310. One press of
the port gave the same deck as this run's "until no swap" arm in 900 of 900
checks (DMU, SNC, TDM; 150 pools each, both kinds of deck), and a second press
found nothing to swap in any of them.
