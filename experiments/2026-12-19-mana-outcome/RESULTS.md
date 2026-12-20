# Do better lands win more? Results

**Verdict: fail, undecided. The app keeps its current land allocator.** The
protected land search reads **+0.165 points** of game win rate (SE 0.067, 95%
+0.033 to +0.297). The bar was 0.2. The gain is probably above zero, but the
run can't say whether it reaches the bar.

Run 50570364075, 2026-12-20: 315,267 drafters' decks with three or more colors,
1.38 million games, 19 sets. Tables: [reports/report.md](reports/report.md).
Every check passed; 746 decks shared with the power run have identical lands.
One of the 88 shards failed installing packages and was rerun on the same decks.

## Why not to chase it with more decks

- **The gain may be partly the players.** Drafters whose lands are better by
  what the search adds have an overall win rate 0.434 points higher, more than
  twice the gain. Holding the player's win rate, games and rank fixed takes the
  gain from +0.503 to +0.165. What those buckets miss would lean the same way.
  The protocol would have called even a pass weak.
- **A bigger run would rarely pass.** With all 1.25 million decks the SE is
  about 0.034. If the true gain is the 0.165 read here, that run passes about
  15% of the time. More decks don't remove the leaning above.

## What else it shows (no part in the verdict)

- **Any shortfall costs a little, and a large one more:** −0.21 points at 0 to
  1, −0.21 at 1 to 3, −0.41 (SE 0.19) at 3 and more.
- **On turn-3 castability** the gain is +0.051 (0.036).
- **The sets disagree by more than chance** (p about 0.00002). OTJ, DMU and
  LTR, which carry nearly half the weight, read about zero; SNC, TDM, DFT, DSK,
  FDN and FRA read +0.9 to +1.8. The SE above treats the sets as one
  population, so it is too small for a set not seen here. This was noticed
  after the result. Picking the sets where it works would need its own
  registration on other decks.

## What follows

- No port. An undecided result isn't rerun on more decks without a new
  registration, and none is proposed.
- The two simulator fixes stand on their own: they correct the castability
  stats the app shows.
