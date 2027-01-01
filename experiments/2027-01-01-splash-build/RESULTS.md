# Results: does a splash make a better deck? (2027-01-01)

Run [53194994017](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/53194994017): 19 sets, about 38,000 pools, 65,458 splash
decks. DMU was read again on the run's own decks for the one fix in [PROTOCOL.md](PROTOCOL.md). Names and facts came back the same for it.

## In short

- **A lone splash card has to be about 11 points of GIH WR better than the card it replaces** by the stricter grader (names), about 4 by the
  kinder one (luck at 0.7). The app's charge asks for 14.5.
- **Missing fixers are where the app is furthest off.** With fewer than two, it asks for about 40 points; the stricter grader asks for 15.
- **A bomb with two or more fixers pays**: +2.4 points of game win rate on luck, +0.7 on names.
- Halving every charge shows no gain on names. Dropping them hurts. So the charge should be refitted, not removed.

## The exchange rate

Points of GIH WR a splash card must have over the card it replaces, for each card splashed:

| splash cards | fixers | luck at 0.7 | luck | names | facts | the app's charge |
|---|---|---|---|---|---|---|
| 1 | 0 or 1 | 4.5 | 6.4 | 14.7 | 16.7 | 39.6 |
| 1 | 2 | 3.8 | 5.5 | 10.9 | 12.2 | 14.5 |
| 1 | 3 or more | 3.3 | 4.8 | 10.3 | 11.6 | 14.8 |
| 2 | 0 or 1 | 3.9 | 5.5 | 8.5 | 9.5 | 20.9 |
| 2 | 2 | 3.0 | 4.3 | 6.6 | 7.3 | 8.7 |
| 2 | 3 or more | 2.5 | 3.5 | 6.4 | 7.1 | 8.9 |
| 3 | 0 or 1 | 3.7 | 5.1 | 6.4 | 7.1 | 14.9 |
| 3 | 2 | 2.7 | 3.8 | 5.2 | 5.6 | 6.8 |
| 3 | 3 or more | 2.2 | 3.0 | 5.0 | 5.4 | 6.9 |

Luck counts only what the lands drawn do to the spells in hand. Names and facts compare decks that players chose to build, so they also hold
whatever else goes with splashing. The truth is likely between. The protocol takes the larger of luck at 0.7 and names: names, in every row.

## Verdicts

| question | verdict |
|---|---|
| one bomb, two or more fixers | **PAYS** |
| half the charge | NO GAIN SHOWN: luck +0.30 (0.035), names +0.03 (0.038) |
| no charge | HURTS: luck -0.35 (0.12), names -1.64 (0.14) |

By the protocol's table that means: offer **a charge fitted to these readings, tested on new pools**.

## Afterwards (not registered; [after.py](after.py))

- Charges that ask what names asks: **splash 1.1, each card 0.3, each missing fixer 0.36.** The app has 1.5, 0.4 and 2.5.
- The whole deck score asks for more than its splash charge alone: 17.8 points for one card with two fixers.
- Few of the app's own pools clear the names bar: 0.5% with one card, 1.2% with two or three. Of the players' pools 8%, 16% and 17% do. So a
  better charge would help Suggest Deck for people who picked for themselves. In the app's own drafts it would do next to nothing.
- One bomb in the app's own pools reads +1.6 on luck and -0.1 on names: not settled.

## The full report


| check | passed | |
|---|---|---|
| every set is there | yes | ok |
| at least 90% of the pools are read in every set | yes | TMT 100.0% |
| random results read zero, with the right SE (luck) | yes | mean z +0.04, spread 1.02, 152 deals |
| a deck without its three best spells reads worse by 3 SEs (luck) | yes | -6.84 (0.26) |
| random results read zero, with the right SE (names) | yes | mean z +0.12, spread 1.02, 190 deals |
| a deck without its three best spells reads worse by 3 SEs (names) | yes | -6.19 (0.23) |
| random results read zero, with the right SE (facts) | yes | mean z -0.01, spread 1.05, 380 deals |
| a deck without its three best spells reads worse by 3 SEs (facts) | yes | -4.98 (0.22) |
| a mulligan costs 5 to 25 points | yes | -16 to -13 |
| a stranded spell costs something in every half | yes | -9.2 to -4.4 |

**one bomb splashed, with two fixers or more: PAYS**

**half the splash penalty: NO GAIN SHOWN**

**none the splash penalty: HURTS**

### A splash less the two-color deck

Points of game win rate (SE) a deck. "Deck score" is the change the app sees, in its own points: one is about 1.2 points of win rate.

**1 splash card**, by the best of them and the deck's fixing cards:

| splash | decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |
|---|---|---|---|---|---|---|---|---|
| 1: bomb (1.5 SDs or more), 0 or 1 fixer | 533 | 1.4% | +1.240 (0.155) | +1.933 (0.148) | -1.105 (0.265) | -1.279 (0.270) | -4.1 | NOT SETTLED |
| 1: bomb (1.5 SDs or more), 2 or more | 2,991 | 7.9% | +2.397 (0.208) | +2.874 (0.196) | +0.692 (0.182) | +0.435 (0.165) | -0.9 | PAYS |
| 1: 1.0 to 1.5, 0 or 1 fixer | 1,297 | 3.4% | -0.273 (0.132) | +0.410 (0.118) | -2.877 (0.377) | -3.076 (0.372) | -4.7 | NOT SETTLED |
| 1: 1.0 to 1.5, 2 or more | 5,205 | 13.8% | +0.628 (0.140) | +1.137 (0.126) | -1.091 (0.140) | -1.334 (0.128) | -1.3 | NOT SETTLED |
| 1: 0.5 to 1.0, 0 or 1 fixer | 2,661 | 7.1% | -1.094 (0.120) | -0.405 (0.096) | -3.600 (0.255) | -3.578 (0.259) | -5.0 | LOSES |
| 1: 0.5 to 1.0, 2 or more | 9,735 | 25.8% | -0.407 (0.106) | +0.114 (0.091) | -2.103 (0.101) | -2.145 (0.095) | -1.6 | NOT SETTLED |
| 1: under 0.5, 0 or 1 fixer | 1,860 | 4.9% | -1.747 (0.114) | -1.062 (0.093) | -4.085 (0.244) | -3.848 (0.241) | -5.2 | LOSES |
| 1: under 0.5, 2 or more | 6,165 | 16.3% | -1.018 (0.099) | -0.506 (0.080) | -2.755 (0.092) | -2.603 (0.094) | -1.8 | LOSES |
| 1: all | 30,447 | 80.7% | -0.186 (0.119) | +0.362 (0.101) | -2.055 (0.136) | -2.099 (0.126) | -2.2 | NOT SETTLED |

**2 splash cards**, by the best of them and the deck's fixing cards:

| splash | decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |
|---|---|---|---|---|---|---|---|---|
| 2: bomb (1.5 SDs or more), 0 or 1 fixer | 357 | 0.9% | +1.060 (0.287) | +2.217 (0.259) | -0.512 (0.374) | -0.814 (0.340) | -3.9 | NOT SETTLED |
| 2: bomb (1.5 SDs or more), 2 or more | 2,235 | 5.9% | +3.507 (0.361) | +4.189 (0.336) | +1.640 (0.346) | +1.175 (0.297) | -0.6 | PAYS |
| 2: 1.0 to 1.5, 0 or 1 fixer | 839 | 2.2% | -0.651 (0.196) | +0.481 (0.174) | -2.468 (0.375) | -2.795 (0.367) | -4.6 | NOT SETTLED |
| 2: 1.0 to 1.5, 2 or more | 3,827 | 10.1% | +1.308 (0.239) | +2.033 (0.216) | -0.462 (0.237) | -0.873 (0.205) | -1.1 | NOT SETTLED |
| 2: 0.5 to 1.0, 0 or 1 fixer | 1,700 | 4.5% | -1.838 (0.173) | -0.698 (0.141) | -3.592 (0.305) | -3.560 (0.289) | -5.0 | LOSES |
| 2: 0.5 to 1.0, 2 or more | 6,894 | 18.3% | -0.195 (0.170) | +0.558 (0.146) | -1.929 (0.146) | -2.012 (0.116) | -1.6 | NOT SETTLED |
| 2: under 0.5, 0 or 1 fixer | 1,204 | 3.2% | -2.704 (0.196) | -1.573 (0.161) | -4.185 (0.287) | -3.934 (0.257) | -5.2 | LOSES |
| 2: under 0.5, 2 or more | 4,397 | 11.7% | -1.106 (0.159) | -0.364 (0.133) | -2.793 (0.135) | -2.629 (0.117) | -1.9 | LOSES |
| 2: all | 21,453 | 56.9% | +0.004 (0.215) | +0.816 (0.186) | -1.728 (0.205) | -1.844 (0.175) | -2.1 | NOT SETTLED |

**3 splash cards**, by the best of them and the deck's fixing cards:

| splash | decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |
|---|---|---|---|---|---|---|---|---|
| 3: bomb (1.5 SDs or more), 0 or 1 fixer | 220 | 0.6% | +0.769 (0.491) | +2.354 (0.441) | +0.016 (0.543) | -0.434 (0.460) | -3.8 | NOT SETTLED |
| 3: bomb (1.5 SDs or more), 2 or more | 1,625 | 4.3% | +4.413 (0.519) | +5.273 (0.484) | +2.465 (0.490) | +1.820 (0.402) | -0.5 | PAYS |
| 3: 1.0 to 1.5, 0 or 1 fixer | 502 | 1.3% | -1.015 (0.248) | +0.524 (0.223) | -2.036 (0.388) | -2.536 (0.363) | -4.5 | NOT SETTLED |
| 3: 1.0 to 1.5, 2 or more | 2,623 | 7.0% | +1.883 (0.356) | +2.795 (0.321) | +0.039 (0.348) | -0.471 (0.294) | -1.1 | NOT SETTLED |
| 3: 0.5 to 1.0, 0 or 1 fixer | 948 | 2.5% | -2.669 (0.230) | -1.090 (0.191) | -3.626 (0.362) | -3.611 (0.327) | -5.0 | LOSES |
| 3: 0.5 to 1.0, 2 or more | 4,348 | 11.5% | +0.064 (0.259) | +1.023 (0.224) | -1.691 (0.224) | -1.822 (0.169) | -1.5 | NOT SETTLED |
| 3: under 0.5, 0 or 1 fixer | 667 | 1.8% | -3.602 (0.253) | -2.036 (0.212) | -4.264 (0.332) | -4.068 (0.293) | -5.4 | LOSES |
| 3: under 0.5, 2 or more | 2,625 | 7.0% | -0.886 (0.244) | +0.044 (0.210) | -2.630 (0.191) | -2.510 (0.157) | -2.0 | NOT SETTLED |
| 3: all | 13,558 | 35.9% | +0.353 (0.343) | +1.391 (0.304) | -1.287 (0.312) | -1.497 (0.260) | -2.0 | NOT SETTLED |

**Does the deck score get it right?** All splash decks by the change it sees:

| deck score | decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |
|---|---|---|---|---|---|---|---|---|
| under -6 | 3,798 | 10.1% | -2.068 (0.159) | -0.990 (0.122) | -4.206 (0.432) | -4.158 (0.451) | -6.8 | LOSES |
| -6 to -4 | 5,464 | 14.5% | -1.748 (0.197) | -0.793 (0.160) | -3.503 (0.245) | -3.425 (0.244) | -4.5 | LOSES |
| -4 to -3 | 4,610 | 12.2% | -0.437 (0.128) | +0.404 (0.098) | -2.404 (0.200) | -2.517 (0.207) | -3.6 | NOT SETTLED |
| -3 to -2 | 7,603 | 20.2% | -0.788 (0.284) | -0.062 (0.245) | -2.441 (0.267) | -2.448 (0.249) | -2.3 | NOT SETTLED |
| -2 to -1 | 32,332 | 85.7% | -0.240 (0.182) | +0.425 (0.161) | -1.908 (0.154) | -1.963 (0.127) | -1.5 | NOT SETTLED |
| -1 to 0 | 10,129 | 26.9% | +2.353 (0.235) | +3.029 (0.218) | +0.431 (0.229) | +0.045 (0.183) | -0.7 | NOT SETTLED |
| over 0 | 1,522 | 4.0% | +5.620 (0.376) | +6.333 (0.366) | +3.285 (0.409) | +2.599 (0.365) | +0.4 | PAYS |

**One bomb, two or more fixers, by whose pool it is:**

| pools | decks | share of pools | luck | luck at 0.7 | names | facts | deck score | verdict |
|---|---|---|---|---|---|---|---|---|
| the app's | 664 | 1.8% | +1.649 (0.206) | +2.178 (0.203) | -0.076 (0.212) | -0.261 (0.194) | -1.1 | NOT SETTLED |
| the player's | 2,327 | 6.2% | +2.611 (0.198) | +3.072 (0.184) | +0.911 (0.171) | +0.634 (0.157) | -0.8 | PAYS |

### Suggest Deck with a weaker penalty

Mean of the sets, over every pool, and by changed deck.

| arms | pools changed | luck | names | facts | a changed deck: luck | names |
|---|---|---|---|---|---|---|
| half - shipped | 18.0% | +0.301 (0.035) | +0.031 (0.038) | -0.016 (0.032) | +1.67 | +0.17 |
| half - shipped, the app's pools | 5.9% | +0.077 | -0.024 | -0.036 | +1.31 | -0.41 |
| half - shipped, the player's pools | 30.2% | +0.525 | +0.084 | +0.004 | +1.74 | +0.28 |
| none - shipped | 82.2% | -0.348 (0.115) | -1.641 (0.144) | -1.673 (0.132) | -0.42 | -2.00 |
| none - shipped, the app's pools | 80.1% | -0.793 | -2.131 | -2.104 | -0.99 | -2.66 |
| none - shipped, the player's pools | 84.3% | +0.096 | -1.152 | -1.243 | +0.11 | -1.37 |
| none - half | 64.6% | -0.649 (0.085) | -1.671 (0.114) | -1.657 (0.108) | -1.00 | -2.59 |
| none - half, the app's pools | 74.4% | -0.870 | -2.107 | -2.068 | -1.17 | -2.83 |
| none - half, the player's pools | 54.9% | -0.429 | -1.236 | -1.247 | -0.78 | -2.25 |

### The exchange rate, in full

65,458 splash decks. One SD is 4.0 points of GIH WR.

**luck**: a point of GIH WR on one card is worth 0.357 points of game win rate (0.332 to 0.381)

| splash cards | fixers | decks | cost | needed in all, GIH WR | needed a card | the app asks, a card |
|---|---|---|---|---|---|---|
| 1 | 0 or 1 | 6,351 | 2.29 | **+6.4** (+5.9 to +7.0) | +6.4 | 39.6 |
| 1 | 2 | 5,125 | 1.95 | **+5.5** (+4.9 to +6.1) | +5.5 | 14.5 |
| 1 | 3 or more | 18,971 | 1.70 | **+4.8** (+4.3 to +5.3) | +4.8 | 14.8 |
| 2 | 0 or 1 | 4,100 | 3.90 | **+10.9** (+10.0 to +11.8) | +5.5 | 20.9 |
| 2 | 2 | 3,511 | 3.05 | **+8.5** (+7.7 to +9.5) | +4.3 | 8.7 |
| 2 | 3 or more | 13,842 | 2.54 | **+7.1** (+6.3 to +7.9) | +3.5 | 8.9 |
| 3 | 0 or 1 | 2,337 | 5.49 | **+15.4** (+14.2 to +16.7) | +5.1 | 14.9 |
| 3 | 2 | 2,106 | 4.08 | **+11.4** (+10.3 to +12.8) | +3.8 | 6.8 |
| 3 | 3 or more | 9,115 | 3.26 | **+9.1** (+8.0 to +10.3) | +3.0 | 6.9 |

**luck at 0.7**: a point of GIH WR on one card is worth 0.349 points of game win rate (0.325 to 0.373)

| splash cards | fixers | decks | cost | needed in all, GIH WR | needed a card | the app asks, a card |
|---|---|---|---|---|---|---|
| 1 | 0 or 1 | 6,351 | 1.57 | **+4.5** (+4.1 to +5.0) | +4.5 | 39.6 |
| 1 | 2 | 5,125 | 1.34 | **+3.8** (+3.4 to +4.3) | +3.8 | 14.5 |
| 1 | 3 or more | 18,971 | 1.17 | **+3.3** (+2.9 to +3.8) | +3.3 | 14.8 |
| 2 | 0 or 1 | 4,100 | 2.71 | **+7.8** (+7.0 to +8.5) | +3.9 | 20.9 |
| 2 | 2 | 3,511 | 2.12 | **+6.1** (+5.3 to +6.8) | +3.0 | 8.7 |
| 2 | 3 or more | 13,842 | 1.77 | **+5.1** (+4.4 to +5.7) | +2.5 | 8.9 |
| 3 | 0 or 1 | 2,337 | 3.85 | **+11.0** (+10.0 to +12.1) | +3.7 | 14.9 |
| 3 | 2 | 2,106 | 2.86 | **+8.2** (+7.2 to +9.3) | +2.7 | 6.8 |
| 3 | 3 or more | 9,115 | 2.29 | **+6.5** (+5.6 to +7.5) | +2.2 | 6.9 |

**names**: a point of GIH WR on one card is worth 0.312 points of game win rate (0.283 to 0.337)

| splash cards | fixers | decks | cost | needed in all, GIH WR | needed a card | the app asks, a card |
|---|---|---|---|---|---|---|
| 1 | 0 or 1 | 6,351 | 4.58 | **+14.7** (+12.8 to +17.0) | +14.7 | 39.6 |
| 1 | 2 | 5,125 | 3.40 | **+10.9** (+10.0 to +11.9) | +10.9 | 14.5 |
| 1 | 3 or more | 18,971 | 3.20 | **+10.3** (+9.5 to +11.2) | +10.3 | 14.8 |
| 2 | 0 or 1 | 4,100 | 5.28 | **+16.9** (+14.8 to +19.6) | +8.5 | 20.9 |
| 2 | 2 | 3,511 | 4.13 | **+13.2** (+12.0 to +14.6) | +6.6 | 8.7 |
| 2 | 3 or more | 13,842 | 3.97 | **+12.7** (+11.7 to +13.9) | +6.4 | 8.9 |
| 3 | 0 or 1 | 2,337 | 5.95 | **+19.1** (+16.7 to +22.1) | +6.4 | 14.9 |
| 3 | 2 | 2,106 | 4.83 | **+15.5** (+14.0 to +17.4) | +5.2 | 6.8 |
| 3 | 3 or more | 9,115 | 4.63 | **+14.9** (+13.6 to +16.4) | +5.0 | 6.9 |

**facts**: a point of GIH WR on one card is worth 0.261 points of game win rate (0.235 to 0.283)

| splash cards | fixers | decks | cost | needed in all, GIH WR | needed a card | the app asks, a card |
|---|---|---|---|---|---|---|
| 1 | 0 or 1 | 6,351 | 4.36 | **+16.7** (+14.3 to +19.8) | +16.7 | 39.6 |
| 1 | 2 | 5,125 | 3.19 | **+12.2** (+11.1 to +13.5) | +12.2 | 14.5 |
| 1 | 3 or more | 18,971 | 3.02 | **+11.6** (+10.5 to +12.7) | +11.6 | 14.8 |
| 2 | 0 or 1 | 4,100 | 4.96 | **+19.0** (+16.3 to +22.4) | +9.5 | 20.9 |
| 2 | 2 | 3,511 | 3.81 | **+14.6** (+13.3 to +16.2) | +7.3 | 8.7 |
| 2 | 3 or more | 13,842 | 3.69 | **+14.1** (+12.9 to +15.5) | +7.1 | 8.9 |
| 3 | 0 or 1 | 2,337 | 5.57 | **+21.4** (+18.4 to +25.1) | +7.1 | 14.9 |
| 3 | 2 | 2,106 | 4.40 | **+16.9** (+15.3 to +18.8) | +5.6 | 6.8 |
| 3 | 3 or more | 9,115 | 4.26 | **+16.3** (+14.9 to +18.0) | +5.4 | 6.9 |

