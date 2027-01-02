# Results: can the advisor draft three colors when they pay? (2027-01-01)

Run [53215281845](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53215281845): 19 sets, 1,000 new drafts each, every arm on 4.42. Every check
passed.

## In short

- **The advisor should stay at two colors, and the fixed 0.3 stays.** Neither way of loosening it gains by the registered rule.
- **builds: NO HARM.** The lower splash charges and a deck for each three-color family change 2% of the app's decks (+0.04 points of game win rate on
  luck, +0.01 on names). By the protocol this is what to offer.
- **modeled: HURTS.** The fitted chance that the final deck casts the card, in place of the three fixed rules, loses on luck (-0.27 in KTK, SNC and TDM, -0.18
  elsewhere) and is level on names. It still drafts two colors: 0.2% of its decks in the three-color sets have four or more spells
  outside the top two.
- **cheap: HURTS.** With a third main color at 0.5 and not 3.3, 32% of decks in the three-color sets have a real third color, but 50% do in the other sets
  too, where it loses 1.46 points on names.

## In KTK, SNC and TDM alone

Cheap less modeled: +0.90 (0.08) on luck, -0.08 (0.09) on names, -0.33 (0.08) on facts. Luck alone likes it, so it wouldn't pass there either. Most of luck's
gain is SNC (+1.90; KTK and TDM +0.40 each). In SNC luck also puts picks by GIH WR alone 2.0 points above the app, where
names has them 0.5 below and facts 1.6 below. That makes luck's reading of many-colored decks in SNC doubtful.

## Was the model wrong?

Its chances came true fairly well on sets it hadn't seen: 49% was 48%, 70% was 73%, 97% was 97% in the other 16 sets. In the three-color sets it was too low
for long shots (3% was 16%). A good guess about which colors a player ends in isn't by itself a good rule for picking: it says what players do, not what pays.
Why it loses on luck wasn't measured.

## Limits

- The graders disagree about what a third color costs, as before. Names learned it from players who chose three colors.
- "builds" keeps a family's deck only if it really has three colors. The [test on players' pools](https://github.com/JamesYouL2/MTGA_Draft_17Lands/blob/exp/more-families/experiments/2027-01-01-more-families/RESULTS.md)
  didn't have that condition, so the exact version hasn't been measured there.

## The full report

| check | passed | |
|---|---|---|
| every set is there | yes | ok |
| at least 90% of the drafts are read in every set | yes | SNC 95.8% |
| random results read zero, with the right SE (facts) | yes | mean z +0.02, spread 0.99, 760 deals |
| win rate alone reads worse by 3 SEs over the sets (facts) | yes | -3.05 (0.30) |
| random results read zero, with the right SE (names) | yes | mean z +0.09, spread 1.08, 190 deals |
| win rate alone reads worse by 3 SEs over the sets (names) | yes | -2.87 (0.31) |
| random results read zero, with the right SE (luck) | yes | mean z +0.13, spread 0.98, 152 deals |
| worth by the luck of the draw rises with GIH WR (luck) | yes | +0.35 (0.00) a point |
| a mulligan costs 5 to 25 points | yes | -16 to -13 |
| a stranded spell costs something in every half | yes | -9.2 to -4.4 |

**builds, less shipped: NO HARM**

**modeled, less builds: HURTS**

**cheap, less modeled: HURTS**

| arms | sets | drafts that differ | luck | names | facts |
|---|---|---|---|---|---|
| gihwr-only - shipped | KTK, SNC and TDM | 100% | -0.462 (0.281) | -0.896 (0.255) | -1.316 (0.221) |
| gihwr-only - shipped | the other 16 sets | 100% | -2.754 (0.494) | -3.245 (0.277) | -3.375 (0.287) |
| builds - shipped | KTK, SNC and TDM | 1% | +0.021 (0.007) | +0.016 (0.007) | +0.006 (0.005) |
| builds - shipped | the other 16 sets | 2% | +0.046 (0.008) | +0.005 (0.004) | -0.000 (0.004) |
| modeled - builds | KTK, SNC and TDM | 73% | -0.274 (0.067) | -0.029 (0.061) | -0.084 (0.048) |
| modeled - builds | the other 16 sets | 74% | -0.175 (0.042) | -0.003 (0.041) | -0.016 (0.033) |
| cheap - modeled | KTK, SNC and TDM | 63% | +0.899 (0.081) | -0.078 (0.087) | -0.329 (0.075) |
| cheap - modeled | the other 16 sets | 84% | -0.044 (0.180) | -1.455 (0.154) | -1.607 (0.153) |
| modeled - shipped | KTK, SNC and TDM | 73% | -0.254 (0.067) | -0.013 (0.061) | -0.078 (0.048) |
| modeled - shipped | the other 16 sets | 75% | -0.129 (0.042) | +0.002 (0.043) | -0.016 (0.035) |
| cheap - shipped | KTK, SNC and TDM | 83% | +0.645 (0.089) | -0.090 (0.090) | -0.407 (0.077) |
| cheap - shipped | the other 16 sets | 88% | -0.173 (0.182) | -1.453 (0.163) | -1.623 (0.162) |

Decks by spells outside the top two colors:

| decks | sets | none | 1 to 3 | 4 or more |
|---|---|---|---|---|
| players | KTK, SNC and TDM | 8.6% | 20.7% | 70.7% |
| players | the other 16 sets | 58.8% | 26.5% | 14.7% |
| shipped | KTK, SNC and TDM | 99.9% | 0.0% | 0.1% |
| shipped | the other 16 sets | 99.3% | 0.4% | 0.3% |
| builds | KTK, SNC and TDM | 99.5% | 0.4% | 0.0% |
| builds | the other 16 sets | 97.5% | 2.2% | 0.3% |
| modeled | KTK, SNC and TDM | 99.2% | 0.6% | 0.2% |
| modeled | the other 16 sets | 95.8% | 3.2% | 1.0% |
| cheap | KTK, SNC and TDM | 55.9% | 12.3% | 31.8% |
| cheap | the other 16 sets | 28.7% | 20.9% | 50.4% |
| gihwr-only | KTK, SNC and TDM | 37.4% | 9.5% | 53.1% |
| gihwr-only | the other 16 sets | 49.4% | 15.7% | 34.9% |

How likely a card was said to be castable in the final deck of a player's draft, by a fit on the other sets, and how often it was:

| sets | said 0 to 20% | said 20 to 40% | said 40 to 60% | said 60 to 80% | said 80 to 100% |
|---|---|---|---|---|---|
| KTK, SNC and TDM | 3%, was 16% | 31%, was 43% | 49%, was 57% | 70%, was 76% | 97%, was 96% |
| the other 16 sets | 3%, was 6% | 31%, was 26% | 49%, was 48% | 70%, was 73% | 97%, was 97% |

Points of game win rate (SE), mean of 19 sets. Facts, names and luck come from real results; the rest are the frozen judges.

| arms | decks differ | facts | facts, no player controls | names | names, no player controls | luck | deck score | C | C+ | D |
|---|---|---|---|---|---|---|---|---|---|---|
| gihwr-only - shipped | 100% | -3.050 (0.299) | -3.227 (0.329) | -2.874 (0.315) | -3.182 (0.376) | -2.392 (0.488) | -2.385 (0.168) | -1.824 (0.139) | -2.498 (0.172) | -1.773 (0.157) |
| builds - shipped | 2% | +0.001 (0.003) | +0.009 (0.003) | +0.007 (0.004) | +0.012 (0.003) | +0.042 (0.007) | -0.015 (0.004) | +0.003 (0.002) | -0.006 (0.003) | -0.009 (0.004) |
| modeled - builds | 74% | -0.027 (0.032) | -0.050 (0.043) | -0.007 (0.037) | -0.009 (0.046) | -0.191 (0.039) | -0.158 (0.034) | -0.122 (0.038) | -0.029 (0.038) | -0.086 (0.038) |
| cheap - modeled | 80% | -1.405 (0.173) | -1.530 (0.177) | -1.237 (0.175) | -1.514 (0.193) | +0.104 (0.183) | -1.509 (0.082) | -0.641 (0.070) | -1.183 (0.094) | -0.919 (0.073) |
| modeled - shipped | 74% | -0.026 (0.033) | -0.041 (0.043) | -0.000 (0.039) | +0.002 (0.046) | -0.148 (0.039) | -0.174 (0.036) | -0.119 (0.038) | -0.035 (0.038) | -0.095 (0.038) |
| cheap - shipped | 88% | -1.431 (0.174) | -1.571 (0.176) | -1.238 (0.180) | -1.512 (0.196) | -0.044 (0.185) | -1.683 (0.082) | -0.760 (0.064) | -1.218 (0.088) | -1.014 (0.072) |

By set, facts; names; luck:

| set | decks | drafts read | gihwr-only - shipped | builds - shipped | modeled - builds | cheap - modeled | modeled - shipped | cheap - shipped |
|---|---|---|---|---|---|---|---|---|
| BLB | 182,839 | 990 | -4.835 (0.250); -4.730 (0.278); -3.668 (0.224) | -0.020 (0.018); +0.015 (0.024); +0.107 (0.026) | +0.072 (0.088); +0.156 (0.104); -0.085 (0.117) | -2.457 (0.250); -2.097 (0.265); -0.200 (0.206) | +0.053 (0.087); +0.171 (0.104); +0.023 (0.115) | -2.405 (0.262); -1.926 (0.278); -0.177 (0.225) |
| DFT | 170,351 | 983 | -4.293 (0.321); -3.249 (0.361); -3.116 (0.317) | -0.003 (0.012); +0.006 (0.013); +0.074 (0.018) | -0.228 (0.080); -0.220 (0.098); -0.340 (0.100) | -1.997 (0.179); -1.483 (0.198); -0.005 (0.186) | -0.231 (0.080); -0.214 (0.098); -0.266 (0.101) | -2.227 (0.180); -1.697 (0.200); -0.271 (0.190) |
| DMU | 214,586 | 989 | -2.984 (0.169); -2.687 (0.205); -2.908 (0.196) | +0.012 (0.007); +0.014 (0.008); +0.018 (0.020) | -0.068 (0.073); +0.033 (0.094); -0.034 (0.097) | -0.715 (0.146); -0.322 (0.179); -0.014 (0.155) | -0.056 (0.073); +0.047 (0.094); -0.016 (0.096) | -0.771 (0.146); -0.275 (0.177); -0.030 (0.158) |
| DSK | 196,049 | 993 | -3.882 (0.286); -4.459 (0.311); -6.259 (0.288) | +0.008 (0.011); +0.005 (0.014); +0.074 (0.017) | +0.065 (0.087); +0.062 (0.097); -0.089 (0.104) | -1.726 (0.199); -2.176 (0.224); -1.106 (0.222) | +0.073 (0.087); +0.067 (0.097); -0.015 (0.105) | -1.653 (0.207); -2.109 (0.228); -1.121 (0.222) |
| EOE | 119,033 | 1000 | -3.505 (0.395); -2.848 (0.417); -4.246 (0.292) | -0.002 (0.004); +0.007 (0.005); +0.021 (0.008) | +0.054 (0.063); +0.043 (0.073); -0.044 (0.083) | -1.806 (0.235); -1.641 (0.254); -0.578 (0.195) | +0.052 (0.063); +0.051 (0.073); -0.023 (0.084) | -1.754 (0.239); -1.590 (0.257); -0.601 (0.194) |
| FDN | 155,805 | 991 | -5.454 (0.362); -4.938 (0.376); -6.154 (0.301) | -0.019 (0.010); -0.022 (0.008); +0.005 (0.005) | +0.035 (0.076); -0.082 (0.090); -0.328 (0.102) | -2.538 (0.261); -2.501 (0.268); -1.428 (0.222) | +0.016 (0.075); -0.104 (0.089); -0.323 (0.101) | -2.522 (0.266); -2.605 (0.273); -1.751 (0.225) |
| FIN | 158,889 | 1000 | -4.751 (0.448); -3.635 (0.479); -3.585 (0.390) | -0.015 (0.007); -0.010 (0.008); +0.035 (0.012) | -0.231 (0.082); -0.254 (0.096); -0.417 (0.102) | -1.869 (0.193); -1.423 (0.212); -0.108 (0.206) | -0.245 (0.081); -0.264 (0.096); -0.381 (0.102) | -2.115 (0.195); -1.687 (0.216); -0.489 (0.204) |
| FRA | 91,947 | 998 | -2.885 (0.373); -2.375 (0.405); -0.286 (0.429) | -0.003 (0.002); -0.002 (0.002); +0.007 (0.005) | +0.087 (0.067); +0.024 (0.086); -0.059 (0.122) | -0.668 (0.161); -0.272 (0.179); +1.221 (0.204) | +0.084 (0.067); +0.022 (0.086); -0.052 (0.122) | -0.584 (0.164); -0.250 (0.182); +1.169 (0.201) |
| HOB | 64,296 | 999 | -3.076 (0.361); -2.938 (0.399); -1.935 (0.269) | -0.005 (0.014); -0.002 (0.018); +0.046 (0.021) | +0.051 (0.079); +0.125 (0.105); -0.376 (0.128) | -2.586 (0.360); -2.082 (0.390); +0.406 (0.233) | +0.046 (0.078); +0.123 (0.104); -0.329 (0.127) | -2.540 (0.357); -1.958 (0.386); +0.077 (0.215) |
| KTK | 42,928 | 988 | -1.450 (0.590); -0.306 (0.662); -1.223 (0.726) | +0.004 (0.007); +0.018 (0.011); +0.028 (0.011) | -0.270 (0.100); -0.264 (0.127); -0.482 (0.148) | -0.225 (0.121); -0.014 (0.132); +0.394 (0.113) | -0.266 (0.099); -0.246 (0.127); -0.453 (0.148) | -0.491 (0.129); -0.260 (0.152); -0.059 (0.160) |
| LTR | 195,494 | 989 | -2.251 (0.175); -2.819 (0.220); -1.142 (0.178) | +0.003 (0.002); +0.001 (0.002); +0.003 (0.003) | +0.036 (0.066); +0.031 (0.083); -0.036 (0.088) | -0.934 (0.113); -1.270 (0.138); -0.651 (0.168) | +0.038 (0.066); +0.033 (0.083); -0.032 (0.088) | -0.896 (0.118); -1.237 (0.147); -0.683 (0.175) |
| MSH | 76,131 | 1000 | -1.952 (0.211); -2.268 (0.240); -0.126 (0.269) | +0.018 (0.016); +0.032 (0.018); +0.090 (0.023) | +0.117 (0.068); +0.103 (0.079); +0.023 (0.094) | -1.027 (0.135); -1.022 (0.149); +0.470 (0.161) | +0.136 (0.069); +0.134 (0.081); +0.113 (0.096) | -0.892 (0.139); -0.888 (0.154); +0.583 (0.172) |
| NEO | 128,041 | 985 | -2.957 (0.163); -3.764 (0.198); -3.637 (0.225) | +0.007 (0.009); +0.003 (0.008); +0.022 (0.011) | +0.045 (0.065); +0.231 (0.083); +0.030 (0.105) | -1.249 (0.177); -1.363 (0.197); -0.499 (0.192) | +0.052 (0.064); +0.234 (0.082); +0.051 (0.104) | -1.197 (0.176); -1.129 (0.197); -0.447 (0.188) |
| OTJ | 233,088 | 991 | -3.255 (0.185); -2.968 (0.223); -2.100 (0.226) | +0.009 (0.010); +0.015 (0.014); +0.059 (0.017) | +0.018 (0.058); +0.143 (0.078); -0.028 (0.083) | -1.796 (0.134); -1.625 (0.156); +0.256 (0.148) | +0.028 (0.059); +0.158 (0.079); +0.032 (0.086) | -1.768 (0.135); -1.467 (0.160); +0.288 (0.151) |
| SNC | 163,019 | 958 | -1.560 (0.233); -0.502 (0.293); +2.009 (0.357) | -0.003 (0.003); +0.003 (0.004); +0.008 (0.009) | +0.110 (0.069); +0.099 (0.082); -0.103 (0.087) | -0.854 (0.153); -0.178 (0.175); +1.898 (0.179) | +0.107 (0.069); +0.101 (0.082); -0.095 (0.087) | -0.747 (0.150); -0.076 (0.175); +1.803 (0.175) |
| SOS | 120,267 | 1000 | -3.855 (0.457); -4.669 (0.512); -3.845 (0.465) | -0.028 (0.020); -0.024 (0.022); +0.071 (0.020) | -0.330 (0.096); -0.364 (0.117); -0.372 (0.122) | -1.651 (0.216); -1.758 (0.242); -0.192 (0.231) | -0.358 (0.094); -0.388 (0.116); -0.301 (0.123) | -2.009 (0.218); -2.146 (0.245); -0.494 (0.244) |
| TDM | 114,743 | 1000 | -0.939 (0.196); -1.880 (0.244); -2.171 (0.242) | +0.017 (0.013); +0.028 (0.016); +0.026 (0.016) | -0.093 (0.079); +0.078 (0.101); -0.239 (0.106) | +0.092 (0.113); -0.041 (0.139); +0.404 (0.121) | -0.076 (0.080); +0.106 (0.101); -0.213 (0.106) | +0.016 (0.117); +0.065 (0.140); +0.190 (0.121) |
| TLA | 116,932 | 1000 | -3.148 (0.303); -2.940 (0.358); -1.620 (0.312) | +0.013 (0.011); +0.018 (0.014); +0.047 (0.019) | +0.052 (0.074); +0.022 (0.095); -0.337 (0.104) | -1.394 (0.175); -1.160 (0.212); +0.967 (0.191) | +0.065 (0.075); +0.040 (0.096); -0.290 (0.105) | -1.329 (0.174); -1.120 (0.207); +0.677 (0.183) |
| TMT | 35,101 | 1000 | -0.920 (0.502); -0.626 (0.559); +0.557 (0.462) | +0.022 (0.013); +0.030 (0.015); +0.060 (0.018) | -0.035 (0.088); -0.104 (0.108); -0.306 (0.128) | -1.297 (0.323); -1.083 (0.355); +0.746 (0.246) | -0.012 (0.089); -0.075 (0.109); -0.246 (0.129) | -1.309 (0.320); -1.158 (0.346); +0.500 (0.236) |

Mean facts of the decks:

| fact | shipped | builds | modeled | cheap | gihwr-only |
|---|---|---|---|---|---|
| score | 6.58 | 6.57 | 6.43 | 5.18 | 4.61 |
| creatures | 11.85 | 11.84 | 11.88 | 11.84 | 11.92 |
| removal | 6.26 | 6.26 | 6.19 | 6.50 | 6.42 |
| early | 8.03 | 8.03 | 7.98 | 8.11 | 7.79 |
| heavy | 2.94 | 2.94 | 2.95 | 2.97 | 3.01 |
| cmc_mean | 2.85 | 2.85 | 2.85 | 2.85 | 2.87 |
| q_mean | 0.51 | 0.52 | 0.51 | 0.61 | 0.62 |
| n_colors | 2.01 | 2.02 | 2.04 | 2.67 | 3.26 |
| off2_spells | 0.03 | 0.07 | 0.14 | 3.02 | 4.53 |
| lands | 17.01 | 17.01 | 17.00 | 17.00 | 17.25 |
| duals | 0.37 | 0.38 | 0.45 | 0.70 | 1.09 |
| W spells | 4.17 | 4.17 | 4.12 | 4.07 | 3.68 |
| U spells | 4.72 | 4.72 | 4.64 | 4.73 | 4.78 |
| B spells | 3.72 | 3.72 | 3.80 | 3.72 | 3.40 |
| R spells | 2.41 | 2.41 | 2.41 | 2.45 | 2.41 |
| G spells | 3.95 | 3.95 | 3.89 | 3.90 | 3.41 |
| gold spells | 2.84 | 2.85 | 2.85 | 3.26 | 4.25 |
| uncommon spells | 6.40 | 6.41 | 6.36 | 6.96 | 7.41 |
| rare spells | 1.49 | 1.49 | 1.55 | 1.85 | 2.09 |
