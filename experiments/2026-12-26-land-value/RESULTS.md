# Results: a dual is worth about 0.18 points a copy in a two-color deck, not 1.1 (2026-12-26)

17 sets not used to build the method, 12.2 million games. Tables:
[`reports/land_value.md`](reports/land_value.md). Win-rate points a land adds over a basic (SE; for the value
a copy, the larger of the two in the table):

| land | decks | in the opening hand | drawn later | **value a copy in the deck** | credit used until now |
|---|---|---|---|---|---|
| makes both colors | two colors | +1.05 (0.14) | -0.10 (0.14) | **+0.18 (0.06)** | +1.10 |
| fetches either color | two colors | +1.18 (0.25) | -0.37 (0.25) | **+0.13 (0.23)** | +1.11 |
| one color and an ability | two colors | +0.63 (0.21) | +0.63 (0.21) | **+0.28 (0.14)** | +1.20 |
| neither color | two colors | +0.32 (0.19) | +0.64 (0.18) | **+0.22 (0.15)** | +0.95 |
| makes both main colors | two and a splash | +1.65 (0.11) | +0.00 (0.11) | **+0.30 (0.07)** | - |
| a main color and the splash | two and a splash | +2.12 (0.10) | +0.48 (0.10) | **+0.51 (0.08)** | - |
| makes two or more main colors | three | +2.26 (0.11) | +0.27 (0.11) | **+0.48 (0.06)** | - |

- **The old credit was about six times too high for a dual.** IWD shows which lands are better, but a point of
  IWD is worth 0.11 (dual) to 0.25 (utility land) points a copy, not 0.43, and the starting level was too high.
- **Fixing helps early.** In a two-color deck nearly all of a dual's value is in the opening hand.
- **Lands differ a lot** beyond chance (SD 0.3 to 0.6). The best is Abandoned Air Temple (TLA), +2.8 (0.3) a
  copy, then lands that make creatures or cards. Some are worse than a basic (Arid Archway -0.8, Command Bridge -0.7).
- The two sets used to build the method (HOB, TMT) had read lower for duals, -0.10 (0.10).

## Decisions, by the registered rules

1. **Judge: the new values replace the credit** for all four kinds; none of the widened intervals reaches the
   old one. [`credit.json`](credit.json): the kind's mean, plus the slope on IWD for dual, one and none.
2. **Advisor: undecided for duals.** The interval is +0.07 to +0.49 with the keep bound; the user's bar is 0.20.
   No land term follows from this.
3. **Re-reads: neither verdict changes**, with the new credit or with a flat +0.20.
   - Replacement value ([table](reports/value-new.md)): still port both changes. On the deciding judges they gain
     +0.22 and +0.26 (were +0.20 and +0.24).
   - Replacement level ([table](reports/level-new.md)): still keep the average. The gain of +0.15 falls from +0.13
     and +0.14 to +0.04 and +0.05, as suspected.

What the earlier runs said lands cost is overstated too. December's check put the 0.8 nonbasic lands a draft
that value to the deck gives up at 0.27 points; at 0.18 a copy it is about 0.15.

## Limits

- Hands with a dual are kept more often, which hides part of its value: at most 0.2 points a copy.
- Sets disagree on two-color duals more than chance allows in some cases (OTJ +0.68, FIN -0.24).
- Lands that pick their color as they enter (Uncharted Haven) are counted as making neither color.
- Without decks that hold a fetch, duals read the same (+0.22 against +0.20 in the four sets checked,
  [table](reports/no_fetch.md)).
- Single lands come from one set each, and the top of a list is partly luck.
