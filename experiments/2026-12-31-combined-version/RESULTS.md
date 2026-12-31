# The version to ship: results (run 52940799385, 2026-12-31)

**It passes, all three changes together:** half the color and rarity correction in, recency and the standout bonus out.
[The run](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/52940799385): 19 sets, 1,000 new drafts each, every check passed.
The rules are in [PROTOCOL.md](PROTOCOL.md), all tables in [reports/report.md](reports/report.md).

Points of game win rate (SE), mean of 19 sets. Luck and names decide.

| question | arms | luck | names | facts | verdict |
|---|---|---|---|---|---|
| Is the version to ship better? | combined - shipped | +0.180 (0.062) | +0.359 (0.053) | +0.077 (0.056) | **passes** |
| Can recency and standout go, with the correction in? | combined - half | -0.019 (0.015) | +0.050 (0.021) | +0.018 (0.020) | **can go** |
| And without it? | lean - shipped | +0.008 (0.014) | +0.063 (0.016) | +0.017 (0.017) | **can go** |
| Does the correction hold up alone? | half - shipped | +0.199 (0.053) | +0.309 (0.045) | +0.059 (0.053) | **passes** |

- **Combined** is above zero in 14 of 19 sets by luck and in all 19 by names. It passes whichever set is left out (checked after the run).
- **The correction repeats.** On 500 other drafts a set, yesterday, half strength read +0.207 (0.061) and +0.276 (0.042).
- **The removals** cost 0.05 points at most by luck (95% interval -0.05 to +0.01), and names has the app slightly better without them.
- **What changes in the decks:** about one blue spell fewer (5.8 to 4.8), 0.6 more red, 0.3 more green, 0.2 more gold cards and rares. Deck
  score falls by 0.2, since it still goes by GIH WR alone.

## What speaks against it

- The gain rests on luck and names. Facts, which can't see colors or rarity, has it at about zero (+0.077 (0.056)). The frozen judges
  read it slightly below zero (-0.04 to -0.07). They were fitted on uncorrected win rates.
- Without its player controls, names has combined at +0.185 (0.045), half of what it says with them.
- The sets differ. By luck, BLB, HOB, KTK and SOS read below zero and NEO at zero, though none clearly. FRA alone is +0.99.
- The drafts are new, but the games that grade them are the ones every earlier run used. Only new sets can test that.
