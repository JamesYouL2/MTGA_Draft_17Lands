# Blind spots: results (2026-12-28)

Run 52431767453 on the fork, 19 sets, 300 strong drafts each. All four checks passed. Full tables: [report.md](reports/report.md).

## Bottom line

- **No blind spot against strong players' picks overall.** Where the two differ and both took a spell, the advisor's card
  is worth more: +2.78 (0.37) win-rate points a draft, over 12.5 picks. It is ahead in 17 of 19 sets (barely in FRA, +0.02), level
  in KTK (-0.04) and behind in SNC (-0.43).
- **The lead is GIH WR itself.** It is too kind to commons and blue cards, and too harsh on rares, red and gold cards.
  A correction by color and rarity, learned from the other 18 sets, cuts the error in card worth by 27% (3.3) and helps in
  all 19 sets. A rough pick simulation puts it at +0.5 points a draft. Nothing has been tested in the advisor yet.
- **Combat tricks, removal, creatures and lifegain are not blind spots.**

## Registered verdicts, and what I make of them

| kind | gap a copy | size a draft | registered | after the checks below |
|---|---|---|---|---|
| common | -0.13 (0.01) | -1.68 | work | real, but the size is overstated: moving all commons together changes few picks |
| card advantage | -0.21 (0.03) | -0.77 | work | doubtful |
| the advisor takes, strong players pass | -0.41 (0.05) | -0.75 | work | real, but not a loss to players: the advisor's choice still did as well as theirs (+0.17 (0.09)) |
| rare | +0.49 (0.05) | +0.41 | note | real; the other side of the commons gap |

## Checks made after seeing the results (not registered)

**Card draw.** Drawing cards is itself a source of drawn copies, which could bias the arbiter. Reading worth from opening
hands alone, with costs held equal, in four sets (points a copy; the scale is about a third of the full one):

| set | card draw | blue | rare |
|---|---|---|---|
| HOB | -0.035 (0.076) | -0.088 (0.057) | +0.35 (0.10) |
| FRA | -0.008 (0.043) | -0.194 (0.052) | +0.46 (0.13) |
| LTR | -0.061 (0.055) | -0.147 (0.049) | +0.43 (0.07) |
| NEO | -0.277 (0.057) | -0.142 (0.041) | +0.29 (0.08) |

Card draw holds only in NEO. Blue and rares keep their sign in all four.

**Color.** Not a registered kind. Gap by color over 19 sets: blue -0.24 (0.05), red +0.27 (0.07), green +0.10, white -0.01,
black -0.06, gold +0.19 (0.04), colorless -0.23 (0.07). The advisor takes 5.6 blue cards a draft in picks 1 to 9 against
players' 4.1, and 2.4 red against 3.0. A likely reason: blue decks are played by better players (+0.37 (0.11) points) and
red by weaker ones (-0.26 (0.13)), and GIH WR credits that to the cards.

**Does it carry to a new set?** Worth predicted from GIH WR plus the extra facts, fit on 18 sets and tested on the one left out:

| added to GIH WR | error cut | better in | rough gain a draft |
|---|---|---|---|
| color | 7% | 12 of 19 | +0.20 (0.05) |
| rarity | 20% | 19 | +0.29 (0.05) |
| color and rarity | 27% | 19 | +0.49 (0.07) |
| a curve in GIH WR only | 23% | 19 | 0 (it can't change an order) |
| color, rarity and a curve | 41% | 19 | +0.53 (0.06) |

The gain is from random packs with a random color pair, not from real drafts or the real advisor, and is graded by the same
draw-luck measure it was fit on (in other sets). Treat it as a reason to test, not as a result.

## Limits

- A card counts by how often it makes the deck on average, so an off-color pick by the advisor isn't marked down. That
  flatters the advisor's +2.78.
- Worth is measured in decks that play the card.
- The color and rarity work was prompted by the results, so it needs a registered test.

## Next (proposed)

Draft with ratings corrected by color and rarity, learned from the other sets, against the shipped advisor. Grade by draw
luck on held-out games and by the real-result graders, and ask for 0.5 points a draft. Color and rarity are both in the
app's dataset already, so a pass would be cheap to ship.

## Also found

Split cards such as DSK's rooms ("A // B") had no rating in the experiment kit, though the live app rates them. Fixed on this
branch in [`ratings.py`](../../Tools/Experiments/ratings.py).

The scripts in [followup](followup/) are the scratch versions behind the unregistered checks. They read local copies of the
run's artifacts under `~/.cache`.
