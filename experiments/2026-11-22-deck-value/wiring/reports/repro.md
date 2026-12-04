# Deck value wiring on 4.35 (REPRO.md)

19 sets. Process hours: gihwr-only 0.8, main 0.9, wiring 151.3

## wiring minus main

Drafts simulated by both: 9464; with a judge grade for both: 9433 (the rest fell back to the quick build).

| reading | win-rate points (SE) |
|---|---|
| **primary: judged on half B, 19 sets** | **+0.803 (0.018), +44.9 SE** |
| judged on half B, 16 non-tuning sets | +0.830 (0.019), +43.1 SE |
| judged on half A (the advisor's own ratings), same drafts | +0.798 (0.017), +47.5 SE |
| judged on half A, all drafts | +0.793 (0.017), +47.2 SE |

Share of the half-A gain that survives on half B: 101%.

| deck score, points | half A | half B |
|---|---|---|
| score difference | +0.666 (0.014), +47.9 SE | +0.668 (0.015), +45.2 SE |
| card quality term | +0.710 (0.014), +51.2 SE | +0.711 (0.015), +48.5 SE |

| regret measure (positive is worse) | change (SE), z |
|---|---|
| **rank regret (guard)** | -0.0114 (0.0092), -1.2 |
| missed top | -0.0181 (0.0128), -1.4 |
| SD regret (the old guard's measure) | +0.0151 (0.0129), +1.2 |

7363 complete events, 284413 picks.

| deck fact | head minus main (SE) |
|---|---|
| colors | +0.019 (0.002) |
| splash | +0.059 (0.007) |
| spells | -0.008 (0.002) |
| creatures | -0.055 (0.025) |
| removal | +0.088 (0.023) |
| cheap | -0.068 (0.023) |
| mana_value | +0.013 (0.003) |
| pool_quality | -0.003 (0.001) |
| pool_on_color | +0.551 (0.035) |
| pool_spells | +0.867 (0.014) |

## gihwr-only minus main

Drafts simulated by both: 9464; with a judge grade for both: 9433 (the rest fell back to the quick build).

| reading | win-rate points (SE) |
|---|---|
| **primary: judged on half B, 19 sets** | **-0.801 (0.025), -31.8 SE** |
| judged on half B, 16 non-tuning sets | -0.736 (0.026), -28.0 SE |
| judged on half A (the advisor's own ratings), same drafts | -0.798 (0.024), -32.9 SE |
| judged on half A, all drafts | -0.794 (0.024), -32.8 SE |

Share of the half-A gain that survives on half B: 100%.

| deck score, points | half A | half B |
|---|---|---|
| score difference | -0.658 (0.020), -33.1 SE | -0.658 (0.021), -32.0 SE |
| card quality term | +1.067 (0.026), +40.7 SE | +1.067 (0.027), +39.5 SE |

| regret measure (positive is worse) | change (SE), z |
|---|---|
| **rank regret (guard)** | +0.0489 (0.0217), +2.3 |
| missed top | +0.0604 (0.0226), +2.7 |
| SD regret (the old guard's measure) | +0.1074 (0.0233), +4.6 |

7363 complete events, 284413 picks.

| deck fact | head minus main (SE) |
|---|---|
| colors | +0.822 (0.012) |
| splash | +3.131 (0.047) |
| spells | -0.310 (0.006) |
| creatures | +0.013 (0.028) |
| removal | -0.088 (0.026) |
| cheap | -0.383 (0.025) |
| mana_value | +0.034 (0.003) |
| pool_quality | +0.217 (0.001) |
| pool_on_color | -2.408 (0.076) |
| pool_spells | +0.751 (0.016) |

## Decision

Primary +0.803 (0.018), +44.9 SE; rank regret -0.0114 (0.0092), -1.2 SE.

**Registered reading: confirmed.**

Power check: gihwr-only reads +2.3 SEs worse on rank regret.

### wiring per set (win-rate points)

| set | half B | half A | drafts |
|---|---|---|---|
| BLB | +0.648 | +0.672 | 493 |
| DFT | +0.740 | +0.749 | 495 |
| DMU | +0.824 | +0.745 | 494 |
| DSK | +0.514 | +0.470 | 494 |
| EOE | +0.577 | +0.486 | 500 |
| FDN | +0.581 | +0.664 | 495 |
| FIN | +0.832 | +0.845 | 500 |
| FRA | +0.853 | +0.844 | 500 |
| HOB | +0.716 | +0.556 | 500 |
| KTK | +0.926 | +1.316 | 496 |
| LTR | +0.615 | +0.539 | 494 |
| MSH | +0.747 | +0.851 | 499 |
| NEO | +0.669 | +0.651 | 496 |
| OTJ | +0.807 | +0.848 | 496 |
| SNC | +1.160 | +1.095 | 481 |
| SOS | +0.737 | +0.674 | 500 |
| TDM | +1.669 | +1.535 | 500 |
| TLA | +0.736 | +0.766 | 500 |
| TMT | +0.905 | +0.856 | 500 |

### Time (no rule)

Seconds per advisor call, whole process on a CI runner: main 0.004, wiring 0.717; added 0.712.

## Reproduction of run 46734820138

| head | same | graded in both |
|---|---:|---:|
| main | 9464 | 9464 |
| wiring | 9464 | 9464 |
| gihwr-only | 9464 | 9464 |

Verdict: reproduces
