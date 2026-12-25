# Do game results back a creature term in the deck score?

| check | passed | |
|---|---|---|
| every set is there | yes | ok |
| the simulated drafts passed their checks and have power | yes |  |
| C reads the decks as in the simulated drafts' report (roles, within 0.10) | yes | +0.292, +0.286 |
| C reads the decks as in the simulated drafts' report (creatures, within 0.10) | yes | -0.037, -0.037 |
| random results read zero, with the right SE (facts) | yes | mean z +0.04, spread 1.02, 300 deals |
| gihwr-only reads worse by 3 SEs (facts) | yes | -2.372 (0.242) |
| random results read zero, with the right SE (judges) | yes | mean z +0.01, spread 1.06, 300 deals |
| gihwr-only reads worse by 3 SEs (judges) | yes | -1.643 (0.184) |

15 sets with 20,000 fresh decks or more: 1,316,652 decks, 6,491,936 games. Points of game win rate (SE, sets as a sample), head less base.

| head | C says | D says | results on the facts | without player controls | results on the judges | without player controls | verdict | guards |
|---|---|---|---|---|---|---|---|---|
| roles | +0.254 | -0.104 | +0.022 (0.205) | -0.184 (0.232) | -0.020 (0.090) | -0.197 (0.104) | not settled | pass |
| creatures | -0.017 | -0.149 | -0.063 (0.156) | -0.187 (0.173) | -0.135 (0.043) | -0.201 (0.046) | not settled | **fail** |
| gihwr-only | -1.781 | -1.431 | -2.372 (0.242) | -2.592 (0.243) | -1.643 (0.184) | -2.105 (0.201) | known worse | - |

**Verdict: no port**

| set | fresh decks | roles, facts | roles, judges | creatures, facts | creatures, judges |
|---|---|---|---|---|---|
| BLB | 112,220 | -0.077 (0.098) | +0.288 (0.062) | -0.509 (0.095) | -0.054 (0.055) |
| DFT | 99,037 | +0.311 (0.108) | +0.244 (0.061) | -0.102 (0.093) | -0.042 (0.059) |
| DMU | 140,620 | -0.204 (0.120) | -0.340 (0.073) | -0.155 (0.092) | -0.341 (0.063) |
| DSK | 125,299 | +0.582 (0.141) | +0.038 (0.084) | +0.263 (0.109) | -0.064 (0.073) |
| EOE | 51,825 | +0.126 (0.150) | -0.183 (0.073) | -0.220 (0.139) | -0.096 (0.068) |
| FDN | 85,995 | -0.615 (0.159) | -0.471 (0.074) | -0.705 (0.120) | -0.290 (0.069) |
| FIN | 89,287 | -0.569 (0.131) | -0.260 (0.090) | -0.359 (0.093) | -0.348 (0.072) |
| FRA | 28,607 | -1.582 (0.292) | -0.716 (0.129) | -1.034 (0.223) | -0.412 (0.089) |
| HOB | 6,705 | left out | left out | left out | left out |
| KTK | 0 | left out | left out | left out | left out |
| LTR | 122,407 | +0.725 (0.133) | -0.023 (0.104) | +0.893 (0.092) | -0.203 (0.078) |
| MSH | 16,025 | left out | left out | left out | left out |
| NEO | 57,516 | +0.385 (0.146) | +0.605 (0.080) | -0.104 (0.133) | -0.046 (0.069) |
| OTJ | 159,852 | -0.165 (0.138) | +0.243 (0.072) | -0.214 (0.086) | +0.100 (0.055) |
| SNC | 91,298 | +2.041 (0.218) | +0.305 (0.086) | +1.470 (0.179) | +0.047 (0.076) |
| SOS | 54,185 | -0.468 (0.171) | -0.237 (0.101) | -0.218 (0.125) | -0.058 (0.086) |
| TDM | 48,476 | -0.091 (0.246) | -0.007 (0.079) | +0.083 (0.166) | -0.293 (0.060) |
| TLA | 50,028 | -0.063 (0.200) | +0.221 (0.074) | -0.030 (0.162) | +0.074 (0.064) |
| TMT | 0 | left out | left out | left out | left out |
