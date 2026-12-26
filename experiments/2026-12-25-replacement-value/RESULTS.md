# Results: no negative deck values, and empty slots always count as average cards (2026-12-25)

**Verdict: port r0.0-floor**, both changes together. Confirmation run
[51883648951](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/51883648951),
18,840 fresh drafts in 19 sets, app at `15c1d86` (main with #330). Rules:
[`STAGE2.md`](STAGE2.md). Table: [`reports/confirm.md`](reports/confirm.md).

Win-rate points against today's deck value (SE):

| head | deck score | C | C+ | D | deck score + fit + lands | C + fit + lands |
|---|---|---|---|---|---|---|
| floor: a value below zero is zero | +0.069 (0.005) | +0.101 (0.008) | +0.066 (0.008) | +0.079 (0.010) | +0.132 (0.010) | +0.164 (0.011) |
| r0.0: always 23 average fillers | +0.038 (0.005) | +0.082 (0.008) | +0.088 (0.008) | +0.087 (0.009) | +0.059 (0.009) | +0.102 (0.011) |
| **r0.0-floor: both** | **+0.082 (0.006)** | **+0.130 (0.008)** | **+0.110 (0.009)** | **+0.108 (0.010)** | **+0.197 (0.010)** | **+0.244 (0.012)** |

- All checks pass, and both power checks hold. Rank regret doesn't move (+0.7 SE); the top
  card changes in 10% of the drafters' picks.
- All three heads pass the four rules. The joint head also beats each single one on both
  deciding judges, so the registered rule ports it.
- No set is worse on both deciding judges. MSH is the only one where both read below zero
  (-0.01 and -0.02, within noise).
- The two changes don't quite add up: they partly fix the same picks.

## What stage 1 said about the original idea

A replacement-level card *below* average drafts worse decks, the more so the lower the
level, and valuing lands over the basic they replace loses on the judges that were frozen
beforehand. What helps is only that a card can't have negative value and that an empty
slot keeps its price through the draft.

## Port

`feat/deck-value-average-slots`. With #330 merged in, its picks and decks are identical to the
measured head's on 36 drafts (TDM, MSH, DSK). A pick takes about 10% longer.

## Limits

- Judged by models of deck strength, not by games played. They all rate cards largely by
  overall win rate, so they share blind spots.
- Measured with #330 in the app, not without it.
