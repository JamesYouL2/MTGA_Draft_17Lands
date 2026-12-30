# One card rating in every step: results

Run 52653297113, 19 sets, 9,426 drafts read (at least 96% of those sampled in every set). All checks passed. The report was built from
the run's graded parts with `one_report.py` on another machine, because the run's own report job was still waiting for one.
Tables: [reports/report.md](reports/report.md).

**To offer, by the registered rule: `deck-score`.** Fit to the pair goes in value to the deck and the deck score, and the app's own card
score and choice of cards stay as they are. One rating everywhere gains too, but less.

Points of game win rate (SE), mean of 19 sets:

| | luck | names | facts | verdict |
|---|---|---|---|---|
| deck-score less shipped | +0.288 (0.045) | +0.386 (0.056) | +0.373 (0.053) | real but small |
| one-rating less shipped | +0.273 (0.039) | +0.293 (0.048) | +0.253 (0.041) | real but small |
| one-rating-trios less shipped | +0.381 (0.041) | +0.283 (0.048) | +0.300 (0.059) | real but small |
| one-rating less deck-score | -0.016 (0.025) | **-0.093 (0.022)** | -0.120 (0.023) | could cost more than the 0.10 allowed |
| one-rating-trios less one-rating | +0.108 (0.044) | -0.010 (0.042) | +0.047 (0.060) | |

- This is the second set of new drafts on which 0.55 of the fit in the deck score gains about 0.3.
- **Fit from three-color decks too** helps where those decks are common: over KTK, SNC and TDM it adds +0.44 (0.11) by luck to
  one-rating, and +0.16 (0.19) by names. It was only tried together with one rating. Trying it in the deck score alone is a new question,
  for the next run.
