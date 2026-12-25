# The three deck builder changes together: results (2026-12-25)

**Verdict: all three are ported, one small PR each.** Run 51826859176, 19 sets, all checks
passed. Tables: [reports/verdict.md](reports/verdict.md).

Points of game win rate, each change on top of the last (SE):

| change | pools, C | pools, C+ | drafts, C | drafts, C+ | first decks changed, pools; drafts |
|---|---|---|---|---|---|
| splash cards compete on rating | +0.053 (0.009) | +0.045 (0.009) | +0.007 (0.002) | +0.006 (0.002) | 3.4%; 0.6% |
| no +5 for fixers in soup | +0.032 (0.016) | +0.025 (0.015) | +0.010 (0.005) | +0.008 (0.005) | 9.8%; 9.2% |
| four rare splash limits gone | -0.004 (0.004) | -0.001 (0.004) | -0.005 (0.002) | -0.004 (0.002) | 1.3%; 0.5% |
| all three | +0.081 (0.026) | +0.069 (0.025) | +0.012 (0.005) | +0.010 (0.006) | 12.8%; 9.9% |

## Reading

- **On the advisor's own drafts the gains are small:** about +0.01. It drafts pools that
  seldom need a splash. The pool numbers are drafters' own pools.
- **soup** again came close to the color screw limit on pools: +1.86 points in the decks it
  changes, against 2. In drafts there was no increase (-0.07).
- **rare** is a simplification, not a gain. It reads very slightly worse in drafts, by 2 to 3
  SEs, but far inside the 0.05 margin set for removals.
- KTK and SNC, the three-color sets, give most of the gain on pools (+0.46 and +0.30 for all
  three on C).

## Ports

Branches `feat/splash-by-rating`, `simplify/no-soup-fixer-bonus` and
`simplify/rare-splash-limits`, each on top of the last. On 540 pools from nine sets their
splash and soup builds and every deck Suggest Deck shows are the measured arms' decks. The
list has 5.8 decks on average with all three, 5.7 before. Sealed Studio uses the same splash
build and wasn't measured.
