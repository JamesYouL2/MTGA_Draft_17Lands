# Same-pool decks: smoke run

**Smoke run: the protocol's rules are not applied, and no number here is a result.**

## K0, hard failures

Passed: every set, every required deck, builder decks of 40 cards, every judge read every deck, every deck from its pool, at most 5% of a set's pools left out.

## K1, pools

| set | drafts outside Phase 1 | main pools | in training | left out | pool size min/med/max | human not 40 | s |
|---|---|---|---|---|---|---|---|
| DSK | 117372 | 100 | False | 0 | 38/41/42 | 10 | 13 |
| FDN | 80148 | 100 | False | 0 | 38/41/42 | 9 | 10 |
| TMT | 0 | 100 | True | 0 | 39/41/42 | 7 | 6 |

Left out, by reason: none

## K2, determinism (seed 0 vs seed 1)

- DSK: 200 of 200 pools identical
- FDN: 200 of 200 pools identical
- TMT: 100 of 100 pools identical

## K3, colors

- Human decks whose registered colors match the color rule: 78.0%
- First decks whose builder colors match the color rule: 100.0%

## K4, pools in training

R1 (first - human) on 2 sets, kept-out vs in-training pools: within 2 SEs on every judge.

- deck score: kept out +1.363 (0.175) +7.8, in training +1.374 (0.232) +5.9
- C: kept out +0.955 (0.118) +8.1, in training +1.026 (0.137) +7.5
- C+: kept out +1.257 (0.134) +9.4, in training +1.294 (0.149) +8.7
- D: kept out +0.788 (0.142) +5.6, in training +0.897 (0.140) +6.4

## K5, typical decks

| deck | atypical | extrapolated | facts most often outside |
|---|---|---|---|
| human | 8.3% |  | q_bottom3 (5), score (5), q_mean (5), q_min (4), src_small (4) |
| first | 23.7% |  | src_large (23), score (18), creatures (13), q_min (13), cmc_mean (12) |
| top | 25.3% | yes | src_large (24), score (18), creatures (13), q_min (13), cmc_mean (12) |
| safe | 23.7% |  | src_large (23), score (18), creatures (13), q_min (13), cmc_mean (12) |
| splash | 35.9% | yes | src_large (47), lands (47), score (38), src_small (35), src_short (28) |
| soup | 58.1% | yes | src_short (91), n_colors (66), off2_pips (51), off2_spells (37), src_large (35) |
| first+P | 22.0% |  | src_large (23), score (17), cmc_mean (12), creatures (11), noncreature (10) |
| human+P | 11.7% |  | q_bottom3 (12), q_mean (10), q_min (9), creatures (6), score (6) |
| bestC | 25.3% | yes | src_large (17), q_bottom3 (15), cmc_mean (14), q_min (14), creatures (11) |
| bestC+ | 28.3% | yes | src_large (33), src_small (20), cmc_mean (13), q_bottom3 (12), q_min (12) |
| bestC/shown | 25.3% | yes | src_large (16), q_bottom3 (15), cmc_mean (14), q_min (14), creatures (12) |
| bestC+/shown | 28.3% | yes | src_large (32), src_small (19), cmc_mean (13), q_bottom3 (12), q_min (12) |

## Readings (headline sets: DSK, FDN)

Head minus base, paired by pool, win-rate points (SE) z; color rule unless marked.

| reading | pools | deck score | C | C+ | D | C, C+ registered | C, C+ builder | C, C+ typical only |
|---|---|---|---|---|---|---|---|---|
| R1 first - human | 200 | +1.363 (0.175) +7.8 | +0.955 (0.118) +8.1 | +1.257 (0.134) +9.4 | +0.788 (0.142) +5.6 | +0.97 (0.12) +8.2; +1.28 (0.13) +9.5 | +0.95 (0.12) +8.1; +1.26 (0.13) +9.4 | +0.87 (0.11) +7.7; +1.18 (0.13) +8.9 |
| R2 first - top (all pools) | 200 | -0.049 (0.083) -0.6 | -0.031 (0.051) -0.6 | -0.009 (0.054) -0.2 | -0.042 (0.037) -1.1 | -0.03 (0.05) -0.6; -0.01 (0.05) -0.2 | -0.03 (0.05) -0.6; -0.01 (0.06) -0.2 | -0.03 (0.03) -1.0; -0.04 (0.04) -1.0 |
| R2 first - top (pools where it fires) | 6 | -1.617 (2.750) -0.6 | -1.050 (1.504) -0.7 | -0.300 (1.637) -0.2 | -1.399 (1.218) -1.1 | -1.05 (1.50) -0.7; -0.30 (1.64) -0.2 | -1.07 (1.53) -0.7; -0.32 (1.67) -0.2 | n/a; n/a |
| R3 safe - first | 200 | +0.000 (0.000) +0.0 | +0.000 (0.000) +0.0 | +0.000 (0.000) +0.0 | +0.000 (0.000) +0.0 | +0.00 (0.00) +0.0; +0.00 (0.00) +0.0 | +0.00 (0.00) +0.0; +0.00 (0.00) +0.0 | +0.00 (0.00) +0.0; +0.00 (0.00) +0.0 |
| R3 splash - first | 196 | -4.608 (0.512) -9.0 | -3.351 (0.288) -11.6 | -3.411 (0.278) -12.3 | -3.326 (0.263) -12.6 | -3.35 (0.29) -11.6; -3.41 (0.28) -12.3 | -3.39 (0.29) -11.7; -3.45 (0.28) -12.3 | -1.82 (0.18) -10.2; -2.28 (0.18) -12.9 |
| R3 soup - first | 165 | -2.107 (0.257) -8.2 | -2.857 (0.182) -15.7 | -3.508 (0.196) -17.9 | -2.949 (0.213) -13.9 | -2.86 (0.18) -15.7; -3.51 (0.20) -17.9 | -3.39 (0.19) -17.5; -4.03 (0.21) -19.5 | -2.46 (0.25) -9.7; -2.99 (0.29) -10.2 |
| R4 first+P - first | 200 | -0.139 (0.015) -9.4 | -0.080 (0.019) -4.3 | -0.080 (0.019) -4.2 | -0.052 (0.037) -1.4 | -0.08 (0.02) -4.3; -0.08 (0.02) -4.2 | -0.08 (0.02) -4.3; -0.08 (0.02) -4.2 | -0.09 (0.02) -3.9; -0.09 (0.02) -3.9 |
| R4 human+P - human | 200 | +0.675 (0.036) +18.8 | +0.457 (0.036) +12.8 | +0.456 (0.036) +12.7 | +0.450 (0.052) +8.6 | +0.46 (0.04) +12.7; +0.46 (0.04) +12.6 | +0.46 (0.04) +12.8; +0.46 (0.04) +12.7 | +0.44 (0.04) +11.3; +0.44 (0.04) +11.1 |
| R5 bestC - first | 200 | +0.159 (0.128) +1.2 | +0.248 (0.069) +3.6 | +0.201 (0.067) +3.0 | +0.170 (0.060) +2.9 | +0.25 (0.07) +3.6; +0.20 (0.07) +3.0 | +0.23 (0.07) +3.4; +0.18 (0.07) +2.7 | +0.13 (0.05) +2.9; +0.10 (0.05) +1.9 |
| R5 bestC+ - first | 200 | +0.032 (0.137) +0.2 | +0.130 (0.080) +1.6 | +0.270 (0.068) +4.0 | +0.112 (0.069) +1.6 | +0.13 (0.08) +1.6; +0.27 (0.07) +4.0 | +0.11 (0.08) +1.4; +0.25 (0.07) +3.8 | +0.12 (0.05) +2.6; +0.13 (0.05) +2.6 |
| R5 bestC/shown - first | 200 | +0.172 (0.128) +1.3 | +0.220 (0.064) +3.5 | +0.164 (0.062) +2.7 | +0.162 (0.055) +2.9 | +0.22 (0.06) +3.5; +0.16 (0.06) +2.7 | +0.20 (0.06) +3.1; +0.14 (0.06) +2.3 | +0.11 (0.04) +2.6; +0.07 (0.05) +1.5 |
| R5 bestC+/shown - first | 200 | +0.041 (0.137) +0.3 | +0.100 (0.076) +1.3 | +0.234 (0.063) +3.7 | +0.108 (0.064) +1.7 | +0.10 (0.08) +1.3; +0.23 (0.06) +3.7 | +0.08 (0.08) +1.0; +0.21 (0.06) +3.4 | +0.10 (0.04) +2.3; +0.11 (0.05) +2.2 |
| R6 human - bestC+ | 200 | -1.395 (0.125) -11.2 | -1.085 (0.099) -11.0 | -1.527 (0.117) -13.1 | -0.900 (0.131) -6.9 | -1.10 (0.10) -11.1; -1.55 (0.12) -13.1 | -1.07 (0.10) -10.8; -1.51 (0.12) -13.0 | -1.05 (0.10) -10.3; -1.35 (0.12) -10.8 |
| R6 human - bestC | 200 | -1.521 (0.118) -12.9 | -1.203 (0.094) -12.8 | -1.457 (0.112) -13.0 | -0.958 (0.127) -7.6 | -1.22 (0.09) -12.9; -1.48 (0.11) -13.0 | -1.19 (0.09) -12.7; -1.44 (0.11) -12.8 | -1.07 (0.10) -10.5; -1.33 (0.12) -10.9 |

Shares of headline pools:

- Power Up swaps: first: 42.5%
- Power Up swaps: human: 88.5%
- fired: top is soup: 2.5%
- fired: top is splash: 0.5%
- human above every build: C: 17.0%
- human above every build: C+: 12.5%
- human above every build: D: 23.5%
- human above every build: deck score: 12.0%
- human above first: C: 24.0%
- human above first: C+: 19.0%
- human above first: D: 31.5%
- human above first: deck score: 13.5%
- pools with safe: 100.0%
- pools with soup: 82.5%
- pools with splash: 98.0%
- promotion fires: 3.0%
- safe is top (first without the promotion): 97.0%
- pools: 200
- score gap top - first when fired (mean): 1.3586666666666665

## R7, C+ in blocks (points, linearized)

| reading | land | score | composition | spells |
|---|---|---|---|---|
| R1 first - human | -0.026 (0.052) -0.5 | +0.388 (0.050) +7.7 | +0.202 (0.036) +5.5 | +0.694 (0.089) +7.8 |
| R2 fired | -0.106 (0.317) -0.3 | -0.461 (0.783) -0.6 | -0.172 (0.328) -0.5 | +0.439 (0.965) +0.5 |
| R5 bestC+ - first | +0.229 (0.048) +4.7 | +0.011 (0.039) +0.3 | -0.009 (0.020) -0.4 | +0.039 (0.041) +1.0 |
| R6 human - bestC+ | -0.203 (0.067) -3.0 | -0.398 (0.035) -11.2 | -0.193 (0.035) -5.5 | -0.734 (0.086) -8.6 |

## Rules

Not applied: smoke run.

## Breakdowns

### first vs human

- pools 200; main pair differs 8.0%; splash added 0.0%, removed 31.5%
- spells changed 4.55, lands changed 2.26, land count difference +0.22
- facts, head - base: cmc1 +0.35, cmc2 +0.10, creatures -0.04, removal -0.04, noncreature -0.29, pips_top2 -0.20, off2_pips -0.81, n_colors -0.34, max_pips -0.01, q_mean +0.04, q_sd -0.08, q_bottom3 +0.23, lands +0.22, basics +0.72, nonbasics -0.51, duals -0.54, src_small -0.30, src_large +1.04, src_off2 -1.14, src_short -0.03

| set | in training | deck score | C | C+ | D |
|---|---|---|---|---|---|
| DSK | False | +0.619 (0.314) +2.0 | +0.774 (0.201) +3.9 | +1.068 (0.234) +4.6 | +0.667 (0.228) +2.9 |
| FDN | False | +2.106 (0.155) +13.6 | +1.136 (0.123) +9.2 | +1.446 (0.130) +11.1 | +0.908 (0.169) +5.4 |
| TMT | True | +1.817 (0.371) +4.9 | +1.042 (0.212) +4.9 | +1.585 (0.243) +6.5 | +1.114 (0.226) +4.9 |

by human pair: 

by experience: 10 (22): C+ +1.83 (0.48) +3.8; 100 (124): C+ +1.19 (0.16) +7.4; 1000 (4): C+ +0.77 (0.15) +5.2; 50 (36): C+ +1.47 (0.35) +4.2; 500 (14): C+ +0.99 (0.51) +1.9

by skill: 0.36 (1): C+ n/a; 0.4 (5): C+ +0.94 (0.12) +7.8; 0.42 (1): C+ n/a; 0.44 (4): C+ +2.08 (1.04) +2.0; 0.46 (16): C+ +1.77 (0.46) +3.8; 0.48 (17): C+ +0.97 (0.40) +2.5; 0.5 (27): C+ +0.67 (0.39) +1.7; 0.52 (23): C+ +1.10 (0.31) +3.5; 0.54 (28): C+ +1.58 (0.40) +4.0; 0.56 (22): C+ +1.46 (0.52) +2.8; 0.58 (12): C+ +1.95 (0.62) +3.2; 0.6 (17): C+ +1.28 (0.43) +3.0; 0.62 (8): C+ +0.06 (1.40) +0.0; 0.64 (5): C+ +1.01 (0.24) +4.2; 0.66 (6): C+ +1.35 (0.41) +3.3; 0.68 (6): C+ +0.80 (0.85) +0.9; 0.7000000000000001 (2): C+ n/a

### bestC+ vs first

- pools 200; main pair differs 9.5%; splash added 11.5%, removed 0.0%
- spells changed 1.04, lands changed 1.05, land count difference -0.04
- facts, head - base: cmc1 -0.01, cmc2 +0.01, creatures +0.09, removal -0.04, noncreature -0.05, pips_top2 -0.12, off2_pips +0.35, n_colors +0.12, max_pips -0.01, q_mean +0.01, q_sd +0.01, q_bottom3 +0.01, lands -0.04, basics -0.23, nonbasics +0.18, duals +0.18, src_small -0.04, src_large +0.12, src_off2 +0.40, src_short +0.26

| set | in training | deck score | C | C+ | D |
|---|---|---|---|---|---|
| DSK | False | +0.250 (0.262) +1.0 | +0.269 (0.148) +1.8 | +0.429 (0.128) +3.4 | +0.149 (0.128) +1.2 |
| FDN | False | -0.185 (0.078) -2.4 | -0.010 (0.061) -0.2 | +0.110 (0.044) +2.5 | +0.076 (0.049) +1.5 |
| TMT | True | +0.421 (0.360) +1.2 | +0.339 (0.153) +2.2 | +0.528 (0.165) +3.2 | +0.246 (0.107) +2.3 |

by human pair: 

by experience: 10 (22): C+ +0.15 (0.10) +1.6; 100 (124): C+ +0.29 (0.09) +3.3; 1000 (4): C+ +0.00 (0.00) +0.0; 50 (36): C+ +0.12 (0.07) +1.8; 500 (14): C+ +0.50 (0.31) +1.6

by skill: 0.36 (1): C+ n/a; 0.4 (5): C+ +0.74 (0.40) +1.8; 0.42 (1): C+ n/a; 0.44 (4): C+ +0.00 (0.00) +0.0; 0.46 (16): C+ +0.26 (0.11) +2.5; 0.48 (17): C+ +0.02 (0.08) +0.3; 0.5 (27): C+ +0.55 (0.24) +2.3; 0.52 (23): C+ +0.15 (0.10) +1.4; 0.54 (28): C+ +0.10 (0.10) +1.0; 0.56 (22): C+ +0.24 (0.12) +1.9; 0.58 (12): C+ -0.02 (0.02) -1.0; 0.6 (17): C+ +0.41 (0.29) +1.4; 0.62 (8): C+ +1.16 (1.16) +1.0; 0.64 (5): C+ +0.00 (0.00) +0.0; 0.66 (6): C+ +0.27 (0.43) +0.6; 0.68 (6): C+ +0.29 (0.29) +1.0; 0.7000000000000001 (2): C+ n/a

Pools where C+ and the deck score judge disagree on first - human: 19.5%; there, deck score +0.695 (0.170) +4.1, C -0.371 (0.119) -3.1, C+ -0.273 (0.121) -2.2, D -0.431 (0.191) -2.3
