# Results: a third color at the price that real drafts paid (2027-01-02)

Run [53255547733](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53255547733): 19 sets, 2,000 new drafts each, all on 4.42. Every check passed.

## In short

- **priced: HURTS, against builds and against 4.42.** Against builds it loses 0.26 points of game win rate on luck and 0.26 on names in KTK, SNC and TDM, and 0.25 and 0.46 in the
  other 16 sets. By the protocol the 0.3 stays.
- **The trio's win rate doesn't rescue it.** With it, priced does worse than without it in the three-color sets (-0.13 on luck, -0.07 on names) and slightly better
  elsewhere (+0.06, +0.07).
- **builds does no harm again**: +0.03 on both graders in the three-color sets, +0.06 on luck and +0.02 on names elsewhere. It changes 2% of decks.

## Where the loss comes from (looked at after the verdict, not registered)

Priced less builds, by the deck that priced ended with ([where.py](where.py), points of game win rate, SE over sets):

| priced's deck | sets | share of drafts | names | luck | facts |
|---|---|---|---|---|---|
| the same as builds' | KTK, SNC and TDM | 33% | 0 | 0 | 0 |
| another one, of two colors | KTK, SNC and TDM | 52% | -0.90 (0.27) | -0.79 (0.24) | -0.59 (0.33) |
| 1 to 3 spells of other colors | KTK, SNC and TDM | 6% | +1.18 (0.95) | +2.04 (0.76) | +0.71 (1.14) |
| 4 or more | KTK, SNC and TDM | 9% | +1.51 (0.20) | +1.61 (1.91) | +0.37 (0.09) |
| the same as builds' | the other 16 | 42% | 0 | 0 | 0 |
| another one, of two colors | the other 16 | 43% | -0.61 (0.08) | -0.54 (0.07) | -0.41 (0.06) |
| 1 to 3 spells of other colors | the other 16 | 10% | -1.00 (0.14) | +0.33 (0.21) | -1.13 (0.16) |
| 4 or more | the other 16 | 6% | -1.83 (0.29) | -0.55 (0.41) | -2.17 (0.31) |

In the three-color sets the whole loss is in drafts that took third-color cards and then played two colors: the cards they passed for them were missed. The groups are
chosen by how the draft ended, so the gains of those that did reach a third color can't be had by choosing them in advance.

One likely reason is that the price comes from players who go on to play such cards, and the app often doesn't ([played.py](played.py)):

| | KTK | SNC | TDM | FDN | BLB | LTR | SOS |
|---|---|---|---|---|---|---|---|
| players: third-color cards taken at a gap above the price, share in the deck | 85% | 81% | 86% | 66% | 68% | 67% | 75% |
| priced: good cards outside builds' two colors that builds hadn't taken, share in the deck | 45% | 50% | 45% | 53% | 66% | 45% | 61% |

The two rows don't count quite the same cards, so read only the large gaps.

## What this leaves

The flat 0.3, the chance of playing the card, a cheap third color and now a price from results have each been tried, and none beat the 0.3. One thing wasn't tried: a drafter that, once it takes the
third color, commits to it in later picks and in the deck. "cheap" in the [last test](../2027-01-01-three-color-picks/RESULTS.md) came near to that and wasn't ahead on names.

## Limits

- The fit compares drafts that are alike, not drafts dealt at random. A lean to one's colors in pack 1 was found in the same way and didn't carry over either.
- Luck reads SNC's many-colored decks too kindly: it puts picks by GIH WR alone 2.3 points above the app there, where names and facts have them below.

## The full report


| check | passed | |
|---|---|---|
| every set is there | yes | ok |
| at least 90% of the drafts are read in every set | yes | SNC 96.0% |
| random results read zero, with the right SE (facts) | yes | mean z +0.03, spread 1.00, 760 deals |
| win rate alone reads worse by 3 SEs over the sets (facts) | yes | -3.05 (0.31) |
| random results read zero, with the right SE (names) | yes | mean z +0.13, spread 1.07, 190 deals |
| win rate alone reads worse by 3 SEs over the sets (names) | yes | -2.86 (0.33) |
| random results read zero, with the right SE (luck) | yes | mean z +0.08, spread 1.00, 152 deals |
| worth by the luck of the draw rises with GIH WR (luck) | yes | +0.35 (0.00) a point |
| a mulligan costs 5 to 25 points | yes | -16 to -13 |
| a stranded spell costs something in every half | yes | -9.2 to -4.4 |

**priced, less builds: HURTS**

**priced, less shipped: HURTS**

| arms | sets | drafts that differ | luck | names | facts |
|---|---|---|---|---|---|
| gihwr-only - shipped | KTK, SNC and TDM | 100% | -0.345 (0.266) | -0.796 (0.243) | -1.265 (0.214) |
| gihwr-only - shipped | the other 16 sets | 100% | -2.753 (0.479) | -3.249 (0.287) | -3.387 (0.303) |
| gihwr-only - shipped | all 19 sets | 100% | -2.372 (0.485) | -2.862 (0.328) | -3.052 (0.314) |
| builds - shipped | KTK, SNC and TDM | 1% | +0.028 (0.007) | +0.026 (0.006) | +0.019 (0.005) |
| builds - shipped | the other 16 sets | 2% | +0.059 (0.009) | +0.015 (0.003) | +0.005 (0.004) |
| builds - shipped | all 19 sets | 2% | +0.054 (0.008) | +0.016 (0.003) | +0.008 (0.004) |
| priced - builds | KTK, SNC and TDM | 67% | -0.259 (0.063) | -0.264 (0.061) | -0.236 (0.052) |
| priced - builds | the other 16 sets | 58% | -0.246 (0.044) | -0.464 (0.047) | -0.409 (0.046) |
| priced - builds | all 19 sets | 59% | -0.248 (0.049) | -0.432 (0.044) | -0.382 (0.048) |
| priced - no-trio | KTK, SNC and TDM | 35% | -0.130 (0.029) | -0.067 (0.027) | -0.070 (0.023) |
| priced - no-trio | the other 16 sets | 30% | +0.059 (0.025) | +0.065 (0.026) | +0.068 (0.025) |
| priced - no-trio | all 19 sets | 30% | +0.029 (0.030) | +0.044 (0.025) | +0.046 (0.025) |
| no-trio - builds | KTK, SNC and TDM | 58% | -0.129 (0.054) | -0.198 (0.050) | -0.166 (0.041) |
| no-trio - builds | the other 16 sets | 59% | -0.305 (0.056) | -0.529 (0.055) | -0.477 (0.058) |
| no-trio - builds | all 19 sets | 59% | -0.277 (0.054) | -0.477 (0.054) | -0.428 (0.059) |
| priced - shipped | KTK, SNC and TDM | 67% | -0.231 (0.063) | -0.239 (0.063) | -0.218 (0.053) |
| priced - shipped | the other 16 sets | 58% | -0.187 (0.047) | -0.449 (0.047) | -0.403 (0.047) |
| priced - shipped | all 19 sets | 59% | -0.194 (0.051) | -0.416 (0.045) | -0.374 (0.050) |

Decks by spells outside the top two colors:

| decks | sets | none | 1 to 3 | 4 or more |
|---|---|---|---|---|
| players | KTK, SNC and TDM | 8.6% | 20.7% | 70.7% |
| players | the other 16 sets | 58.8% | 26.5% | 14.7% |
| players | all 19 sets | 50.9% | 25.6% | 23.5% |
| shipped | KTK, SNC and TDM | 99.8% | 0.1% | 0.1% |
| shipped | the other 16 sets | 99.2% | 0.5% | 0.3% |
| shipped | all 19 sets | 99.3% | 0.4% | 0.2% |
| builds | KTK, SNC and TDM | 99.2% | 0.5% | 0.2% |
| builds | the other 16 sets | 97.1% | 2.6% | 0.3% |
| builds | all 19 sets | 97.4% | 2.3% | 0.3% |
| priced | KTK, SNC and TDM | 85.6% | 5.7% | 8.7% |
| priced | the other 16 sets | 84.9% | 9.6% | 5.5% |
| priced | all 19 sets | 85.0% | 9.0% | 6.0% |
| no-trio | KTK, SNC and TDM | 88.7% | 4.7% | 6.7% |
| no-trio | the other 16 sets | 84.5% | 10.1% | 5.4% |
| no-trio | all 19 sets | 85.1% | 9.3% | 5.6% |
| gihwr-only | KTK, SNC and TDM | 37.5% | 9.4% | 53.1% |
| gihwr-only | the other 16 sets | 49.3% | 15.7% | 35.0% |
| gihwr-only | all 19 sets | 47.4% | 14.7% | 37.9% |

Points of game win rate (SE), mean of 19 sets. Facts, names and luck come from real results; the rest are the frozen judges.

| arms | decks differ | facts | facts, no player controls | names | names, no player controls | luck | deck score | C | C+ | D |
|---|---|---|---|---|---|---|---|---|---|---|
| gihwr-only - shipped | 100% | -3.052 (0.314) | -3.220 (0.339) | -2.862 (0.328) | -3.165 (0.385) | -2.372 (0.485) | -2.399 (0.166) | -1.827 (0.142) | -2.508 (0.177) | -1.785 (0.153) |
| builds - shipped | 2% | +0.008 (0.004) | +0.017 (0.004) | +0.016 (0.003) | +0.023 (0.004) | +0.054 (0.008) | -0.016 (0.004) | +0.008 (0.002) | -0.003 (0.003) | -0.004 (0.004) |
| priced - builds | 59% | -0.382 (0.048) | -0.428 (0.048) | -0.432 (0.044) | -0.514 (0.049) | -0.248 (0.049) | -0.359 (0.067) | -0.117 (0.035) | -0.252 (0.041) | -0.151 (0.042) |
| priced - no-trio | 30% | +0.046 (0.025) | +0.046 (0.029) | +0.044 (0.025) | +0.041 (0.030) | +0.029 (0.030) | -0.004 (0.032) | +0.011 (0.016) | +0.006 (0.024) | +0.015 (0.018) |
| no-trio - builds | 59% | -0.428 (0.059) | -0.474 (0.058) | -0.477 (0.054) | -0.555 (0.059) | -0.277 (0.054) | -0.355 (0.047) | -0.128 (0.034) | -0.258 (0.040) | -0.166 (0.034) |
| priced - shipped | 59% | -0.374 (0.050) | -0.411 (0.050) | -0.416 (0.045) | -0.491 (0.050) | -0.194 (0.051) | -0.375 (0.067) | -0.109 (0.036) | -0.254 (0.042) | -0.155 (0.042) |

By set, facts; names; luck:

| set | decks | drafts read | gihwr-only - shipped | builds - shipped | priced - builds | priced - no-trio | no-trio - builds | priced - shipped |
|---|---|---|---|---|---|---|---|---|
| BLB | 182,839 | 1980 | -4.874 (0.228); -4.774 (0.249); -3.796 (0.191) | -0.018 (0.016); +0.028 (0.019); +0.146 (0.020) | -0.527 (0.067); -0.552 (0.083); -0.148 (0.078) | +0.122 (0.037); +0.073 (0.048); +0.019 (0.047) | -0.650 (0.076); -0.626 (0.091); -0.166 (0.086) | -0.546 (0.073); -0.524 (0.088); -0.002 (0.082) |
| DFT | 170,351 | 1968 | -4.104 (0.318); -3.064 (0.352); -3.082 (0.301) | +0.003 (0.010); +0.028 (0.011); +0.073 (0.014) | -0.567 (0.074); -0.864 (0.088); -0.462 (0.085) | -0.013 (0.029); -0.062 (0.035); -0.036 (0.036) | -0.554 (0.072); -0.802 (0.084); -0.427 (0.081) | -0.564 (0.076); -0.836 (0.090); -0.390 (0.087) |
| DMU | 214,586 | 1978 | -2.833 (0.143); -2.648 (0.175); -2.940 (0.165) | +0.027 (0.007); +0.026 (0.009); +0.039 (0.009) | -0.393 (0.057); -0.340 (0.069); -0.374 (0.072) | -0.032 (0.030); -0.078 (0.038); -0.063 (0.039) | -0.361 (0.052); -0.262 (0.063); -0.311 (0.066) | -0.365 (0.058); -0.314 (0.070); -0.335 (0.072) |
| DSK | 196,049 | 1986 | -3.806 (0.247); -4.404 (0.269); -5.765 (0.243) | +0.018 (0.010); +0.011 (0.011); +0.092 (0.014) | -0.410 (0.066); -0.473 (0.074); -0.343 (0.077) | +0.153 (0.035); +0.200 (0.041); +0.157 (0.045) | -0.563 (0.072); -0.673 (0.082); -0.500 (0.083) | -0.391 (0.069); -0.462 (0.077); -0.251 (0.079) |
| EOE | 119,033 | 2000 | -3.744 (0.394); -2.960 (0.416); -4.600 (0.278) | -0.005 (0.006); +0.001 (0.007); +0.023 (0.008) | -0.626 (0.072); -0.635 (0.078); -0.608 (0.076) | +0.158 (0.030); +0.181 (0.034); +0.131 (0.033) | -0.784 (0.078); -0.816 (0.084); -0.739 (0.076) | -0.631 (0.073); -0.633 (0.078); -0.585 (0.077) |
| FDN | 155,805 | 1974 | -5.672 (0.347); -5.069 (0.366); -6.024 (0.269) | -0.019 (0.006); -0.009 (0.006); +0.019 (0.007) | -0.546 (0.063); -0.454 (0.066); -0.356 (0.062) | +0.195 (0.038); +0.238 (0.040); +0.318 (0.044) | -0.741 (0.075); -0.692 (0.080); -0.675 (0.075) | -0.565 (0.065); -0.463 (0.068); -0.338 (0.063) |
| FIN | 158,889 | 2000 | -4.812 (0.426); -3.676 (0.456); -3.629 (0.372) | -0.001 (0.009); +0.014 (0.010); +0.069 (0.013) | -0.693 (0.074); -0.583 (0.083); -0.317 (0.086) | +0.190 (0.038); +0.139 (0.040); +0.159 (0.043) | -0.883 (0.087); -0.722 (0.095); -0.475 (0.098) | -0.694 (0.076); -0.570 (0.086); -0.247 (0.089) |
| FRA | 91,947 | 1998 | -3.080 (0.340); -2.591 (0.366); -0.573 (0.388) | +0.007 (0.004); +0.011 (0.005); +0.017 (0.007) | -0.255 (0.059); -0.369 (0.072); -0.254 (0.089) | +0.010 (0.032); -0.047 (0.042); -0.029 (0.051) | -0.265 (0.051); -0.322 (0.063); -0.225 (0.079) | -0.248 (0.059); -0.358 (0.073); -0.238 (0.089) |
| HOB | 64,296 | 1998 | -3.100 (0.378); -3.074 (0.413); -1.830 (0.253) | +0.001 (0.009); +0.013 (0.009); +0.055 (0.013) | -0.134 (0.058); -0.185 (0.071); -0.029 (0.072) | +0.170 (0.035); +0.171 (0.048); +0.032 (0.042) | -0.304 (0.069); -0.357 (0.084); -0.062 (0.080) | -0.133 (0.061); -0.172 (0.074); +0.025 (0.074) |
| KTK | 42,928 | 1986 | -1.541 (0.574); -0.327 (0.637); -1.478 (0.695) | +0.014 (0.007); +0.029 (0.009); +0.026 (0.010) | -0.415 (0.134); -0.284 (0.149); -0.740 (0.134) | -0.118 (0.054); -0.093 (0.063); -0.311 (0.062) | -0.297 (0.097); -0.191 (0.113); -0.429 (0.112) | -0.401 (0.137); -0.255 (0.152); -0.714 (0.136) |
| LTR | 195,494 | 1970 | -2.253 (0.160); -2.700 (0.204); -1.181 (0.146) | +0.008 (0.005); -0.003 (0.007); +0.016 (0.006) | -0.112 (0.036); -0.169 (0.048); -0.113 (0.050) | +0.035 (0.019); +0.048 (0.026); +0.066 (0.028) | -0.147 (0.038); -0.217 (0.050); -0.179 (0.053) | -0.104 (0.037); -0.172 (0.048); -0.097 (0.050) |
| MSH | 76,131 | 1998 | -1.662 (0.197); -1.924 (0.221); +0.086 (0.241) | +0.042 (0.013); +0.043 (0.015); +0.103 (0.018) | -0.187 (0.047); -0.292 (0.056); -0.084 (0.069) | -0.020 (0.022); -0.030 (0.025); -0.023 (0.028) | -0.168 (0.047); -0.261 (0.055); -0.062 (0.064) | -0.145 (0.050); -0.248 (0.059); +0.019 (0.071) |
| NEO | 128,041 | 1964 | -2.806 (0.141); -3.703 (0.171); -3.537 (0.190) | +0.001 (0.005); +0.010 (0.007); +0.033 (0.009) | -0.235 (0.046); -0.452 (0.063); -0.369 (0.085) | +0.008 (0.021); +0.068 (0.027); +0.014 (0.033) | -0.244 (0.046); -0.519 (0.065); -0.384 (0.091) | -0.234 (0.046); -0.442 (0.063); -0.336 (0.085) |
| OTJ | 233,088 | 1981 | -3.285 (0.169); -3.091 (0.199); -2.221 (0.201) | +0.000 (0.007); +0.007 (0.009); +0.045 (0.010) | -0.549 (0.046); -0.628 (0.059); -0.185 (0.060) | +0.015 (0.021); +0.023 (0.025); +0.064 (0.027) | -0.563 (0.046); -0.651 (0.058); -0.249 (0.059) | -0.548 (0.047); -0.621 (0.060); -0.140 (0.060) |
| SNC | 163,019 | 1920 | -1.344 (0.222); -0.183 (0.277); +2.316 (0.325) | +0.007 (0.006); +0.010 (0.007); +0.020 (0.010) | -0.436 (0.062); -0.389 (0.079); +0.041 (0.106) | -0.127 (0.031); -0.142 (0.037); -0.125 (0.048) | -0.309 (0.057); -0.247 (0.071); +0.166 (0.087) | -0.429 (0.062); -0.380 (0.079); +0.061 (0.107) |
| SOS | 120,267 | 1999 | -3.986 (0.451); -4.663 (0.507); -3.789 (0.459) | +0.005 (0.014); +0.029 (0.015); +0.110 (0.016) | -0.391 (0.105); -0.532 (0.131); -0.085 (0.123) | +0.192 (0.043); +0.137 (0.049); +0.107 (0.056) | -0.583 (0.105); -0.669 (0.132); -0.191 (0.122) | -0.386 (0.111); -0.504 (0.137); +0.026 (0.127) |
| TDM | 114,743 | 2000 | -0.909 (0.181); -1.880 (0.221); -1.872 (0.219) | +0.035 (0.012); +0.039 (0.015); +0.039 (0.015) | +0.142 (0.055); -0.120 (0.074); -0.078 (0.077) | +0.035 (0.030); +0.034 (0.038); +0.045 (0.037) | +0.107 (0.052); -0.155 (0.071); -0.124 (0.076) | +0.177 (0.057); -0.081 (0.076); -0.040 (0.079) |
| TLA | 116,932 | 2000 | -3.293 (0.291); -3.107 (0.347); -1.651 (0.298) | +0.012 (0.007); +0.009 (0.007); +0.055 (0.011) | -0.560 (0.060); -0.628 (0.074); -0.266 (0.076) | +0.034 (0.023); +0.045 (0.029); +0.056 (0.031) | -0.594 (0.062); -0.673 (0.074); -0.322 (0.077) | -0.548 (0.061); -0.619 (0.075); -0.211 (0.077) |
| TMT | 35,101 | 2000 | -0.878 (0.511); -0.540 (0.565); +0.490 (0.447) | +0.007 (0.009); +0.013 (0.010); +0.043 (0.012) | -0.359 (0.124); -0.268 (0.153); +0.061 (0.136) | -0.135 (0.053); -0.060 (0.067); -0.024 (0.063) | -0.224 (0.096); -0.208 (0.116); +0.085 (0.108) | -0.351 (0.126); -0.255 (0.156); +0.104 (0.139) |

Mean facts of the decks:

| fact | shipped | builds | priced | no-trio | gihwr-only |
|---|---|---|---|---|---|
| score | 6.60 | 6.58 | 6.29 | 6.29 | 4.62 |
| creatures | 11.82 | 11.82 | 11.84 | 11.83 | 11.92 |
| removal | 6.23 | 6.23 | 6.22 | 6.22 | 6.40 |
| early | 7.99 | 7.99 | 7.95 | 7.95 | 7.77 |
| heavy | 2.91 | 2.91 | 2.91 | 2.91 | 2.99 |
| cmc_mean | 2.84 | 2.84 | 2.84 | 2.84 | 2.87 |
| q_mean | 0.51 | 0.52 | 0.54 | 0.54 | 0.62 |
| n_colors | 2.01 | 2.03 | 2.19 | 2.18 | 3.26 |
| off2_spells | 0.03 | 0.08 | 0.74 | 0.71 | 4.54 |
| lands | 17.01 | 17.01 | 17.04 | 17.04 | 17.25 |
| duals | 0.37 | 0.38 | 0.41 | 0.40 | 1.09 |
| W spells | 4.20 | 4.20 | 4.24 | 4.18 | 3.68 |
| U spells | 4.73 | 4.73 | 4.80 | 4.83 | 4.77 |
| B spells | 3.72 | 3.72 | 3.60 | 3.63 | 3.39 |
| R spells | 2.45 | 2.44 | 2.32 | 2.31 | 2.45 |
| G spells | 3.91 | 3.92 | 3.93 | 3.95 | 3.43 |
| gold spells | 2.84 | 2.85 | 3.02 | 3.00 | 4.23 |
| uncommon spells | 6.36 | 6.37 | 6.47 | 6.47 | 7.36 |
| rare spells | 1.50 | 1.52 | 1.59 | 1.60 | 2.12 |
