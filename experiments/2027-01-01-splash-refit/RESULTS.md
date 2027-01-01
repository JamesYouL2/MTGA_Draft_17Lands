# Results: the refitted splash charges, on new pools (2027-01-01)

Run [53198814905](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53198814905): 19 sets, about 37,000 players' pools and 9,400
of the app's, none used before. Every check passed.

## In short

- **Refit passes.** Suggest Deck's first deck gains +0.27 points of game win rate on luck and +0.12 on names, averaged over all players'
  pools, and is up in all 19 sets on both. It changes 11% of those decks, and a changed deck gains +2.4 and +1.1.
- **Everywhere passes too, and is no better than refit** (-0.003 on luck, +0.003 on names). Cutting the missing-fixer charge for three-color decks as
  well hardly matters, in the three-color sets either.
- **The gain is largest in the three-color sets**: +0.39 on luck and +0.34 on names over all players' pools in KTK, SNC and TDM.
- **The app's own pools hardly change** (1.2% of decks, +0.03 on luck, +0.01 on names).

## What the last run's write-up got wrong

It said missing fixers were where the app was furthest off. The charge is far off, but it almost never decides a deck: cutting it alone
(fixers) changes 0.2% of players' pools. **The gain comes from the two smaller cuts**, 1.5 to 1.1 for any splash and 0.4 to 0.3 for each
card. Splashes go from 3.7% of players' decks to 14.6%. Some of them replace decks with four or more off-color spells, which fall from 8.9%
to 6.8%.

## Do three-color sets have more fixing?

SNC does: 8.5 fixing cards in a player's pool, against 6.7 in the average set. TDM (6.5) and KTK (6.1) don't. FIN, TLA and TMT have more than SNC.

## What to offer

By the protocol: refit, after a check in simulated drafts that it does no harm. Everywhere ties with it and is the simpler change, three
numbers in the deck score's weights, where refit needs a second missing-fixer charge. So everywhere is the one to check. That choice is not
in the protocol.

## Limits

The pools are new, but names helped set these charges and then graded them, so its gain may be a little high. Luck didn't, and agrees.

## The full report


| check | passed | |
|---|---|---|
| every set is there (player) | yes | ok |
| at least 90% of the pools are read in every set (player) | yes | KTK 99.9% |
| random results read zero, with the right SE (luck) (player) | yes | mean z +0.04, spread 0.93, 152 deals |
| a deck without its three best spells reads worse by 3 SEs (luck) (player) | yes | -6.57 (0.36) |
| random results read zero, with the right SE (names) (player) | yes | mean z +0.11, spread 1.01, 190 deals |
| a deck without its three best spells reads worse by 3 SEs (names) (player) | yes | -5.81 (0.31) |
| random results read zero, with the right SE (facts) (player) | yes | mean z +0.02, spread 1.04, 380 deals |
| a deck without its three best spells reads worse by 3 SEs (facts) (player) | yes | -4.76 (0.28) |
| a mulligan costs 5 to 25 points (player) | yes | -16 to -13 |
| a stranded spell costs something in every half (player) | yes | -9.2 to -4.4 |
| at least 1000 pools in every set (player) | yes | TMT 1,881 |
| every set is there (app) | yes | ok |
| at least 90% of the pools are read in every set (app) | yes | BLB 100.0% |
| random results read zero, with the right SE (luck) (app) | yes | mean z +0.04, spread 0.90, 152 deals |
| a deck without its three best spells reads worse by 3 SEs (luck) (app) | yes | -7.08 (0.21) |
| random results read zero, with the right SE (names) (app) | yes | mean z +0.05, spread 1.01, 190 deals |
| a deck without its three best spells reads worse by 3 SEs (names) (app) | yes | -6.57 (0.19) |
| random results read zero, with the right SE (facts) (app) | yes | mean z -0.01, spread 1.02, 380 deals |
| a deck without its three best spells reads worse by 3 SEs (facts) (app) | yes | -5.19 (0.18) |
| a mulligan costs 5 to 25 points (app) | yes | -16 to -13 |
| a stranded spell costs something in every half (app) | yes | -9.2 to -4.4 |
| at least 300 pools in every set (app) | yes | SNC 478 |

**refit: PASSES**

**everywhere: PASSES**

**everywhere, three-color sets: PASSES**

### All sets

Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.

| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |
|---|---|---|---|---|---|---|---|---|
| refit - shipped | player's | 10.9% | +0.267 (0.023) | +0.119 (0.025) | +0.086 (0.022) | +2.45 | +1.09 | 19, 19 |
| refit - shipped | app's | 1.2% | +0.033 (0.009) | +0.006 (0.004) | +0.004 (0.002) | +2.71 | +0.52 | 17, 12 |
| everywhere - shipped | player's | 11.1% | +0.265 (0.023) | +0.122 (0.026) | +0.085 (0.022) | +2.38 | +1.09 | 19, 19 |
| everywhere - shipped | app's | 1.2% | +0.033 (0.008) | +0.007 (0.004) | +0.005 (0.002) | +2.69 | +0.56 | 17, 12 |
| everywhere - refit | player's | 0.5% | -0.003 (0.004) | +0.003 (0.002) | -0.001 (0.002) | -0.54 | +0.58 | 4, 7 |
| everywhere - refit | app's | 0.0% | +0.000 (0.001) | +0.001 (0.001) | +0.000 (0.000) | +1.56 | +2.98 | 1, 2 |
| fixers - shipped | player's | 0.2% | +0.004 (0.002) | +0.002 (0.002) | +0.001 (0.001) | +2.90 | +1.17 | 12, 8 |
| fixers - shipped | app's | 0.0% | +0.001 (0.001) | -0.000 (0.000) | -0.000 (0.000) | +8.64 | -0.74 | 1, 0 |
| refit - fixers | player's | 10.8% | +0.263 (0.022) | +0.117 (0.024) | +0.084 (0.021) | +2.45 | +1.09 | 19, 19 |
| refit - fixers | app's | 1.2% | +0.032 (0.008) | +0.006 (0.004) | +0.005 (0.002) | +2.63 | +0.53 | 17, 12 |

### Three-color sets

Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.

| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |
|---|---|---|---|---|---|---|---|---|
| refit - shipped | player's | 17.6% | +0.388 (0.064) | +0.337 (0.028) | +0.280 (0.023) | +2.20 | +1.91 | 3, 3 |
| refit - shipped | app's | 0.2% | +0.006 (0.006) | +0.003 (0.003) | +0.002 (0.002) | +3.07 | +1.57 | 1, 1 |
| everywhere - shipped | player's | 18.8% | +0.383 (0.059) | +0.352 (0.031) | +0.280 (0.027) | +2.04 | +1.87 | 3, 3 |
| everywhere - shipped | app's | 0.2% | +0.006 (0.006) | +0.003 (0.003) | +0.002 (0.002) | +3.07 | +1.57 | 1, 1 |
| everywhere - refit | player's | 2.1% | -0.005 (0.028) | +0.015 (0.014) | +0.000 (0.013) | -0.20 | +0.71 | 2, 3 |
| everywhere - refit | app's | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.000 (0.000) | +0.00 | +0.00 | 0, 0 |
| fixers - shipped | player's | 0.4% | +0.012 (0.011) | +0.012 (0.011) | +0.008 (0.008) | +2.86 | +2.81 | 2, 2 |
| fixers - shipped | app's | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.000 (0.000) | +0.00 | +0.00 | 0, 0 |
| refit - fixers | player's | 17.2% | +0.375 (0.062) | +0.325 (0.025) | +0.272 (0.022) | +2.18 | +1.88 | 3, 3 |
| refit - fixers | app's | 0.2% | +0.006 (0.006) | +0.003 (0.003) | +0.002 (0.002) | +3.07 | +1.57 | 1, 1 |


**Decks by spells outside the top two colors:**

| arm | pools | 1 to 3 | 4 or more |
|---|---|---|---|
| shipped | player's | 3.7% | 8.9% |
| shipped | app's | 0.1% | 0.0% |
| fixers | player's | 3.8% | 8.9% |
| fixers | app's | 0.1% | 0.0% |
| refit | player's | 14.6% | 6.8% |
| refit | app's | 1.3% | 0.0% |
| everywhere | player's | 14.2% | 7.3% |
| everywhere | app's | 1.3% | 0.1% |

**By set, players' pools** (fixers: fixing cards in a whole pool, and in its shipped deck):

| set | pools | fixers, pool | fixers, deck | refit changes | luck | names | everywhere changes | luck | names |
|---|---|---|---|---|---|---|---|---|---|
| BLB | 1,975 | 3.1 | 2.1 | 8.1% | +0.184 (0.023) | +0.074 (0.024) | 8.2% | +0.182 (0.024) | +0.071 (0.026) |
| DFT | 1,975 | 5.3 | 3.0 | 10.1% | +0.249 (0.026) | +0.062 (0.022) | 10.3% | +0.247 (0.026) | +0.060 (0.023) |
| DMU | 1,982 | 6.3 | 2.7 | 11.4% | +0.244 (0.027) | +0.181 (0.026) | 11.5% | +0.243 (0.027) | +0.201 (0.027) |
| DSK | 1,979 | 7.4 | 3.3 | 11.3% | +0.279 (0.026) | +0.064 (0.023) | 11.4% | +0.276 (0.026) | +0.066 (0.023) |
| EOE | 1,963 | 5.5 | 4.0 | 8.0% | +0.165 (0.021) | +0.052 (0.018) | 8.2% | +0.163 (0.022) | +0.060 (0.020) |
| FDN | 1,969 | 5.3 | 2.6 | 7.0% | +0.158 (0.022) | +0.039 (0.019) | 7.1% | +0.146 (0.024) | +0.031 (0.020) |
| FIN | 1,972 | 10.6 | 5.6 | 11.1% | +0.222 (0.024) | +0.058 (0.023) | 11.1% | +0.222 (0.024) | +0.058 (0.023) |
| FRA | 1,957 | 6.3 | 3.7 | 8.3% | +0.213 (0.030) | +0.074 (0.022) | 8.4% | +0.214 (0.030) | +0.073 (0.022) |
| HOB | 1,923 | 5.8 | 3.2 | 5.5% | +0.137 (0.021) | +0.011 (0.024) | 5.5% | +0.137 (0.021) | +0.011 (0.024) |
| KTK | 1,906 | 6.1 | 3.7 | 20.5% | +0.417 (0.048) | +0.375 (0.056) | 22.6% | +0.358 (0.066) | +0.385 (0.071) |
| LTR | 1,979 | 7.4 | 4.7 | 7.6% | +0.220 (0.026) | +0.072 (0.022) | 7.6% | +0.217 (0.026) | +0.072 (0.022) |
| MSH | 1,941 | 6.7 | 3.9 | 12.5% | +0.421 (0.042) | +0.146 (0.031) | 12.5% | +0.418 (0.042) | +0.143 (0.032) |
| NEO | 1,971 | 4.5 | 1.8 | 7.6% | +0.219 (0.025) | +0.049 (0.021) | 7.8% | +0.217 (0.026) | +0.048 (0.022) |
| OTJ | 1,983 | 7.9 | 4.7 | 13.8% | +0.418 (0.037) | +0.163 (0.029) | 13.9% | +0.418 (0.037) | +0.167 (0.030) |
| SNC | 1,978 | 8.5 | 5.4 | 19.5% | +0.482 (0.062) | +0.353 (0.042) | 20.2% | +0.495 (0.064) | +0.359 (0.043) |
| SOS | 1,977 | 6.8 | 4.5 | 15.4% | +0.308 (0.028) | +0.052 (0.029) | 15.6% | +0.303 (0.030) | +0.044 (0.030) |
| TDM | 1,975 | 6.5 | 3.7 | 13.0% | +0.265 (0.042) | +0.283 (0.037) | 13.7% | +0.296 (0.044) | +0.311 (0.039) |
| TLA | 1,971 | 9.4 | 4.4 | 9.4% | +0.289 (0.033) | +0.111 (0.024) | 9.4% | +0.289 (0.033) | +0.111 (0.024) |
| TMT | 1,881 | 8.7 | 4.4 | 7.0% | +0.190 (0.028) | +0.048 (0.029) | 7.0% | +0.188 (0.028) | +0.046 (0.030) |
