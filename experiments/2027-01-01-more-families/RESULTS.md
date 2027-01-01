# Results: more three-color families in Suggest Deck (2027-01-01)

Run [53210621773](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53210621773): 19 sets, about 38,000 players' pools and 19,000 of the
app's, none of the players' used before. Every check passed.

## In short

- **Both versions pass, and by the protocol the offer is "all"**: the lower splash charges, and a deck for each of the ten three-color families.
- **In KTK, SNC and TDM** the families' decks add +0.46 points of game win rate on luck and +0.47 on names to what the lower charges gain, over all
  players' pools. With the charges that is +0.85 and +0.79 over the shipped app.
- **In the other 16 sets** they add next to nothing (+0.05, +0.01) and do no harm.
- **Three-color decks go from 5% of players' pools to 21%** in the three-color sets. Decks of four or five colors fall from 27% to 16%.
- **The app's own pools gain nothing** (-0.00 on luck, -0.02 on names). It drafts two colors, so its pools have no three-color deck to find.

## All ten families, or only the frequent ones?

On players' pools they are the same (+0.04 on luck, +0.01 on names for all). On the app's pools, all changes 7% of decks, for the worse by a hair
(-0.016 on names over every pool). Those are probably not three-color decks: a family's deck that uses two of its colors is a pair's deck, built with less regard for
how cards fit the pair, and it can edge out the app's own. **A port should keep a family's deck only if it uses all three colors.** The test of
the advisor's picks (branch exp/three-color-picks) does that. It hasn't been measured on pools.

## Limits

- The pools are new, the graders are those of the last tests. Names learned three colors from players who chose them.
- This is about decks. The advisor values cards by the same list of decks, which the test of its picks covers.

## The full report


| check | passed | |
|---|---|---|
| every set is there (player) | yes | ok |
| at least 90% of the pools are read in every set (player) | yes | KTK 99.9% |
| random results read zero, with the right SE (luck) (player) | yes | mean z +0.04, spread 0.92, 152 deals |
| a deck without its three best spells reads worse by 3 SEs (luck) (player) | yes | -6.56 (0.36) |
| random results read zero, with the right SE (names) (player) | yes | mean z +0.11, spread 1.01, 190 deals |
| a deck without its three best spells reads worse by 3 SEs (names) (player) | yes | -5.79 (0.31) |
| random results read zero, with the right SE (facts) (player) | yes | mean z +0.01, spread 1.05, 380 deals |
| a deck without its three best spells reads worse by 3 SEs (facts) (player) | yes | -4.74 (0.28) |
| a mulligan costs 5 to 25 points (player) | yes | -16 to -13 |
| a stranded spell costs something in every half (player) | yes | -9.2 to -4.4 |
| at least 1000 pools in every set (player) | yes | KTK 1,997 |
| every set is there (app) | yes | ok |
| at least 90% of the pools are read in every set (app) | yes | BLB 100.0% |
| random results read zero, with the right SE (luck) (app) | yes | mean z +0.03, spread 0.90, 152 deals |
| a deck without its three best spells reads worse by 3 SEs (luck) (app) | yes | -7.12 (0.23) |
| random results read zero, with the right SE (names) (app) | yes | mean z +0.04, spread 1.00, 190 deals |
| a deck without its three best spells reads worse by 3 SEs (names) (app) | yes | -6.60 (0.20) |
| random results read zero, with the right SE (facts) (app) | yes | mean z -0.01, spread 1.03, 380 deals |
| a deck without its three best spells reads worse by 3 SEs (facts) (app) | yes | -5.21 (0.20) |
| a mulligan costs 5 to 25 points (app) | yes | -16 to -13 |
| a stranded spell costs something in every half (app) | yes | -9.2 to -4.4 |
| at least 300 pools in every set (app) | yes | SNC 954 |

**all: PASSES**

**frequent: PASSES**

**offer: all**

## KTK, SNC and TDM

Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.

| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |
|---|---|---|---|---|---|---|---|---|
| all - charges | player's | 20.4% | +0.463 (0.025) | +0.467 (0.028) | +0.411 (0.026) | +2.27 | +2.29 | 3, 3 |
| all - charges | app's | 8.2% | +0.019 (0.011) | -0.026 (0.009) | -0.011 (0.006) | +0.23 | -0.32 | 3, 1 |
| frequent - charges | player's | 18.8% | +0.457 (0.025) | +0.466 (0.028) | +0.415 (0.026) | +2.43 | +2.48 | 3, 3 |
| frequent - charges | app's | 4.7% | +0.010 (0.007) | -0.013 (0.006) | -0.002 (0.004) | +0.21 | -0.28 | 3, 1 |
| all - frequent | player's | 1.6% | +0.006 (0.002) | +0.000 (0.002) | -0.003 (0.002) | +0.35 | +0.01 | 3, 2 |
| all - frequent | app's | 3.7% | +0.009 (0.005) | -0.013 (0.004) | -0.009 (0.003) | +0.24 | -0.35 | 3, 0 |
| builder - charges | player's | 16.3% | +0.587 (0.027) | +0.374 (0.030) | +0.341 (0.028) | +3.61 | +2.30 | 3, 3 |
| builder - charges | app's | 0.0% | +0.000 (0.000) | -0.000 (0.000) | +0.000 (0.000) | +0.78 | -0.76 | 1, 0 |
| all - builder | player's | 20.8% | -0.124 (0.015) | +0.092 (0.019) | +0.071 (0.018) | -0.60 | +0.44 | 1, 3 |
| all - builder | app's | 8.2% | +0.019 (0.011) | -0.026 (0.009) | -0.011 (0.006) | +0.23 | -0.31 | 3, 1 |
| charges - shipped | player's | 18.9% | +0.384 (0.032) | +0.323 (0.030) | +0.260 (0.027) | +2.03 | +1.71 | 3, 3 |
| charges - shipped | app's | 0.5% | +0.008 (0.006) | +0.006 (0.004) | +0.002 (0.003) | +1.62 | +1.22 | 2, 3 |
| all - shipped | player's | 33.1% | +0.847 (0.040) | +0.790 (0.039) | +0.671 (0.035) | +2.56 | +2.39 | 3, 3 |
| all - shipped | app's | 8.6% | +0.026 (0.012) | -0.020 (0.010) | -0.008 (0.007) | +0.31 | -0.23 | 3, 1 |
| frequent - shipped | player's | 31.5% | +0.841 (0.040) | +0.790 (0.039) | +0.674 (0.035) | +2.67 | +2.50 | 3, 3 |
| frequent - shipped | app's | 5.2% | +0.018 (0.009) | -0.007 (0.008) | +0.000 (0.005) | +0.34 | -0.14 | 3, 1 |

| decks, players' pools | two colors | splash | three colors | four or five |
|---|---|---|---|---|
| shipped | 60.5% | 7.5% | 5.0% | 27.0% |
| charges | 48.4% | 23.6% | 4.1% | 23.9% |
| frequent | 46.5% | 16.6% | 21.1% | 15.9% |
| all | 46.5% | 16.6% | 21.2% | 15.8% |
| builder | 46.6% | 17.3% | 19.8% | 16.3% |

## The other 16 sets

Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.

| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |
|---|---|---|---|---|---|---|---|---|
| all - charges | player's | 8.6% | +0.051 (0.011) | +0.010 (0.007) | +0.003 (0.005) | +0.60 | +0.12 | 14, 9 |
| all - charges | app's | 7.3% | -0.004 (0.003) | -0.017 (0.003) | -0.021 (0.004) | -0.06 | -0.23 | 5, 1 |
| frequent - charges | player's | 0.5% | +0.010 (0.004) | +0.005 (0.003) | +0.004 (0.002) | +1.86 | +0.90 | 4, 4 |
| frequent - charges | app's | 0.3% | -0.001 (0.000) | -0.001 (0.000) | -0.001 (0.000) | -0.23 | -0.20 | 1, 1 |
| all - frequent | player's | 8.1% | +0.042 (0.009) | +0.006 (0.006) | -0.001 (0.004) | +0.52 | +0.07 | 14, 8 |
| all - frequent | app's | 7.0% | -0.004 (0.003) | -0.016 (0.003) | -0.020 (0.004) | -0.05 | -0.23 | 5, 1 |
| builder - charges | player's | 2.0% | +0.072 (0.012) | +0.019 (0.006) | +0.011 (0.005) | +3.71 | +0.98 | 16, 11 |
| builder - charges | app's | 0.1% | +0.002 (0.001) | -0.001 (0.001) | -0.001 (0.001) | +1.52 | -0.99 | 6, 3 |
| all - builder | player's | 8.7% | -0.021 (0.004) | -0.009 (0.003) | -0.008 (0.003) | -0.24 | -0.10 | 1, 3 |
| all - builder | app's | 7.3% | -0.006 (0.004) | -0.016 (0.003) | -0.020 (0.005) | -0.08 | -0.22 | 4, 1 |
| charges - shipped | player's | 9.8% | +0.233 (0.022) | +0.067 (0.014) | +0.034 (0.011) | +2.39 | +0.69 | 16, 14 |
| charges - shipped | app's | 1.3% | +0.035 (0.008) | +0.009 (0.004) | +0.005 (0.003) | +2.67 | +0.68 | 15, 13 |
| all - shipped | player's | 17.4% | +0.285 (0.028) | +0.077 (0.018) | +0.037 (0.014) | +1.64 | +0.45 | 16, 14 |
| all - shipped | app's | 8.6% | +0.030 (0.008) | -0.008 (0.004) | -0.015 (0.006) | +0.35 | -0.09 | 14, 4 |
| frequent - shipped | player's | 10.1% | +0.243 (0.022) | +0.072 (0.014) | +0.038 (0.011) | +2.40 | +0.71 | 16, 14 |
| frequent - shipped | app's | 1.6% | +0.034 (0.008) | +0.008 (0.004) | +0.005 (0.003) | +2.15 | +0.52 | 15, 12 |

| decks, players' pools | two colors | splash | three colors | four or five |
|---|---|---|---|---|
| shipped | 92.4% | 3.1% | 0.8% | 3.8% |
| charges | 84.1% | 12.6% | 0.5% | 2.9% |
| frequent | 84.0% | 12.4% | 0.8% | 2.8% |
| all | 83.6% | 11.4% | 2.6% | 2.3% |
| builder | 83.7% | 11.6% | 2.4% | 2.4% |

## All sets

Points of game win rate (SE), mean of the sets, over every pool and for each changed deck.

| arms | pools | changed | luck | names | facts | a changed deck: luck | names | sets up on luck, names |
|---|---|---|---|---|---|---|---|---|
| all - charges | player's | 10.5% | +0.116 (0.038) | +0.082 (0.044) | +0.067 (0.040) | +1.11 | +0.79 | 17, 12 |
| all - charges | app's | 7.5% | -0.001 (0.004) | -0.018 (0.003) | -0.019 (0.004) | -0.01 | -0.25 | 8, 2 |
| frequent - charges | player's | 3.4% | +0.080 (0.041) | +0.078 (0.044) | +0.069 (0.040) | +2.36 | +2.28 | 7, 7 |
| frequent - charges | app's | 1.0% | +0.001 (0.001) | -0.003 (0.002) | -0.001 (0.001) | +0.10 | -0.26 | 4, 2 |
| all - frequent | player's | 7.1% | +0.036 (0.008) | +0.005 (0.005) | -0.001 (0.004) | +0.51 | +0.07 | 17, 10 |
| all - frequent | app's | 6.5% | -0.002 (0.003) | -0.016 (0.003) | -0.018 (0.004) | -0.03 | -0.24 | 8, 1 |
| builder - charges | player's | 4.2% | +0.154 (0.050) | +0.075 (0.035) | +0.063 (0.034) | +3.65 | +1.79 | 19, 14 |
| builder - charges | app's | 0.1% | +0.001 (0.001) | -0.001 (0.001) | -0.001 (0.001) | +1.48 | -0.98 | 7, 3 |
| all - builder | player's | 10.6% | -0.037 (0.016) | +0.007 (0.009) | +0.005 (0.007) | -0.35 | +0.07 | 2, 6 |
| all - builder | app's | 7.5% | -0.002 (0.004) | -0.017 (0.003) | -0.018 (0.004) | -0.03 | -0.23 | 7, 2 |
| charges - shipped | player's | 11.2% | +0.257 (0.023) | +0.107 (0.025) | +0.070 (0.022) | +2.29 | +0.96 | 19, 17 |
| charges - shipped | app's | 1.2% | +0.030 (0.007) | +0.008 (0.003) | +0.005 (0.003) | +2.60 | +0.72 | 17, 16 |
| all - shipped | player's | 19.9% | +0.374 (0.056) | +0.190 (0.066) | +0.137 (0.059) | +1.88 | +0.96 | 19, 17 |
| all - shipped | app's | 8.6% | +0.030 (0.007) | -0.010 (0.004) | -0.014 (0.005) | +0.34 | -0.12 | 17, 5 |
| frequent - shipped | player's | 13.5% | +0.337 (0.056) | +0.185 (0.066) | +0.138 (0.059) | +2.50 | +1.37 | 19, 17 |
| frequent - shipped | app's | 2.1% | +0.031 (0.007) | +0.006 (0.003) | +0.004 (0.003) | +1.47 | +0.27 | 18, 13 |

| decks, players' pools | two colors | splash | three colors | four or five |
|---|---|---|---|---|
| shipped | 87.3% | 3.8% | 1.5% | 7.4% |
| charges | 78.4% | 14.3% | 1.1% | 6.2% |
| frequent | 78.1% | 13.0% | 4.0% | 4.9% |
| all | 77.8% | 12.2% | 5.6% | 4.4% |
| builder | 77.8% | 12.5% | 5.1% | 4.6% |

## By set, players' pools

| set | pools | all changes | luck | names | frequent changes | luck | names | all less shipped: luck | names |
|---|---|---|---|---|---|---|---|---|---|
| BLB | 2,000 | 7.8% | -0.015 (0.011) | -0.004 (0.012) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.185 (0.030) | +0.055 (0.030) |
| DFT | 2,000 | 7.5% | +0.060 (0.015) | +0.038 (0.015) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.301 (0.031) | +0.084 (0.027) |
| DMU | 2,000 | 9.9% | +0.105 (0.019) | +0.043 (0.018) | 1.8% | +0.036 (0.010) | +0.008 (0.009) | +0.285 (0.030) | +0.200 (0.030) |
| DSK | 2,000 | 8.1% | +0.017 (0.016) | -0.011 (0.013) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.371 (0.035) | +0.077 (0.029) |
| EOE | 2,000 | 7.4% | +0.030 (0.009) | -0.009 (0.008) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.172 (0.023) | +0.047 (0.020) |
| FDN | 2,000 | 7.7% | +0.010 (0.010) | -0.017 (0.008) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.139 (0.023) | -0.022 (0.020) |
| FIN | 2,000 | 11.0% | +0.098 (0.018) | +0.043 (0.016) | 2.6% | +0.053 (0.012) | +0.040 (0.011) | +0.341 (0.033) | +0.110 (0.028) |
| FRA | 2,000 | 9.8% | +0.107 (0.024) | +0.055 (0.016) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.358 (0.040) | +0.184 (0.028) |
| HOB | 2,000 | 8.9% | -0.004 (0.011) | -0.023 (0.012) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.133 (0.025) | -0.001 (0.027) |
| KTK | 1,997 | 27.6% | +0.600 (0.052) | +0.746 (0.071) | 26.7% | +0.595 (0.052) | +0.745 (0.070) | +0.959 (0.083) | +1.088 (0.094) |
| LTR | 2,000 | 8.2% | +0.015 (0.012) | +0.005 (0.013) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.196 (0.026) | +0.054 (0.023) |
| MSH | 2,000 | 6.8% | +0.054 (0.015) | +0.004 (0.011) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.446 (0.043) | +0.150 (0.030) |
| NEO | 2,000 | 6.9% | +0.018 (0.010) | -0.019 (0.008) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.209 (0.029) | +0.006 (0.023) |
| OTJ | 2,000 | 7.8% | +0.100 (0.018) | +0.035 (0.014) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.493 (0.040) | +0.182 (0.033) |
| SNC | 1,999 | 18.1% | +0.498 (0.044) | +0.345 (0.034) | 16.3% | +0.492 (0.043) | +0.349 (0.033) | +0.944 (0.068) | +0.671 (0.050) |
| SOS | 2,000 | 10.7% | +0.113 (0.021) | +0.036 (0.017) | 1.9% | +0.033 (0.009) | +0.015 (0.008) | +0.358 (0.035) | +0.018 (0.035) |
| TDM | 2,000 | 15.4% | +0.290 (0.035) | +0.308 (0.034) | 13.4% | +0.285 (0.034) | +0.306 (0.034) | +0.638 (0.055) | +0.611 (0.052) |
| TLA | 2,000 | 9.5% | +0.070 (0.021) | -0.016 (0.014) | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.387 (0.040) | +0.084 (0.028) |
| TMT | 2,000 | 9.4% | +0.043 (0.021) | +0.004 (0.019) | 1.8% | +0.031 (0.011) | +0.011 (0.008) | +0.183 (0.034) | +0.009 (0.032) |
