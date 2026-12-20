# Does bestC+ beat the top-rated deck on fresh TDM and SNC pools? Results

**Registered verdict: confirmed.** bestC+ passes every part of the rule in TDM
and in SNC. That is not a port: the deck score judge still says the opposite,
and the next step is to check that disagreement against real game results.

Run 50665116134, 2026-12-20: 10,000 TDM and 40,000 SNC pools, none used before,
none left out. Every check passed, and 200 of 2A's pools a set rebuilt to the
same decks and grades. Full tables: [reports/report.md](reports/report.md).

## The rule

bestC+ − top, win-rate points (SE). Castability and color screw are on turn 3,
where the decks differ, with 95% bounds.

| | needed | TDM | SNC |
|---|---|---|---|
| C | at least +0.25, 3 SEs | +0.394 (0.012) | +0.334 (0.005) |
| C+ | at least +0.25, 3 SEs | +0.549 (0.012) | +0.439 (0.005) |
| D | at least +0.10, 3 SEs | +0.229 (0.014) | +0.267 (0.006) |
| castability | lower bound above −2 | −0.25 (−0.66 to +0.16) | −0.22 (−0.40 to −0.03) |
| color screw | upper bound below +2 | +0.62 (+0.43 to +0.82) | +1.78 (+1.67 to +1.89) |

The first experiment read nearly the same: C +0.390 and +0.350, D +0.245 and
+0.279, color screw +0.47 and +1.77 (TDM and SNC). Picking the two sets for their
large gaps had flattered them little.

## The disagreement

| per pool | C | D | deck score judge |
|---|---|---|---|
| TDM | +0.394 | +0.229 | −0.523 (0.012) |
| SNC | +0.334 | +0.267 | −0.381 (0.004) |

- **It is not one kind of switch.** The deck score judge is negative, and C
  positive, for every kind of switch in both sets.
- **It is widest when colors are added.** Those are 44% of TDM's switches and
  60% of SNC's:

| switch | set | share | C | D | deck score judge | color screw |
|---|---|---|---|---|---|---|
| splash added | TDM | 29% | +1.03 | +0.37 | −1.99 | +0.71 |
| splash added | SNC | 35% | +0.60 | +0.22 | −1.25 | +3.07 |
| main color added | TDM | 15% | +1.69 | +0.68 | −2.12 | +4.41 |
| main color added | SNC | 25% | +2.02 | +1.95 | −1.38 | +7.07 |

- **The color screw average hides two groups.** In SNC, adding a main color costs
  7.07 points and adding a splash 3.07, while dropping or changing a color gains
  2.58. The rule was on the average, so this doesn't change the verdict. It was
  noticed after the result.

## How strong this is

- It shows that C, C+ and D rate these decks higher on pools they haven't seen.
  It doesn't show that the decks win more.
- C, C+ and D share facts and training, so their agreement is worth less than
  three votes. The deck score judge leans toward the app's own picks, so its
  disagreement isn't neutral either.
- The other selectors also read positive on C, C+ and D and negative on the deck
  score judge: bestC, and bestC+ limited to the decks the app shows.

## Next

Register a check of the disagreement on drafters' own decks and their results in
TDM and SNC, outside the judges' training: where C and the deck score judge
disagree about a deck, mostly over added colors, which one predicts its wins?
Its size has to be worked out first. Drafters who play more colors may also be
different players, as the mana outcome check found with lands.
