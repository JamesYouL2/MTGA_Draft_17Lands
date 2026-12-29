# SNC's three-color fetch lands (registered 2026-12-29, before any draft)

The user asked for the gap in #340 to be closed. A land that fetches one of three named basics now counts 0.70 points in a deck
of two of those colors (0.50 beyond the bar). Its measured worth, sets of four lands: 0.79 in half 1 of SNC's games, 0.75 in half 2.
Only SNC's five lands change, in no other set of the 19 and for no other colors.

- **Heads:** base (main, 12fe15e, no land value), pr (#340 at 6743c02), fetch (pr plus this change).
- **Drafts:** SNC's 500 of the standout run, the same for all three. Drafted on one half, graded on the other.
- **Measures:** as in [the regrade](PROTOCOL.md): spells and lands by the luck of the draw, then facts and names.

**Rule.** The change goes into the PR if fetch less pr gains on spells plus lands with a 95% interval above 0, and neither facts nor
names has its upper bound under -0.15. Otherwise the PR stays as it is.

**Known:** the review fix, which took these lands' bonus away in decks of one of their colors, read -0.07 (0.06) on the main measure.
**Limits:** one set. The lands' worth was found in the same set, but in each half separately, and each half grades the other's drafts.
