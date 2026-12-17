# Readings with frozen judges

Head minus base, paired by draft, win-rate points (SE), z. n/a: the judge needs lands, which spells-only decks don't have.

| comparison | drafts | deck score judge | C | C+ | D |
|---|---|---|---|---|---|
| wiring - main | 9433 | +0.803 (0.018), +44.9 SE | +0.772 (0.023), +33.7 SE | n/a | +0.927 (0.028), +33.1 SE |
| gihwr-only - wiring | 9433 | -1.604 (0.025), -63.6 SE | -1.621 (0.028), -58.0 SE | n/a | -1.153 (0.034), -33.7 SE |
| no-offcolor - wiring | 4756 | -0.383 (0.021), -18.3 SE | -0.382 (0.026), -14.5 SE | n/a | -0.122 (0.029), -4.1 SE |
| no-offcolor-w2 - wiring | 4756 | -0.403 (0.023), -17.5 SE | -0.429 (0.028), -15.4 SE | n/a | -0.196 (0.031), -6.4 SE |
| no-onlane - wiring | 4756 | -0.018 (0.009), -1.9 SE | -0.008 (0.012), -0.7 SE | n/a | -0.002 (0.013), -0.2 SE |
| no-offcolor-onlane - wiring | 4756 | -0.517 (0.023), -22.4 SE | -0.536 (0.029), -18.7 SE | n/a | -0.208 (0.032), -6.6 SE |
| no-power - wiring | 4756 | -0.054 (0.015), -3.6 SE | -0.021 (0.019), -1.1 SE | n/a | -0.040 (0.022), -1.8 SE |
| land head - wiring | 9433 | -1.206 (0.018), -67.7 SE | -1.261 (0.022), -57.8 SE | n/a | -1.351 (0.026), -51.6 SE |
| flat-0.02 - wiring | 4756 | -0.002 (0.010), -0.3 SE | -0.012 (0.012), -1.0 SE | n/a | -0.034 (0.015), -2.3 SE |
| flat-0.10 - wiring | 4756 | +0.002 (0.009), +0.2 SE | -0.001 (0.012), -0.1 SE | n/a | -0.015 (0.014), -1.0 SE |
| flat-0.30 - wiring | 4756 | +0.012 (0.009), +1.4 SE | +0.043 (0.012), +3.7 SE | n/a | +0.049 (0.013), +3.7 SE |
| pips - wiring | 4756 | +0.002 (0.007), +0.2 SE | +0.003 (0.010), +0.3 SE | n/a | -0.003 (0.011), -0.3 SE |

## Reproduction of the earlier readings

| comparison | judge | earlier | now | difference |
|---|---|---|---|---|
| wiring - main | deck score | +0.802902 | +0.802902 | +0.00e+00 |
| wiring - main | C | +0.772343 | +0.772414 | +7.05e-05 |
| wiring - main | D | +0.927023 | +0.927022 | -1.53e-06 |
| gihwr-only - wiring | deck score | -1.604232 | -1.604232 | +0.00e+00 |
| gihwr-only - wiring | C | -1.616021 | -1.621303 | -5.28e-03 |
| gihwr-only - wiring | D | -1.152595 | -1.152987 | -3.92e-04 |
| no-offcolor - wiring | deck score | -0.383394 | -0.383394 | +0.00e+00 |
| no-offcolor - wiring | C | -0.382125 | -0.382035 | +8.98e-05 |
| no-offcolor - wiring | D | -0.120228 | -0.121886 | -1.66e-03 |
| no-offcolor-w2 - wiring | deck score | -0.402724 | -0.402724 | +0.00e+00 |
| no-offcolor-w2 - wiring | C | -0.428429 | -0.428820 | -3.90e-04 |
| no-offcolor-w2 - wiring | D | -0.195543 | -0.196335 | -7.92e-04 |
| no-onlane - wiring | deck score | -0.017794 | -0.017794 | +0.00e+00 |
| no-onlane - wiring | C | -0.007993 | -0.008042 | -4.95e-05 |
| no-onlane - wiring | D | -0.002128 | -0.002113 | +1.47e-05 |
| no-offcolor-onlane - wiring | deck score | -0.517024 | -0.517024 | +0.00e+00 |
| no-offcolor-onlane - wiring | C | -0.535367 | -0.536081 | -7.14e-04 |
| no-offcolor-onlane - wiring | D | -0.205864 | -0.207837 | -1.97e-03 |
| no-power - wiring | deck score | -0.054305 | -0.054305 | +0.00e+00 |
| no-power - wiring | C | -0.021008 | -0.021288 | -2.80e-04 |
| no-power - wiring | D | -0.039920 | -0.039911 | +8.15e-06 |
| land head - wiring | deck score | -1.206056 | -1.206056 | +0.00e+00 |
| land head - wiring | C | -1.260673 | -1.260607 | +6.60e-05 |
| land head - wiring | D | -1.351246 | -1.351193 | +5.37e-05 |
| flat-0.02 - wiring | deck score | -0.002443 | -0.002443 | +0.00e+00 |
| flat-0.02 - wiring | C | -0.011961 | -0.012101 | -1.40e-04 |
| flat-0.02 - wiring | D | -0.034221 | -0.034218 | +3.03e-06 |
| flat-0.10 - wiring | deck score | +0.001773 | +0.001773 | +0.00e+00 |
| flat-0.10 - wiring | C | -0.000649 | -0.000789 | -1.40e-04 |
| flat-0.10 - wiring | D | -0.014525 | -0.014522 | +3.03e-06 |
| flat-0.30 - wiring | deck score | +0.012421 | +0.012421 | +0.00e+00 |
| flat-0.30 - wiring | C | +0.043617 | +0.043393 | -2.24e-04 |
| flat-0.30 - wiring | D | +0.048999 | +0.049002 | +3.03e-06 |
| pips - wiring | deck score | +0.001532 | +0.001532 | +0.00e+00 |
| pips - wiring | C | +0.003300 | +0.003216 | -8.37e-05 |
| pips - wiring | D | -0.003148 | -0.003148 | -6.51e-18 |

All reproduce (tolerance 0.01 points).
