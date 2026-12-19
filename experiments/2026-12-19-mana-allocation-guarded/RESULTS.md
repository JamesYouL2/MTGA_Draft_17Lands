# The land search with expensive spells protected: results

**Verdict: M3 passes all three parts of the rule, so it goes on to an outcome
check on human decks. It is not a port.** It keeps about three quarters of the
unprotected search's gain on early turns, and expensive spells get easier to
pay for instead of harder.

Run locally on 2026-12-19 on 8,200 decks E3 didn't use: 4,400 with three or
more colors (13 sets) and 3,800 with two (19 sets). Full tables:
[reports/guarded.md](reports/guarded.md).

## Against the current allocator, in points (SE)

Decks with three or more colors, equal weight per set:

| reading | now | M3, protected | M2, unprotected |
|---|---|---|---|
| castable on turn 2 | 64.0 | +1.73 (0.05) | +2.25 (0.05) |
| **castable on turn 3** | 56.1 | **+1.05 (0.04)** | +1.38 (0.04) |
| castable on turn 4 | 39.1 | +0.53 (0.03) | +0.67 (0.03) |
| curve-out | 13.2 | +0.65 (0.02) | +0.84 (0.02) |
| color screw on turn 3 (lower is better) | 8.7 | -0.88 (0.03) | -1.19 (0.04) |
| payable share, all spells | 78.5 | +1.76 (0.03) | +2.14 (0.04) |
| payable share, removal | 76.4 | +1.96 (0.06) | +2.37 (0.07) |
| **payable share, mana value 5+** | 53.1 | **+1.37 (0.04)** | **-0.29 (0.07)** |

| part of the rule | M3 | M2 |
|---|---|---|
| turn-3 castability at least +0.5, 3 SEs | yes | yes |
| no other reading worse by more than 0.25 | yes | **no** |
| two-color turn-3 castability at most 0.1 lower | yes (+0.21) | yes (+0.26) |

- Every reading improves in every one of the 13 sets.
- M2 fails again, on new decks, for the same reason as in E3.
- A second script recomputed the averages from the saved decks and matches.

## What it changes (looked at afterwards)

- It changes the lands of 82% of decks with three or more colors, 1.8 lands a
  deck on average, and 48% of two-color decks, 0.7 a deck.
- No deck loses more than a point on 5+ spells. With M2, 34% of the decks with
  three or more colors do.
- 7% of the decks with three or more colors lose more than a point of turn-3
  castability; 39% gain more than a point.
- It drops 0.2 nonbasics a deck on average, as M2 did.

## Limits

- The same simulator drives the search and the judging, and the search is told
  not to lower the 5+ share, so that reading holding up is partly by design.
  It was read on separate hands.
- The gain is castability. Nothing here says how many games it wins.
- Some dropped nonbasics may have been kept for an ability the simulator
  doesn't see.

## Next

The outcome check: whether human decks whose lands are closer to M3's choice
win more, with the spells held fixed. It needs its own registration.
