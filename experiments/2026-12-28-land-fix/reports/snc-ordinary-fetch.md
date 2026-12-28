# Strong lands: the fix against the version before it

Process hours: base 1.9, check-base 0.0, check-fix 0.0, fix 1.9, gihwr-only 0.0

## R0, checks

Passed: 1 sets, 480 drafts each; every head has the same drafts and scored the same drafter picks; base and the repeated heads without shared deck values match; nearly every deck was graded.

Decks left out or noted: none.

## Readings, head minus base

Win-rate points (SE), z. Rank regret: change in the wins slope, positive is worse.

| head | drafts | deck score | deck score + fit + lands | C + fit + lands | C | C+ | D | D + lands | rank regret | top card changed |
|---|---|---|---|---|---|---|---|---|---|---|
| fix | 464 | +0.086 (0.018), +4.8 SE | +0.069 (0.027), +2.6 SE | +0.067 (0.031), +2.1 SE | +0.084 (0.023), +3.6 SE | -0.194 (0.027), -7.2 SE | +0.063 (0.032), +2.0 SE | +0.005 (0.033), +0.1 SE | -0.0041 (0.0049), -0.8 | 2.49% |
| gihwr-only | 464 | -1.804 (0.081), -22.3 SE | -1.917 (0.124), -15.4 SE | -1.294 (0.148), -8.7 SE | -1.181 (0.122), -9.7 SE | -1.541 (0.125), -12.3 SE | -0.903 (0.154), -5.8 SE | -1.040 (0.157), -6.6 SE | +0.0478 (0.0643), +0.7 | 41.87% |

## Power (gihwr-only, known worse)

judges: has power; rank regret: **no power**.

## Rules

| head | 1. not worse | 2. rank regret | 3. no set worse | 4. C+ and D guard | passes |
|---|---|---|---|---|---|
| fix | yes | yes | yes | no | no |

Sets worse on both rule judges: none.

**Verdict:** void: no power


## Deck facts, head minus base

| head | score | creatures | removal | n_colors | off2_spells | off2_pips | lands | duals | q_mean | fit | land_value | missing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fix | +0.073 (0.015) | +0.037 (0.044) | -0.028 (0.033) | +0.000 (0.000) | +0.000 (0.000) | +0.000 (0.000) | -0.002 (0.002) | +0.015 (0.006) | +0.006 (0.001) | +0.014 (0.006) | -0.059 (0.008) | -0.002 (0.002) |
| gihwr-only | -1.533 (0.068) | +0.670 (0.149) | +0.739 (0.136) | +1.478 (0.065) | +5.681 (0.259) | +6.946 (0.322) | +0.151 (0.017) | +0.787 (0.054) | +0.098 (0.009) | +0.008 (0.018) | -0.136 (0.036) | +0.151 (0.017) |

## By set (the two deciding judges)

| set | pools under 42 cards | fix |
|---|---|---|
| SNC | 0% | +0.069 (0.027); +0.067 (0.031) |
