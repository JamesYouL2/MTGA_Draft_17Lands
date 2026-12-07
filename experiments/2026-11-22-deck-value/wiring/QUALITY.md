# Does filler quality explain deck value's weak color discipline? (registered 2026-12-06, before running)

## Why

FILLERS.md found that colorless fillers inflate off-color cards' deck value only
slightly (+0.033 SD). Its exploratory note pointed elsewhere: fillers are rated
at the set's mean GIH WR, so deck value assumes the rest of the deck arrives at
average quality for free. A below-average on-color playable then has negative
value (it can only displace a better filler), and in early pack 2 a strong
off-color card is worth about as much as an average on-color card. Real decks
fill their last slots with cards below the mean, so on-color depth should be
worth something that deck value does not credit. This could be what the
off-color rules supply (ABLATE.md: removing them costs 0.38 points).

## Check (no advisor change)

quality_check.py, on CI, all 19 sets, fresh salt `fillerq1`, 120 drafts per
set, drafters' real pools, every pick in packs 2-3 where the advisor has a
two-color lane (FILLERS.md's setup and off-color test). Each distinct non-basic
pack card's deck value is computed with the shipped filler count and three
filler ratings, all colorless 3-mana creatures as shipped:

- `mean`: the set's mean GIH WR (shipped);
- `m05`: mean - 0.5 SD;
- `m10`: mean - 1.0 SD

(mean and SD from `metrics.get_metrics("All Decks", "gihwr")`). Values are
z-scored over the pack's distinct cards, as the wiring uses them.

## Reading

Primary, for each of `m05` and `m10`: the mean over off-color cards of
z(mean) - z(level), sets weighted equally, draft-bootstrap 95% interval
(positive = lower fillers lower off-color cards relative to the pack).

- **Supported:** at either level the gap is at least 0.20 SD with its interval
  above 0, and at that level the pairwise check moves the right way: over
  pairs in the same pack of a strong off-color card (GIH WR at or above the
  75th percentile of the set's off-color card rows) and a weak on-color card
  (at or below the 25th percentile of its on-color rows), the share where the
  off-color card has the higher value is lower than with `mean`.
- **Not supported:** both gaps under 0.10 SD.
- **Otherwise:** mixed.

Secondary, no rule: per level, share of packs where an off-color card has the
top value; share of on-color cards with value above 0.05; mean value of on- and
off-color cards; per set and per pick band.

If supported, the level with the larger gap goes to a CI head run: the wiring
with those fillers, with and without the off-color rules, judged as ABLATE.md.
