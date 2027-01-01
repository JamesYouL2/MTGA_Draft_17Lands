# More three-color families in Suggest Deck (registered 2027-01-01)

## Question

[The third color test](../2027-01-01-third-color/RESULTS.md) found three-color decks that Suggest Deck misses. Suggest Deck tries the best pairs, each with a
splash, and one deck of the 23 best cards **of any colors**. In KTK most of its decks with four or more off-color spells have five colors.
**If it also tries a deck for each three-color family, and its own deck score chooses, does it suggest better decks?** The lower splash charges
([splash refit](../2027-01-01-splash-refit/RESULTS.md)) are in place, since both changes reach some of the same pools.

## Arms

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | Suggest Deck |
|---|---|
| shipped | as it is |
| charges | the lower charges: splash 1.1, each splash card 0.3, each missing fixer 0.36 |
| **all** | charges, and a deck for each of the ten families |
| **frequent** | charges, and a deck for each family with 5% of the set's games or more |
| builder | charges, and the last test's decks of the pool's three best families, built with what the mana costs in mind |

All and frequent use the app's own any-color build, once for each family, on the cards that family can cast. It is the change a port would make. Builder is
shown, to say what a better builder would add. Nothing else about how decks are scored or ranked changes.

A family's share of games comes from the cards seen in its decks, which the app's ratings have. 5% takes in the five families of KTK, SNC and TDM and, in
the rest, UBG in DMU, FIN and TMT and URG in SOS. It was set from those shares, before any reading.

## Pools and graders

19 sets, no pool from an earlier splash or three-color test: up to 2,000 players' pools a set from new drafts (salt `families1`), and the 1,000 pools a set
that the app drafted in the splash drafts run (53201129353). Graders as before: luck with colors paid for, names and facts, each fit on
the half of a set's games the deck wasn't built on.

## Rules (fixed now)

All and frequent, each less charges:

- **PASSES** if on players' pools in KTK, SNC and TDM the mean of both luck and names is above 0 by 2.24 SEs (95% over two arms) and facts isn't below 0 by 1.96; and if luck
  and names both stay above -0.10 (95% intervals) on players' pools in the other 16 sets and on the app's pools in all 19.
- If both pass, the offer is **all**, which needs no threshold, unless all less frequent is below 0 on luck and names over all sets.

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| one passes | that one with the lower charges. The advisor values cards by the same decks, so a check in simulated drafts comes first |
| neither | the lower charges alone |

Nothing is ported without a yes.

## Limits

- The pools are new, the graders are those of the last tests.
- Names learned three colors from players who chose them.
