# Results: when a third color pays (2027-01-01)

Run [53205195264](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53205195264): 19 sets, about 37,000 players' pools and 9,400 of the
app's. Every check passed.

## In short

- **The rule learned from the other sets is confirmed in KTK and TDM, and does no harm in the other 16 sets.** It builds three colors in 17% of KTK's
  players' pools and 13% of TDM's. A deck it changes gains 3.0 and 3.6 points of game win rate on names, 6.2 and 7.2 on luck. Over every
  players' pool that is +0.51 and +0.45 on names, +1.07 and +0.91 on luck.
- **The rule designed on SNC alone is confirmed in KTK and TDM too, but does harm elsewhere** (-0.17 on names in the other 16 sets). From five
  families it learned the strength of a family with the wrong sign.
- **The price**: with 3 or more fixing cards, the cards of a three-color deck must add about 17 points of GIH WR in all on names, 0.75 a spell, and 3 to 4
  on luck at 0.7. With 0 to 2 fixing cards, 23 and 7.
- **Family strength counts, but less than the cards.** A point of win rate on 17Lands over the pair is worth about what 1.6 points of GIH WR are
  (names). In KTK and TDM several families pay, not only the best one.
- The app's own pools hardly change (0.7% in the other 16 sets, none in SNC and TDM).

By the protocol: offer three-color decks by the others rule in Suggest Deck, and a drafting test of it for the advisor.

## When Suggest Deck already builds three colors or more

It does in 47% of KTK's players' pools, 26% of SNC's and 25% of TDM's. The best two-color deck of those pools is 5 to 8 points worse on names. But
most of these decks are not three colors: Suggest Deck builds them of the 23 best cards of any colors, and in KTK 60% of them have five. Against
the pool's best three-color deck (looked at after the run), they are worse in KTK (by 1.0 on names, 0.7 on luck), about even in SNC (0.2, -0.9) and better in TDM (-1.1, -2.5).

## Afterwards (not registered): is the charge wrong, or are the decks never tried?

Suggest Deck tries no three-color family, only the 23 best cards of any colors. Here it was given the three families' decks as well, and picked by
its own deck score, with no new rule:

| set | changed | luck | names | the rule's names |
|---|---|---|---|---|
| KTK | 12.9% | +0.71 | +0.32 | +0.51 |
| TDM | 6.3% | +0.40 | +0.22 | +0.45 |
| SNC | 8.8% | +0.60 | +0.25 | +0.68 |
| DMU | 3.4% | +0.15 | +0.10 | |
| TMT | 1.8% | +0.09 | +0.02 | |

Over every players' pool, in points. So **trying more three-color decks gets about half of the gain with the charges as they are**. With the lower splash charges it reads
about the same (+0.38, +0.22, +0.21, +0.09, +0.02).

## Limits

- The shipped decks here have today's splash charges. Some pools that gain from a third color also gain from the lower charges, so the two gains don't add up in full.
- FRA's families win as much as its pairs on 17Lands, but the rule gains less there (+0.18 on names) than in the three-color sets.
- Players' pools only: who drafts three colors has picked for them.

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

**design, in KTK and TDM: CONFIRMED**

**design, no harm in the other 16 sets: NO**

**others, in KTK and TDM: CONFIRMED**

**others, no harm in the other 16 sets: YES**

### The rules' decks less Suggest Deck's

Points of game win rate (SE) over every pool, then for each deck the rule changes.

| rule | set | pools | changed | luck | names | facts | a changed deck: luck | names |
|---|---|---|---|---|---|---|---|---|
| design | SNC | player's | 38.3% | +2.402 (0.113) | +0.786 (0.094) | +0.304 (0.086) | +6.28 | +2.05 |
| design | SNC | app's | 0.8% | +0.019 (0.012) | -0.021 (0.014) | -0.024 (0.013) | +2.26 | -2.49 |
| design | KTK | player's | 28.4% | +1.526 (0.129) | +0.652 (0.116) | +0.461 (0.109) | +5.38 | +2.30 |
| design | KTK | app's | 3.5% | +0.123 (0.040) | -0.007 (0.028) | -0.040 (0.026) | +3.47 | -0.20 |
| design | TDM | player's | 28.2% | +1.640 (0.095) | +0.726 (0.093) | +0.430 (0.078) | +5.82 | +2.58 |
| design | TDM | app's | 0.6% | +0.032 (0.020) | -0.003 (0.010) | -0.025 (0.018) | +5.28 | -0.52 |
| design | FRA | player's | 25.0% | +1.036 (0.087) | +0.154 (0.075) | -0.145 (0.072) | +4.15 | +0.61 |
| design | FRA | app's | 1.6% | +0.051 (0.029) | -0.003 (0.023) | -0.008 (0.020) | +3.17 | -0.21 |
| design | the other 16 | player's | 18.6% | +0.515 (0.056) | -0.167 (0.051) | -0.276 (0.042) | +2.77 | -0.90 |
| design | the other 16 | app's | 3.9% | +0.073 (0.014) | -0.101 (0.019) | -0.103 (0.018) | +1.86 | -2.58 |
| others | SNC | player's | 25.8% | +1.850 (0.098) | +0.682 (0.071) | +0.348 (0.063) | +7.16 | +2.64 |
| others | SNC | app's | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.000 (0.000) | +0.00 | +0.00 |
| others | KTK | player's | 17.3% | +1.071 (0.097) | +0.513 (0.082) | +0.390 (0.075) | +6.18 | +2.96 |
| others | KTK | app's | 0.8% | +0.048 (0.026) | -0.004 (0.010) | -0.009 (0.008) | +5.78 | -0.42 |
| others | TDM | player's | 12.8% | +0.914 (0.068) | +0.454 (0.054) | +0.290 (0.043) | +7.16 | +3.56 |
| others | TDM | app's | 0.0% | +0.000 (0.000) | +0.000 (0.000) | +0.000 (0.000) | +0.00 | +0.00 |
| others | FRA | player's | 14.6% | +0.734 (0.065) | +0.181 (0.050) | +0.022 (0.046) | +5.02 | +1.24 |
| others | FRA | app's | 0.8% | +0.043 (0.024) | +0.011 (0.017) | +0.005 (0.008) | +5.29 | +1.30 |
| others | the other 16 | player's | 6.0% | +0.255 (0.043) | +0.015 (0.019) | -0.026 (0.014) | +4.26 | +0.25 |
| others | the other 16 | app's | 0.7% | +0.023 (0.007) | -0.009 (0.007) | -0.010 (0.007) | +3.46 | -1.32 |

Design less others, players' pools:

| set | luck | names | facts |
|---|---|---|---|
| SNC | +0.553 (0.047) | +0.104 (0.035) | -0.044 (0.032) |
| KTK | +0.456 (0.053) | +0.139 (0.045) | +0.071 (0.041) |
| TDM | +0.726 (0.056) | +0.272 (0.053) | +0.140 (0.043) |
| FRA | +0.303 (0.042) | -0.028 (0.034) | -0.167 (0.034) |
| the other 16 | +0.260 (0.030) | -0.182 (0.035) | -0.250 (0.034) |

### The price of a third color

Points of game win rate. "Needed" is the GIH WR that a family as strong as the pair must add, summed over its cards.

| fitted on | grader | gain | strength | fixers 0 to 2 | fixers 3 to 4 | fixers 5 or more | past 4 | needed with fixers 0 to 2 | with fixers 3 to 4 | with fixers 5 or more |
|---|---|---|---|---|---|---|---|---|---|---|
| SNC | luck at 0.7 | +0.301 | -0.121 | -0.802 | -0.249 | -0.392 | +0.188 | +2.7 | +0.8 | +1.3 |
| SNC | names | +0.194 | -0.099 | -3.301 | -2.915 | -2.843 | +0.263 | +17.0 | +15.0 | +14.6 |
| all sets | luck at 0.7 | +0.270 | +0.156 | -1.797 | -1.058 | -0.740 | +0.307 | +6.7 | +3.9 | +2.7 |
| all sets | names | +0.184 | +0.287 | -4.240 | -3.192 | -3.146 | +0.318 | +23.1 | +17.4 | +17.1 |

### SNC: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| WUG | 471 | -0.2 | +18.7 | 4.4 | +5.50 | +6.21 | +1.41 | +0.21 |
| WUB | 355 | -3.2 | +11.1 | 3.8 | +2.19 | +2.83 | -0.65 | -1.63 |
| UBR | 266 | +0.1 | +15.1 | 5.4 | +4.21 | +4.82 | +0.94 | +0.70 |
| WRG | 233 | -3.4 | +6.3 | 6.7 | +1.87 | +2.48 | -0.88 | -2.54 |
| BRG | 144 | -2.7 | +11.2 | 7.9 | +0.55 | +1.14 | -1.90 | -2.69 |

### KTK: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| WBR | 279 | -1.3 | +14.9 | 2.3 | +3.10 | +3.79 | +0.65 | +0.03 |
| WBG | 269 | -0.8 | +16.8 | 2.5 | +3.97 | +4.61 | +0.83 | +0.56 |
| WUR | 214 | +0.2 | +16.2 | 2.8 | +2.76 | +3.45 | +0.80 | +0.12 |
| UBG | 162 | -2.5 | +10.9 | 3.2 | +1.38 | +2.02 | -0.35 | -0.29 |
| URG | 140 | +0.1 | +14.4 | 3.3 | +3.22 | +3.93 | +0.88 | +0.50 |

### TDM: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| UBG | 344 | -0.4 | +9.4 | 4.3 | +3.09 | +3.70 | +0.83 | +0.13 |
| URG | 341 | +0.4 | +11.8 | 5.0 | +3.34 | +3.90 | +0.95 | +0.25 |
| WBR | 301 | -1.8 | +10.4 | 3.4 | +2.33 | +2.96 | -0.46 | -0.79 |
| WUR | 278 | -1.3 | +12.3 | 4.1 | +2.50 | +3.11 | -0.04 | -0.30 |
| WBG | 186 | -2.5 | +11.4 | 3.9 | +2.66 | +3.25 | +0.45 | -0.40 |
| WUG | 68 | -1.9 | +5.1 | 4.2 | +0.56 | +1.06 | -2.28 | -2.07 |

### FRA: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| UBG | 210 | -0.0 | +10.2 | 4.5 | +1.43 | +2.15 | -1.66 | -1.61 |
| WUB | 199 | -1.6 | +8.3 | 3.1 | +1.01 | +1.68 | -1.83 | -2.65 |
| UBR | 182 | -0.9 | +7.3 | 3.4 | +1.51 | +2.10 | -2.10 | -2.67 |
| BRG | 157 | +0.2 | +13.6 | 5.8 | +2.45 | +3.20 | -1.25 | -1.63 |
| URG | 154 | +0.2 | +10.1 | 4.6 | +1.11 | +1.91 | -1.74 | -1.77 |
| WUR | 149 | -3.3 | +5.6 | 3.2 | +0.30 | +1.00 | -2.41 | -3.75 |
| WUG | 146 | -4.6 | +7.9 | 3.8 | -0.25 | +0.51 | -2.94 | -3.58 |
| WRG | 110 | -2.8 | +11.2 | 5.1 | +1.46 | +2.17 | -1.43 | -2.85 |
| WBG | 97 | -2.2 | +9.7 | 4.9 | +0.70 | +1.43 | -2.16 | -2.66 |
| WBR | 64 | -6.1 | +7.8 | 3.0 | -0.66 | +0.06 | -3.44 | -4.08 |

### DMU: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| UBG | 235 | +0.2 | +10.4 | 3.7 | +0.26 | +1.16 | -0.19 | -0.26 |
| WUB | 226 | -0.9 | +8.2 | 2.7 | -0.93 | -0.05 | -1.41 | -1.34 |
| WUR | 180 | -1.9 | +8.4 | 2.4 | -1.63 | -0.72 | -2.20 | -2.43 |
| WBG | 165 | -2.3 | +8.2 | 3.0 | -0.93 | -0.09 | -1.43 | -1.34 |
| WBR | 157 | -3.6 | +7.6 | 2.3 | -1.97 | -1.08 | -2.97 | -3.19 |
| URG | 155 | -0.6 | +8.6 | 4.3 | -0.31 | +0.45 | -0.71 | -1.07 |
| UBR | 154 | -2.6 | +7.2 | 2.8 | -1.87 | -0.98 | -2.10 | -2.63 |
| WUG | 145 | -1.0 | +9.5 | 3.4 | -0.57 | +0.28 | -0.30 | -0.53 |
| BRG | 141 | -2.0 | +9.0 | 3.9 | -0.81 | -0.08 | -1.25 | -1.74 |
| WRG | 136 | -2.8 | +8.9 | 3.2 | -1.22 | -0.38 | -1.79 | -1.92 |

### EOE: three-color decks less Suggest Deck's, by family (players' pools)

| family | decks | less the pair on 17Lands | GIH WR added | fixers | luck | luck at 0.7 | names | facts |
|---|---|---|---|---|---|---|---|---|
| URG | 195 | -1.2 | +7.1 | 7.3 | -0.21 | +0.59 | -2.51 | -2.71 |
| UBG | 180 | -1.4 | +5.6 | 5.1 | -1.54 | -0.64 | -3.26 | -3.21 |
| UBR | 153 | -4.8 | +5.2 | 3.4 | -1.08 | -0.20 | -3.57 | -3.70 |
| WUG | 151 | -3.7 | +7.6 | 4.6 | -1.02 | -0.15 | -2.89 | -3.20 |
| WUB | 125 | -4.0 | +8.3 | 2.0 | -0.87 | +0.13 | -3.81 | -3.82 |
| BRG | 120 | -2.4 | +5.9 | 6.2 | -1.06 | -0.12 | -3.09 | -3.17 |
| WBR | 100 | -7.4 | +6.5 | 2.8 | -0.69 | +0.29 | -3.10 | -3.46 |
| WRG | 99 | -4.6 | +3.6 | 5.8 | -1.74 | -0.91 | -3.87 | -3.85 |
| WBG | 96 | -5.0 | +6.1 | 3.7 | -1.69 | -0.75 | -3.65 | -3.69 |
| WUR | 82 | -7.4 | +3.6 | 3.3 | -2.14 | -1.31 | -4.65 | -4.54 |

### When Suggest Deck already has three colors or more

Players' pools. The rules leave these decks alone.

| set | pools | share | the best two-color deck less it: luck | names | facts |
|---|---|---|---|---|---|
| SNC | 516 | 26.1% | -10.99 | -8.29 | -6.14 |
| KTK | 899 | 47.2% | -6.34 | -5.31 | -3.84 |
| TDM | 491 | 24.9% | -9.91 | -7.33 | -4.86 |
| FRA | 124 | 6.3% | -6.04 | -3.98 | -3.07 |
| the other 16 | 1,411 | 4.5% | -5.34 | -6.26 | -5.59 |
