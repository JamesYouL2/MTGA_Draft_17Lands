# Results: what ranking could still gain in multicolor sets (2026-12-19)

**Registered verdict: a targeted multicolor experiment goes forward, with
bestC+.** It passes every part of the rule in TDM and in SNC. The next step is
a registration on fresh pools, not a port.

The first reading said no. SNC then failed only on castability, which
Amendment 1 had made provisional because the app's mana simulator misread
lands. Amendment 2 registered a rerun of that part on the fixed simulator, with
the same decks and limits, and SNC passes there for bestC+. Full tables:
`reports/residual-fixed-sim.md` (decides), `reports/residual.md` (first reading).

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
| turn-3 castability (limit −2) | −1.04 | −0.18 | −1.58 | −0.01 |
| turn-3 color screw (limit +2) | +1.00 | +0.47 | **+3.16** | +1.77 |
| passes | yes | **yes** | no | **yes** |

What each simulator fix did in SNC (SEs 0.11 to 0.21):

| | castability, bestC | castability, bestC+ | color screw, bestC | color screw, bestC+ |
|---|---|---|---|---|
| 4.36's simulator | −2.48 | −0.19 | +4.37 | +2.22 |
| land colors read correctly | −1.21 | +0.29 | +3.16 | +1.77 |
| and tapped lands counted (decides) | −1.58 | −0.01 | +3.16 | +1.77 |

The fix that mattered is the family lands, which the old simulator gave no
colored mana. The win-rate readings came out identical, as they should.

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

## How strong this is

- **The pass is narrow.** Color screw in SNC is 0.23 under the limit (about 2
  SEs), and it was 0.22 over before the fix. The simulator's faults were
  written down before the first reading, and the fixes were checked against
  rules text and a brute-force search, not against this result.
- **bestC+ picks with the judge C+**, so its own C+ gain is flattered. C and D,
  which it doesn't pick with, give +0.35 to +0.39 and +0.25 to +0.28.
- **The deck score judge disagrees** by −0.39 in SNC and −0.53 in TDM. The rule
  leaves it out because it leans toward the app's picks, but nothing here shows
  which side is right.
- TDM and SNC were named because they had the largest gaps, so fresh pools
  should read somewhat lower.

## Next

Register a fresh-pool experiment for TDM and SNC, with bestC+ against the
top-rated deck. By the plan's order this comes after off-color, the mana
experiment (E3) and Auto-Optimize (E4).
