# Do the refitted splash charges build better decks? (registered 2027-01-01)

## Question

[The splash build run](../2027-01-01-splash-build/RESULTS.md) measured how much GIH WR a splash must add to pay for its mana, and turned it
into deck score charges. **With those charges, does Suggest Deck build better decks from pools that run didn't use?**

| charge, deck score points | app | refit | everywhere | fixers |
|---|---|---|---|---|
| any splash | 1.5 | 1.1 | 1.1 | 1.5 |
| each splash card | 0.4 | 0.3 | 0.3 | 0.4 |
| each missing fixer, in a splash deck | 2.5 | 0.36 | 0.36 | 0.36 |
| each missing fixer, with three main colors or more | 2.5 | 2.5 | 0.36 | 2.5 |

They are the charges that ask what the stricter grader, names, asks. Leaving any one set out moves them little: 1.05 to 1.10, 0.29 to 0.31,
0.30 to 0.40.

**Decks of three main colors.** The app has one missing-fixer charge for splashes and for full three-color decks. The last run measured
splashes only. So refit lowers it for splashes alone, and everywhere lowers it for both, to see whether three-color decks deserve it too,
above all in the sets where people win most with three colors. Their own charge, 3.3 points, stays in every arm.

## Arms

The app is d799321d, as before: 4.41 with fit to the pair (#347). **Shipped** is Suggest Deck's first deck. **Refit** and
**everywhere** are the two tried. **Fixers** changes only the missing-fixer charge of a splash; it is shown, and decides nothing. **Two** and **weaker** are the last run's check.

## Pools

19 sets, none of the last run's drafts:

- **players'**: what the players ended with in the drafts of four earlier runs (52832718391, 52680888203, 52653297113, 52632828035), up to
  2,000 a set
- **the app's**: what this same app drafted in 52832718391, up to 500 a set

## Graders

As in the last run: luck (at the full charge), names, and facts, each fit on the half of a set's games the deck was not built on. DMU pays the other
sets' price for a mulligan.

## Rule (fixed now)

Three tries: refit and everywhere less shipped over the 19 sets, and everywhere less shipped over the three-color sets, KTK, SNC and TDM
(those of [the three-color test](../2027-01-01-three-colors/PROTOCOL.md)). Each is the mean of its sets:

- **PASSES** if luck and names are both above 0 on players' pools by 2.39 SEs (95% over three tries), and neither is below 0 on the app's,
  nor facts on either, by 1.96.
- **HURTS** if luck or names is below 0 on either kind of pool, by 1.96 SEs.
- Otherwise **NO GAIN SHOWN**.

Everywhere beats refit only if everywhere less refit is above 0 on luck and names on players' pools (1.96 SEs).

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| refit passes | refit. The deck score also steers the advisor's picks, so a check in simulated drafts that it does no harm, then a PR |
| everywhere passes and beats refit | everywhere, the same way |
| everywhere passes in the three-color sets only | a lead: a charge that depends on the set, on its own test. Three sets are few |
| otherwise | nothing: the charges stay |

Nothing is ported without a yes.

## Limits

- The pools are new, the graders are not: names helped set the charges, and grades them on the same sets' games. Names is the easier test
  here, luck the harder one to have fitted, and the gain on names may be a little high.
- Names learned splashes from players who chose to make them.
- **The report shows how much fixing each set's pools have.** In the last run's splash decks, KTK (3.6) and TDM (4.0) had no more than the
  usual set (4.5), SNC (5.5) more. That counts only lands that fit the deck's colors.
- In the last run halving every charge gave names +0.03 (SE 0.04) over all pools. A gain as small as 0.1 on players' pools may not show.
