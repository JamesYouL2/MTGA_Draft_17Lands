# Results: what ranking could still gain in multicolor sets (2026-12-19)

**Registered verdict: no targeted multicolor ranking work for now.** TDM passes
the rule and SNC fails it. SNC fails only on the castability part, which
Amendment 1 made provisional, so the SNC half is open until the mana simulator
is fixed. Full tables: `reports/residual.md`.

## Against the top-rated deck, all pools

Selector − top, win-rate points. Standard errors are 0.009 to 0.014 in the two
sets and 0.002 to 0.003 on the 17 headline sets.

| | selector | C | C+ | D | deck score judge |
|---|---|---|---|---|---|
| headline sets | bestC | +0.229 | +0.202 | +0.165 | −0.195 |
| headline sets | bestC+ | +0.106 | +0.307 | +0.064 | −0.292 |
| TDM | bestC | +0.488 | +0.457 | +0.318 | −0.469 |
| TDM | bestC+ | +0.390 | +0.550 | +0.245 | −0.528 |
| SNC | bestC | +0.432 | +0.366 | +0.373 | −0.363 |
| SNC | bestC+ | +0.350 | +0.445 | +0.279 | −0.387 |

- Pools of 42+ cards read nearly the same (bestC on C: TDM +0.465, SNC +0.431).
- Removing the promotion takes away more than half of the old gap. Against the
  first deck, bestC+ on C was +1.05 in TDM and +0.85 in SNC; against the top
  deck it is +0.39 and +0.35.
- The gap isn't only in these two sets. bestC is also above +0.25 on C and C+
  in OTJ and MSH.
- The deck score judge is negative for both selectors in every set. It leans
  toward the app's own picks, as C, C+ and D lean toward the selectors.

## The rule

| part | TDM bestC | TDM bestC+ | SNC bestC | SNC bestC+ |
|---|---|---|---|---|
| +0.25 on C and C+, 3 SEs | yes | yes | yes | yes |
| D positive, 2 SEs | yes | yes | yes | yes |
| turn-3 castability (limit −2) | −0.90 | +0.14 | **−2.48** | −0.19 |
| turn-3 color screw (limit +2) | +1.11 | +0.50 | **+4.37** | **+2.22** |
| passes | yes | yes | no | no |

The simulator gives basic-fetching lands no colored mana and ignores "enters
tapped". The first makes SNC decks that use the family lands look worse than
they are; the second makes tapped duals look better. The net direction for
SNC isn't known. bestC+ misses by 0.22 points of color screw, which either
fault could decide. bestC misses by more.

## What the switches are

Mostly color changes, not land counts. 81% of TDM's switches and 84 to 86% of
SNC's keep the number of lands.

| share of switches | TDM bestC | TDM bestC+ | SNC bestC | SNC bestC+ |
|---|---|---|---|---|
| same colors | 2% | 3% | 4% | 5% |
| splash added | 29% | 29% | 30% | 34% |
| main color added | 16% | 13% | 33% | 24% |
| color dropped or changed | 53% | 55% | 33% | 37% |

The chosen decks have more colors (+0.4 to +0.8) and more duals (+0.5 to +0.9),
with about the same card quality (+0.03 to +0.09).

## Next

1. Fix the simulator (tapped lands, basic-fetching lands) in its own PR.
2. Rerun only the castability part, on the same decks with the same limits.
   Nothing else in the rule changes.
3. If SNC then passes, register a fresh-pool experiment. If not, close this.
