# Confirming V2 and V3 on fresh pools (pool3), against V0 (4.36)

## P0 checks

Passed: every head has every set and passes K0; V0 is the unchanged app and V2, V3 rank by their score; all heads have the same pools and build the same decks in every pool. (The pools job checked that no pool1 or pool2 draft is used.)

## E2, ranking (headline sets: BLB, DFT, DMU, DSK, EOE, FDN, FIN, FRA, LTR, NEO, OTJ, SNC, SOS, TDM, TLA; flagged: HOB, KTK, MSH, TMT)

First deck, paired by pool, win-rate points (SE) z; color rule unless marked.

| reading | pools | deck score | C_e | C+_e | D_e | C_e, C+_e registered | C_e, C+_e builder |
|---|---|---|---|---|---|---|---|
| V2 − V0 | 148305 | +0.123 (0.007) +16.7 | +0.186 (0.003) +56.7 | +0.192 (0.003) +55.2 | +0.151 (0.003) +52.0 | +0.19 (0.00) +56.7; +0.19 (0.00) +55.2 | +0.18 (0.00) +55.4; +0.19 (0.00) +54.0 |
| V3 − V0 | 148305 | +0.163 (0.007) +22.8 | +0.232 (0.003) +71.2 | +0.228 (0.003) +66.3 | +0.181 (0.003) +62.7 | +0.23 (0.00) +71.2; +0.23 (0.00) +66.3 | +0.23 (0.00) +70.2; +0.23 (0.00) +65.3 |
| V3 − V2 | 148305 | +0.040 (0.003) +14.2 | +0.046 (0.001) +34.7 | +0.036 (0.001) +24.8 | +0.031 (0.001) +23.3 | | |

Where the first deck changes, and by whether its land count changes:

| V − V0 | pools | deck score | C_e | C+_e | D_e |
|---|---|---|---|---|---|
| V2, first deck changes | 19376 | +1.041 (0.055) +19.1 | +1.402 (0.022) +63.8 | +1.463 (0.024) +62.0 | +1.145 (0.020) +56.5 |
| V2, land count differs | 6175 | +4.870 (0.158) +30.9 | +2.597 (0.063) +41.3 | +2.650 (0.067) +39.3 | +1.809 (0.058) +31.0 |
| V2, same land count | 13201 | -0.776 (0.008) -98.1 | +0.846 (0.011) +73.7 | +0.903 (0.013) +68.4 | +0.828 (0.016) +52.0 |
| V3, first deck changes | 21591 | +1.177 (0.048) +24.7 | +1.554 (0.019) +82.0 | +1.535 (0.021) +74.3 | +1.226 (0.018) +68.8 |
| V3, land count differs | 6292 | +5.701 (0.141) +40.5 | +3.068 (0.056) +54.6 | +3.110 (0.060) +51.7 | +2.092 (0.054) +38.6 |
| V3, same land count | 15299 | -0.765 (0.007) -107.8 | +0.918 (0.010) +95.0 | +0.865 (0.012) +73.8 | +0.849 (0.014) +61.4 |

### What changes (headline pools)

| V | first deck changes | land count changes | mean land change where it changes | atypical first decks |
|---|---|---|---|---|
| V0 | | | | 14.7% |
| V2 | 13.1% | 4.2% | -0.72 | 13.7% |
| V3 | 14.6% | 4.2% | -1.01 | 13.2% |

### By set (V − V0, all pools)

| set | flagged | V2 C_e | V2 C+_e | V3 C_e | V3 C+_e |
|---|---|---|---|---|---|
| BLB |  | +0.312 (0.015) +21.0 | +0.318 (0.015) +20.8 | +0.338 (0.015) +22.6 | +0.325 (0.015) +21.1 |
| DFT |  | +0.332 (0.014) +23.5 | +0.321 (0.014) +22.2 | +0.366 (0.015) +25.2 | +0.351 (0.015) +23.6 |
| DMU |  | -0.085 (0.010) -8.8 | -0.101 (0.011) -8.9 | -0.018 (0.008) -2.3 | -0.035 (0.010) -3.7 |
| DSK |  | +0.334 (0.014) +23.2 | +0.340 (0.015) +22.9 | +0.365 (0.014) +25.3 | +0.351 (0.015) +23.5 |
| EOE |  | +0.127 (0.009) +13.5 | +0.137 (0.010) +13.7 | +0.151 (0.010) +15.7 | +0.150 (0.010) +14.6 |
| FDN |  | +0.084 (0.007) +11.4 | +0.109 (0.008) +13.2 | +0.105 (0.007) +14.4 | +0.124 (0.008) +15.1 |
| FIN |  | +0.085 (0.009) +9.7 | +0.098 (0.010) +9.9 | +0.119 (0.009) +13.7 | +0.125 (0.010) +12.6 |
| FRA |  | +0.279 (0.015) +18.2 | +0.300 (0.016) +18.4 | +0.306 (0.015) +20.1 | +0.317 (0.016) +19.6 |
| HOB | yes | +0.131 (0.010) +13.7 | +0.155 (0.011) +14.7 | +0.153 (0.010) +16.1 | +0.168 (0.011) +15.9 |
| KTK | yes | -0.111 (0.016) -6.9 | -0.129 (0.017) -7.4 | +0.003 (0.015) +0.2 | -0.004 (0.016) -0.2 |
| LTR |  | +0.058 (0.005) +11.3 | +0.054 (0.005) +10.0 | +0.080 (0.005) +16.0 | +0.058 (0.005) +10.7 |
| MSH | yes | +0.475 (0.017) +27.5 | +0.484 (0.018) +27.3 | +0.519 (0.017) +29.9 | +0.509 (0.018) +28.6 |
| NEO |  | +0.049 (0.005) +9.4 | +0.082 (0.006) +13.5 | +0.090 (0.005) +18.4 | +0.094 (0.006) +16.2 |
| OTJ |  | +0.445 (0.017) +25.4 | +0.427 (0.018) +23.6 | +0.502 (0.018) +28.4 | +0.484 (0.018) +26.5 |
| SNC |  | -0.011 (0.015) -0.7 | -0.019 (0.016) -1.2 | +0.103 (0.013) +7.8 | +0.092 (0.014) +6.8 |
| SOS |  | +0.177 (0.013) +13.4 | +0.181 (0.014) +12.9 | +0.231 (0.014) +17.0 | +0.234 (0.014) +16.3 |
| TDM |  | +0.375 (0.019) +19.7 | +0.371 (0.020) +18.4 | +0.469 (0.019) +24.4 | +0.469 (0.020) +23.1 |
| TLA |  | +0.232 (0.011) +20.2 | +0.266 (0.013) +20.5 | +0.269 (0.011) +23.4 | +0.285 (0.013) +22.1 |
| TMT | yes | +0.166 (0.010) +16.1 | +0.183 (0.011) +16.1 | +0.195 (0.010) +18.9 | +0.207 (0.011) +18.2 |

## E3, deliberately bad decks (headline pools)

Share of pools where the changed deck rates above the original: V on the builder's half; the deck score judge and C+_e on the grading half. Passes if V's share ≤ max(10%, 2 × the deck score judge's share); C+_e is shown, not used.

| V | 15 lands | 19 lands | weak filler | top-heavy |
|---|---|---|---|---|
| V0 | 1% (deck score 2%, C+_e 100%; n 6394) | 0% (deck score 0%, C+_e 0%; n 7500) | 0% (deck score 0%, C+_e 0%; n 6394) | 1% (deck score 2%, C+_e 2%; n 6192) |
| V2 | 64% (deck score 2%, C+_e 100%; n 6483) **fails** | 0% (deck score 0%, C+_e 0%; n 7500) | 0% (deck score 0%, C+_e 0%; n 6483) | 4% (deck score 2%, C+_e 2%; n 6279) |
| V3 | 95% (deck score 3%, C+_e 100%; n 6555) **fails** | 0% (deck score 0%, C+_e 0%; n 7500) | 0% (deck score 0%, C+_e 0%; n 6555) | 2% (deck score 2%, C+_e 2%; n 6370) |

## Rules

| rule | V2 | V3 |
|---|---|---|
| 1. 3 SEs on C_e and C+_e, 2 on D_e | yes | yes |
| 2. deck score judge's upper bound not below -0.05 | yes | yes |
| 3. C_e and C+_e one sign under all colorings | yes | yes |
| 4. no headline set below -0.05 on C_e or C+_e | no | yes |
| **confirmed** | no | **yes** |

V3 − V2: C_e +0.046 (0.001) +34.7, C+_e +0.036 (0.001) +24.8 (V3 goes forward at 3 SEs on both and a mean of 0.03 or more).

**Verdict:** only V3 confirmed. Goes forward: V3.

**E3 (safe to port as is):** fails for V3.
