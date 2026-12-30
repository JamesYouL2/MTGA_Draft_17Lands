# Fit, color and rarity, and the drawn gap in one rating: results (run 52680888203, 2026-12-30)

**Fit to the pair: YES. Color and rarity: NO, hold PR #345. Drawn and opening gaps: NO. Fit from three-color decks: NO.**
All checks passed. Full tables: [report.md](reports/report.md).

Points of game win rate (SE), mean of 19 sets. Luck and names decide, and both had to be clearly above zero.

| step | luck | names | facts | passed |
|---|---|---|---|---|
| fit, over shipped | +0.311 (0.045) | +0.302 (0.048) | +0.301 (0.049) | yes |
| color and rarity, over fit | +0.079 (0.130) | +0.498 (0.084) | +0.055 (0.092) | no: luck |
| both gaps, over color and rarity | -0.231 (0.175) | +0.222 (0.125) | +0.444 (0.117) | no: both |
| fit from three-color decks, over fit | +0.086 (0.039) | +0.045 (0.046) | +0.050 (0.040) | no: names |
| the same, in KTK, SNC and TDM | +0.361 (0.127) | +0.285 (0.262) | +0.271 (0.194) | no: names |

## Fit to the pair

The third run on new drafts to say about +0.3. It adds about nothing in KTK, SNC and TDM (luck +0.01, names +0.10).

## Color and rarity: why luck fell from +0.42 to +0.08

Worked out after the run ([why_luck.py](why_luck.py)), so it explains the result but isn't a registered test. It isn't overlap with fit, and it
isn't that this run's graders see the gaps (without them luck says +0.11). **The first run's luck grader was too generous.**

| the first run's own drafts, color and rarity over shipped | luck |
|---|---|
| graded as then | +0.42 (0.13) |
| graded with fit to the pair counted | +0.17 (0.13) |

- The first grader gave a card its worth in the color pairs where people play it. For red cards, gold cards and rares, part of that worth is
  fit to those pairs (+0.27 a deck). The advisor's decks got only +0.10 of it.
- The same thing shows in this run: without fit, luck would have said +0.50 for color and rarity over fit.
- Names still says +0.5. But it says +0.10 (0.08) without its player controls, so it rests on how well those take out that better players
  play blue. Luck was the reading that didn't depend on players, and it no longer backs the gain.

The correction isn't shown to hurt. Luck's 95% interval over fit is about -0.18 to +0.33.

## The gaps

They told a card's worth better in 19 of 19 left-out sets, yet drafting by them doesn't win more by luck. Graders that don't see the gaps say
worse (-0.70 by luck). Decks give up card quality for them.

## Limits

- The three-color reading leans on TDM (+0.6 luck, +0.8 names). In KTK and SNC, names says about zero.
- Color and rarity at a smaller strength, or learned with fit counted, wasn't tried.
