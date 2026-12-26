# Results: last week's average picks may be used, decks don't change (2026-12-25)

**Verdict: 1 week may be ported.** Win rates stay on every day so far. Simulations from run
[51862842420](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/51862842420).
Its own report stopped at a check on three set-days with too few panel drafts; it was rerun
on the same simulations after a blind amendment (see the protocol). Tables:
[`reports/report.md`](reports/report.md).

Recent average picks against every day so far, 95% interval over 15 sets:

| option | decks, deck score | decks, C | open-colors panel, correlation |
|---|---|---|---|
| **1 week** | -0.000 (-0.003 to +0.002) | +0.003 (-0.002 to +0.008) | **+0.020 (+0.010 to +0.030)** |
| 2 weeks | -0.001 (-0.003 to +0.001) | +0.001 (-0.004 to +0.007) | +0.017 (+0.008 to +0.026) |

- **Decks: no change.** About 3% of decks move at all, and every judge's interval is within
  0.01 points of zero. Average picks reach the advisor only through unrated cards.
- **Open-colors panel: slightly better.** What it says after pack 1 correlates 0.297 with what
  pack 3 brings, against 0.277 (21,352 drafts, 14 of 15 sets better). 1 week is also ahead of 2
  weeks, by 0.003 (0.001 to 0.005).
- **That gain is about colors, not about this draft.** With each color's set average taken
  off, it is +0.002 (-0.002 to +0.006). Recent picks tell better which colors the
  table underrates in general, not which one your neighbors are passing now.
- **Accuracy:** the typical miss against later picks falls from 0.53 to 0.20 picks, and from 0.57
  to 0.24 for unrated cards.

## Port

`feat/recent-average-picks`: after an all-time download, one more request for the last week's
All Decks numbers. Its average pick replaces the all-time one where 17Lands shows it (200
picks or more). Win rates and any other chosen period stay as they are.

## Limits

- Measured at day 21, 28 and 35. In the first week the two are the same days; days 8 to 20
  weren't measured.
- The panel was read at the end of pack 1 only, against one definition of what pack 3 brings.
- Average last-seen picks (ALSA) weren't rebuilt and stay all-time.
