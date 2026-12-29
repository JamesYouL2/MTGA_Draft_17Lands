# Drafting for judge C or C+: results (run 52423644015, 2026-12-28)

**Verdict: DROP IT, for both.** Nothing is ported. All checks passed.

Points of game win rate (SE) against the shipped advisor, mean of 19 sets:

| arm | facts | names | by C | by C+ | by D |
|---|---|---|---|---|---|
| draft-C | +0.238 (0.058) | **-0.192 (0.061)** | +0.436 | +0.430 | +0.057 |
| draft-C+ | **-0.316 (0.133)** | **-1.090 (0.118)** | -0.768 | +0.083 | -1.221 |

"Works" needed 0.30 on both graders fit on real results, facts and names. For draft-C, names rules that out (upper bound
-0.07). For draft-C+, both do.

## What it says

- **draft-C** gains only on graders with C's own form, and by less than 0.30 even on facts. It adds 0.5 creatures, 0.8
  removal spells and 1.2 cheap plays a deck, and gives up some card quality. The grader that knows colors and card names
  scores that trade as a small loss. Names reads above zero in 5 of 19 sets, at most +0.26 (NEO).
- **draft-C+** isn't clearly better even by C+ itself. So C+ doesn't work as a guide in the middle of a draft, whatever its
  worth for grading finished decks. Its land terms act on quick builds that are partly filler. The first-pick quirk in the
  protocol is one case. How much of the loss is due to it wasn't tested. Card quality falls most in this arm.

## Checked afterwards

- DSK's 23 room cards had no rating in this run: the splitter looked them up by front face only. Without DSK
  ([report](reports/without-dsk.md)) both verdicts and all readings are the same within 0.02.

Neither grader is an experiment: drafters chose their decks. Full tables: [reports/report.md](reports/report.md).
