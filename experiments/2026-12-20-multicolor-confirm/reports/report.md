# bestC+ against the top-rated deck on fresh pools

## Checks

- TDM: 10000 pools read, 0 left out
- SNC: 40000 pools read, 0 left out

## Rule, bestC+ − top, all pools

Win-rate points (SE). Castability and color screw are on turn 3, where the decks differ, with 95% bounds.

| set | C | C+ | D | castability | color screw | passes |
|---|---|---|---|---|---|---|
| TDM | +0.394 (0.012) | +0.549 (0.012) | +0.229 (0.014) | -0.25 (-0.66 to +0.16) | +0.62 (+0.43 to +0.82) | **yes** |
| SNC | +0.334 (0.005) | +0.439 (0.005) | +0.267 (0.006) | -0.22 (-0.40 to -0.03) | +1.78 (+1.67 to +1.89) | **yes** |

**Verdict: confirmed; next, the judges disagreement against real results.**

## Every selector (no part in the verdict)

**All pools**

| set | selector | pools | top changes | C | C+ | D | deck score |
|---|---|---|---|---|---|---|---|
| TDM | bestC+ | 10000 | 35.6% | +0.394 (0.012) | +0.549 (0.012) | +0.229 (0.014) | -0.523 (0.012) |
| TDM | bestC | 10000 | 34.1% | +0.486 (0.011) | +0.454 (0.012) | +0.296 (0.013) | -0.464 (0.011) |
| TDM | bestC+/shown | 10000 | 35.0% | +0.388 (0.011) | +0.539 (0.012) | +0.230 (0.014) | -0.514 (0.012) |
| SNC | bestC+ | 40000 | 33.3% | +0.334 (0.005) | +0.439 (0.005) | +0.267 (0.006) | -0.381 (0.004) |
| SNC | bestC | 40000 | 32.4% | +0.415 (0.005) | +0.359 (0.005) | +0.365 (0.006) | -0.361 (0.004) |
| SNC | bestC+/shown | 40000 | 27.7% | +0.305 (0.005) | +0.384 (0.005) | +0.269 (0.006) | -0.306 (0.004) |

**Pools of 42+ cards**

| set | selector | pools | top changes | C | C+ | D | deck score |
|---|---|---|---|---|---|---|---|
| TDM | bestC+ | 5949 | 34.7% | +0.357 (0.014) | +0.514 (0.015) | +0.215 (0.018) | -0.498 (0.015) |
| TDM | bestC | 5949 | 33.1% | +0.449 (0.014) | +0.415 (0.015) | +0.276 (0.017) | -0.448 (0.014) |
| TDM | bestC+/shown | 5949 | 34.2% | +0.349 (0.014) | +0.502 (0.015) | +0.214 (0.018) | -0.490 (0.015) |
| SNC | bestC+ | 39911 | 33.3% | +0.333 (0.005) | +0.438 (0.005) | +0.267 (0.006) | -0.380 (0.004) |
| SNC | bestC | 39911 | 32.4% | +0.415 (0.005) | +0.359 (0.005) | +0.364 (0.006) | -0.361 (0.004) |
| SNC | bestC+/shown | 39911 | 27.7% | +0.304 (0.005) | +0.384 (0.005) | +0.269 (0.006) | -0.306 (0.004) |

## Where the decks differ, bestC+

**TDM** (3559 pools)

| switch | share | C | C+ | D | deck score | color screw |
|---|---|---|---|---|---|---|
| same colors | 2% | +0.23 (0.11) | +0.77 (0.11) | +0.10 (0.20) | -0.81 (0.15) | -2.51 (0.62) |
| splash added | 29% | +1.03 (0.05) | +1.41 (0.05) | +0.37 (0.06) | -1.99 (0.04) | +0.71 (0.05) |
| main color added | 15% | +1.69 (0.07) | +1.80 (0.07) | +0.68 (0.10) | -2.12 (0.07) | +4.41 (0.19) |
| color dropped or changed | 55% | +1.02 (0.04) | +1.57 (0.03) | +0.80 (0.05) | -1.05 (0.04) | -0.33 (0.16) |
| same land count | 81% | +1.08 (0.03) | +1.49 (0.03) | +0.70 (0.04) | -1.42 (0.03) | +0.52 (0.11) |
| more lands | 5% | +0.84 (0.12) | +1.30 (0.09) | +0.60 (0.18) | -0.36 (0.14) | -4.94 (0.43) |
| fewer lands | 14% | +1.35 (0.08) | +1.94 (0.08) | +0.36 (0.09) | -2.16 (0.07) | +3.24 (0.21) |

Facts: n_colors +0.46, duals +0.98, fixing_spells +0.16, src_short +0.40, cheap_double -0.00, off2_pips +0.63, q_mean +0.04, lands -0.16

Simulator, points: cast_t2 -0.67, cast_t3 -0.25, cast_t4 -1.09, color_screw_t3 +0.62, screw_t3 +0.28, flood_t5 -0.99, mulligans +0.23, curve_out -0.37 (0 decks not simulated)

**SNC** (13325 pools)

| switch | share | C | C+ | D | deck score | color screw |
|---|---|---|---|---|---|---|
| same colors | 5% | +0.42 (0.04) | +1.09 (0.04) | +0.02 (0.08) | -0.76 (0.05) | -2.43 (0.24) |
| splash added | 35% | +0.60 (0.01) | +0.87 (0.01) | +0.22 (0.02) | -1.25 (0.01) | +3.07 (0.04) |
| main color added | 25% | +2.02 (0.03) | +1.73 (0.02) | +1.95 (0.04) | -1.38 (0.02) | +7.07 (0.09) |
| color dropped or changed | 35% | +0.77 (0.02) | +1.50 (0.02) | +0.70 (0.03) | -0.92 (0.02) | -2.58 (0.11) |
| same land count | 84% | +1.00 (0.01) | +1.29 (0.01) | +0.80 (0.02) | -1.12 (0.01) | +1.85 (0.06) |
| more lands | 4% | +0.38 (0.06) | +1.26 (0.05) | +0.03 (0.10) | -0.68 (0.07) | -5.18 (0.28) |
| fewer lands | 12% | +1.25 (0.04) | +1.57 (0.03) | +1.06 (0.05) | -1.46 (0.03) | +3.64 (0.12) |

Facts: n_colors +0.45, duals +0.50, fixing_spells +0.23, src_short +0.86, cheap_double -0.04, off2_pips +0.43, q_mean +0.03, lands -0.08

Simulator, points: cast_t2 -0.26, cast_t3 -0.22, cast_t4 -1.00, color_screw_t3 +1.78, screw_t3 +0.16, flood_t5 -0.50, mulligans +0.14, curve_out -0.66 (0 decks not simulated)

