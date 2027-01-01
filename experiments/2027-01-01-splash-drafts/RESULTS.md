# Results: the lower splash charges, in simulated drafts (2027-01-01)

Run [53201129353](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53201129353): 19 sets, 1,000 new drafts each. Every check
passed. The report below was made from that run's artifacts on a local machine, with the run's own script, while its last job was queued.

## In short

- **No harm.** Over the 19 sets the lower charges (1.1 a splash, 0.3 a card, 0.36 a missing fixer) read +0.036 (SE 0.008) on luck and
  +0.012 (0.004) on names. Both 95% intervals are above zero, far inside the -0.10 bar.
- **Drafts hardly change.** About 1% of the final decks differ. Decks with one to three off-color spells go from 0.3% to 1.6%; decks with
  four or more stay at 0.1%.
- **No set reads clearly worse.** The lowest are FDN on names (-0.004, SE 0.007) and SNC on luck (-0.004, SE 0.012).

## What to offer

By the protocol: the PR, three numbers in the deck score's weights. The gain is in the decks Suggest Deck builds from players' pools
([+0.27 on luck, +0.12 on names](../2027-01-01-splash-refit/RESULTS.md)), not in the advisor's own drafts.

## Limits

The drafts are new, but the games that grade them are those of earlier runs, and names helped set the charges.

## The full report


| check | passed | |
|---|---|---|
| every set is there | yes | ok |
| at least 90% of the drafts are read in every set | yes | SNC 95.4% |
| random results read zero, with the right SE (facts) | yes | mean z +0.02, spread 1.00, 760 deals |
| win rate alone reads worse by 3 SEs over the sets (facts) | yes | -2.77 (0.27) |
| random results read zero, with the right SE (names) | yes | mean z +0.14, spread 1.07, 190 deals |
| win rate alone reads worse by 3 SEs over the sets (names) | yes | -2.81 (0.30) |
| random results read zero, with the right SE (luck) | yes | mean z +0.11, spread 1.01, 152 deals |
| worth by the luck of the draw rises with GIH WR (luck) | yes | +0.35 (0.00) a point |
| a mulligan costs 5 to 25 points | yes | -16 to -13 |
| a stranded spell costs something in every half | yes | -9.2 to -4.4 |

**The lower charges: NO HARM** (luck +0.036 (0.008), names +0.012 (0.004))

Decks by spells outside the top two colors:

| arm | none | 1 to 3 | 4 or more |
|---|---|---|---|
| shipped | 99.6% | 0.3% | 0.1% |
| everywhere | 98.3% | 1.6% | 0.1% |
| gihwr-only | 55.3% | 14.8% | 29.9% |

Points of game win rate (SE), mean of 19 sets. Facts, names and luck come from real results; the rest are the frozen judges.

| arms | decks differ | facts | facts, no player controls | names | names, no player controls | luck | deck score | C | C+ | D |
|---|---|---|---|---|---|---|---|---|---|---|
| gihwr-only - shipped | 100% | -2.775 (0.274) | -3.067 (0.305) | -2.815 (0.297) | -3.187 (0.351) | -2.415 (0.420) | -2.190 (0.169) | -1.662 (0.122) | -2.269 (0.162) | -1.580 (0.143) |
| everywhere - shipped | 1% | +0.009 (0.004) | +0.014 (0.004) | +0.012 (0.004) | +0.015 (0.004) | +0.036 (0.008) | -0.011 (0.003) | +0.007 (0.003) | -0.001 (0.003) | -0.000 (0.004) |

By set, facts; names; luck:

| set | decks | drafts read | gihwr-only - shipped | everywhere - shipped |
|---|---|---|---|---|
| BLB | 182,839 | 988 | -4.707 (0.226); -4.767 (0.254); -3.861 (0.212) | +0.001 (0.015); +0.039 (0.020); +0.111 (0.022) |
| DFT | 170,351 | 988 | -3.708 (0.257); -3.347 (0.291); -3.411 (0.265) | +0.008 (0.007); +0.012 (0.010); +0.037 (0.012) |
| DMU | 214,586 | 985 | -2.455 (0.154); -2.592 (0.188); -2.791 (0.179) | +0.026 (0.013); +0.027 (0.011); +0.031 (0.011) |
| DSK | 196,049 | 987 | -3.926 (0.261); -4.401 (0.291); -5.935 (0.276) | +0.017 (0.012); +0.012 (0.013); +0.062 (0.015) |
| EOE | 119,033 | 1000 | -3.556 (0.332); -3.192 (0.356); -4.041 (0.261) | -0.001 (0.005); +0.001 (0.005); +0.006 (0.004) |
| FDN | 155,805 | 991 | -4.453 (0.297); -4.583 (0.315); -5.445 (0.275) | -0.012 (0.008); -0.004 (0.007); +0.007 (0.008) |
| FIN | 158,889 | 1000 | -4.155 (0.344); -3.441 (0.371); -2.990 (0.318) | -0.006 (0.007); +0.001 (0.008); +0.039 (0.013) |
| FRA | 91,947 | 999 | -2.795 (0.268); -2.611 (0.300); -0.871 (0.348) | -0.000 (0.000); +0.000 (0.001); +0.003 (0.003) |
| HOB | 64,296 | 999 | -2.750 (0.322); -2.800 (0.359); -1.911 (0.256) | +0.003 (0.005); +0.009 (0.006); +0.032 (0.014) |
| KTK | 42,928 | 986 | -1.415 (0.546); -0.493 (0.616); -1.294 (0.689) | -0.000 (0.007); +0.009 (0.010); +0.022 (0.011) |
| LTR | 195,494 | 984 | -2.046 (0.156); -2.397 (0.195); -1.315 (0.176) | +0.009 (0.006); +0.000 (0.003); -0.000 (0.004) |
| MSH | 76,131 | 1000 | -1.635 (0.167); -2.048 (0.195); -0.457 (0.217) | +0.063 (0.022); +0.059 (0.023); +0.116 (0.029) |
| NEO | 128,041 | 989 | -2.361 (0.153); -3.256 (0.198); -3.169 (0.233) | +0.001 (0.007); +0.002 (0.011); +0.019 (0.013) |
| OTJ | 233,088 | 991 | -2.988 (0.158); -2.821 (0.193); -2.248 (0.208) | +0.005 (0.006); +0.011 (0.008); +0.047 (0.015) |
| SNC | 163,019 | 954 | -1.138 (0.191); -0.443 (0.246); +1.338 (0.311) | +0.002 (0.002); +0.002 (0.003); -0.004 (0.012) |
| SOS | 120,267 | 1000 | -3.768 (0.438); -4.517 (0.499); -3.736 (0.474) | +0.023 (0.014); +0.014 (0.014); +0.090 (0.019) |
| TDM | 114,743 | 1000 | -0.913 (0.167); -2.008 (0.215); -2.051 (0.225) | +0.011 (0.007); +0.009 (0.009); +0.012 (0.008) |
| TLA | 116,932 | 1000 | -2.992 (0.250); -3.025 (0.312); -1.853 (0.276) | +0.001 (0.002); -0.003 (0.004); +0.008 (0.006) |
| TMT | 35,101 | 1000 | -0.958 (0.432); -0.738 (0.485); +0.158 (0.403) | +0.012 (0.014); +0.017 (0.016); +0.046 (0.017) |

Mean facts of the decks:

| fact | shipped | everywhere | gihwr-only |
|---|---|---|---|
| score | 6.82 | 6.81 | 5.01 |
| creatures | 11.55 | 11.55 | 11.62 |
| removal | 6.37 | 6.38 | 6.43 |
| early | 7.94 | 7.95 | 7.73 |
| heavy | 2.86 | 2.86 | 2.84 |
| cmc_mean | 2.84 | 2.84 | 2.85 |
| q_mean | 0.53 | 0.54 | 0.61 |
| n_colors | 2.01 | 2.02 | 3.02 |
| off2_spells | 0.02 | 0.05 | 3.62 |
| lands | 17.01 | 17.01 | 17.26 |
| duals | 0.34 | 0.34 | 0.93 |
| W spells | 4.02 | 4.02 | 3.53 |
| U spells | 5.68 | 5.68 | 5.89 |
| B spells | 3.87 | 3.87 | 3.58 |
| R spells | 1.83 | 1.83 | 1.79 |
| G spells | 3.64 | 3.64 | 3.20 |
| gold spells | 2.62 | 2.63 | 3.72 |
| uncommon spells | 6.10 | 6.11 | 6.85 |
| rare spells | 1.25 | 1.26 | 1.63 |
