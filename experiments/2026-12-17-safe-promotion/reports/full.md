# Safe Core promotion: head (no promotion) vs base (4.36)

## P0 checks

Passed: every head has every set and passes K0; base and head build and show the same decks in every pool; head's first deck is base's top-rated deck (except where a label collision hides the top deck: 5 pools, {'DFT': 2, 'FDN': 1, 'HOB': 2}; or where two decks tie for the top rating: 3 pools, {'LTR': 1, 'OTJ': 1, 'SOS': 1}); base's fired promotions put Safe Core first.

## Readings (headline sets: BLB, DFT, DMU, DSK, EOE, FDN, FIN, FRA, LTR, MSH, NEO, OTJ, SNC, SOS, TDM, TLA; flagged: HOB, KTK, TMT)

First deck, head minus base, paired by pool, win-rate points (SE) z; color rule unless marked.

| reading | pools | deck score | C | C+ | D | C, C+ registered | C, C+ builder |
|---|---|---|---|---|---|---|---|
| head - base, all pools | 156319 | +0.074 (0.005) +16.3 | +0.108 (0.003) +40.5 | +0.075 (0.003) +27.3 | +0.111 (0.003) +40.3 | +0.11 (0.00) +40.5; +0.07 (0.00) +27.3 | +0.12 (0.00) +43.5; +0.09 (0.00) +30.6 |
| head - base, pools where the first deck changes | 10944 | +0.929 (0.091) +10.2 | +0.981 (0.043) +22.6 | +0.429 (0.047) +9.2 | +1.206 (0.045) +26.8 | +0.98 (0.04) +22.6; +0.43 (0.05) +9.2 | +1.08 (0.04) +24.8; +0.53 (0.05) +11.2 |
| gap3 - base, all pools | 156319 | +0.021 (0.002) +14.0 | +0.024 (0.001) +21.1 | +0.022 (0.001) +19.7 | +0.021 (0.001) +19.8 | +0.02 (0.00) +21.1; +0.02 (0.00) +19.7 | +0.03 (0.00) +21.6; +0.02 (0.00) +20.2 |
| gap3 - base, pools where the first deck changes | 776 | +5.162 (0.651) +7.9 | +3.898 (0.265) +14.7 | +3.505 (0.298) +11.7 | +3.701 (0.273) +13.5 | +3.90 (0.26) +14.7; +3.51 (0.30) +11.7 | +4.12 (0.27) +15.4; +3.73 (0.30) +12.4 |

The first deck changes in 7.0% of 156319 headline pools. Where it does, head's first deck is: is soup 79%, is a splash entry 20%, has 3+ rule colors 98%

Facts, head first − base first, where it changes: n_colors +1.98, off2_pips +7.76, off2_spells +6.77, src_short +2.66, src_off2 +5.69, lands -0.18, duals +1.72, basics -1.93, cmc_mean +0.08, q_mean +0.42, creatures -0.40, removal +0.94

Atypical first decks (same-pool K5): base 14.8%, head 15.3%

### By set (head − base, all pools)

| set | flagged | deck score | C | C+ | D |
|---|---|---|---|---|---|
| BLB |  | -0.014 (0.018) -0.8 | +0.002 (0.008) +0.2 | -0.019 (0.008) -2.3 | -0.007 (0.006) -1.1 |
| DFT |  | +0.057 (0.021) +2.8 | +0.070 (0.010) +6.8 | +0.038 (0.011) +3.5 | +0.037 (0.010) +3.8 |
| DMU |  | +0.008 (0.004) +2.3 | -0.017 (0.006) -3.1 | -0.031 (0.006) -5.1 | +0.026 (0.008) +3.2 |
| DSK |  | -0.033 (0.021) -1.6 | +0.029 (0.010) +2.8 | -0.010 (0.010) -0.9 | +0.020 (0.009) +2.2 |
| EOE |  | +0.033 (0.014) +2.5 | +0.028 (0.006) +4.7 | +0.009 (0.006) +1.5 | +0.056 (0.007) +7.5 |
| FDN |  | +0.035 (0.010) +3.6 | +0.007 (0.004) +1.8 | -0.005 (0.005) -1.0 | +0.022 (0.005) +4.3 |
| FIN |  | +0.126 (0.015) +8.5 | +0.031 (0.007) +4.3 | +0.011 (0.008) +1.4 | +0.099 (0.009) +11.1 |
| FRA |  | +0.102 (0.017) +6.0 | +0.090 (0.010) +9.4 | +0.055 (0.010) +5.7 | +0.106 (0.011) +9.9 |
| HOB | yes | +0.012 (0.008) +1.5 | +0.002 (0.004) +0.5 | -0.009 (0.005) -2.0 | +0.004 (0.004) +0.9 |
| KTK | yes | -0.006 (0.010) -0.6 | +0.614 (0.018) +33.9 | +0.585 (0.018) +31.7 | +0.405 (0.017) +24.3 |
| LTR |  | +0.043 (0.003) +12.4 | +0.030 (0.005) +6.2 | -0.013 (0.005) -2.4 | +0.056 (0.007) +8.4 |
| MSH |  | -0.029 (0.030) -1.0 | +0.025 (0.014) +1.7 | -0.012 (0.015) -0.8 | +0.025 (0.014) +1.8 |
| NEO |  | +0.009 (0.004) +2.3 | +0.005 (0.003) +1.6 | -0.006 (0.003) -1.6 | +0.010 (0.005) +2.1 |
| OTJ |  | +0.030 (0.028) +1.1 | +0.070 (0.013) +5.3 | +0.037 (0.014) +2.7 | +0.072 (0.012) +5.9 |
| SNC |  | +0.163 (0.008) +20.5 | +0.494 (0.016) +31.3 | +0.390 (0.015) +26.0 | +0.371 (0.016) +23.6 |
| SOS |  | +0.379 (0.028) +13.5 | +0.144 (0.013) +11.1 | +0.077 (0.014) +5.6 | +0.298 (0.016) +18.5 |
| TDM |  | +0.229 (0.021) +10.9 | +0.678 (0.021) +32.5 | +0.655 (0.021) +30.8 | +0.564 (0.021) +27.0 |
| TLA |  | +0.035 (0.015) +2.3 | +0.039 (0.007) +5.8 | +0.021 (0.007) +3.0 | +0.026 (0.007) +3.8 |
| TMT | yes | +0.082 (0.014) +6.0 | +0.002 (0.007) +0.3 | -0.040 (0.008) -5.3 | +0.060 (0.008) +7.5 |

## Rule

- lower bounds above -0.05 (all judges): True
- C, C+ above -0.05 under every coloring: True
- no headline set below -0.05 on C or C+: True
- a judge clearly worse (fail): False
- improvement (3 SEs on C and C+): True
- verdict: remove the promotion
