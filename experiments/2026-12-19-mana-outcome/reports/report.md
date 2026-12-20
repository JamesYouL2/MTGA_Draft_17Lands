# Do better lands win more? The outcome check of the protected land search

## Checks

| check | | |
|---|---|---|
| every shard of every set is here | yes | missing: [] |
| 250,000 to 370,000 decks | yes | 315,267 |
| no deck twice | yes | 0 |
| at most 5% skipped in any set | yes | 0.00% in TMT |
| lands read as in the power run | yes | 746 decks in both, largest difference 0 |

315,267 decks with three or more colors, 1,383,055 games. The search changes the lands of 68%; mean shortfall 0.86 points of payable share.

## The gain, in points of game win rate

**+0.165 (SE 0.067; 95% +0.033 to +0.297), bar 0.2: fail: undecided**

## Could it be the players?

Players whose lands are better by what the search adds have an overall win rate +0.434 points (0.022) higher, with the same spells. The gain above already holds that win rate fixed.

## Other ways to read it (no part in the verdict)

| reading | gain (SE) |
|---|---|
| without the player controls | +0.503 (0.069) |
| without the ceiling control | +0.102 (0.067) |
| on turn-3 castability | +0.051 (0.036) |

| shortfall | decks | win rate less expected (SE), against no shortfall |
|---|---|---|
| none | 106,287 | 0 |
| under none (lands better than the search's) | 7,340 | +0.24 (0.27) |
| 0 to 1 | 99,484 | -0.21 (0.10) |
| 1 to 3 | 83,663 | -0.21 (0.11) |
| 3 and more | 18,493 | -0.41 (0.19) |

| set | decks | gain (SE) | gain without this set |
|---|---|---|---|
| BLB | 9,575 | +0.11 (0.36) | +0.160 |
| DFT | 18,599 | +0.92 (0.43) | +0.155 |
| DMU | 34,165 | -0.14 (0.17) | +0.228 |
| DSK | 18,453 | +1.35 (0.47) | +0.142 |
| EOE | 9,264 | -0.12 (0.44) | +0.174 |
| FDN | 9,954 | +1.03 (0.45) | +0.149 |
| FIN | 16,824 | +0.45 (0.28) | +0.150 |
| FRA | 13,610 | +1.76 (0.50) | +0.132 |
| HOB | 3,788 | +1.64 (1.32) | +0.160 |
| KTK | 10,682 | +0.93 (0.60) | +0.163 |
| LTR | 18,444 | -0.08 (0.19) | +0.198 |
| MSH | 10,020 | -0.01 (0.32) | +0.186 |
| NEO | 11,400 | +0.78 (0.36) | +0.150 |
| OTJ | 38,018 | +0.02 (0.16) | +0.215 |
| SNC | 35,740 | +1.10 (0.30) | +0.140 |
| SOS | 14,743 | +0.31 (0.30) | +0.169 |
| TDM | 26,438 | +1.02 (0.34) | +0.134 |
| TLA | 12,416 | -0.22 (0.30) | +0.198 |
| TMT | 3,134 | +1.34 (0.77) | +0.160 |
