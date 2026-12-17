# Frozen judges (step 1 of NOTES.md, written 2026-12-18 before running)

From here on, simulated-draft runs are graded by judges fit once and saved,
not refit for each report.

## The judges

Fit by `freeze.py` on the Phase 1 decks (run 50149580802's deck facts:
1,071,539 decks, 19 sets, salt `meas1`, wire1 drafts left out), each deck's
facts on the other rating half, controls for set, play or draw and player. Each
file records its columns, standardization, coefficients (or LightGBM model),
c0, the training decks' ID digest, the ratings split, the app copy and its
Phase 1 validation.

| file | judge | reads | role |
|---|---|---|---|
| `frozen/C.json` | C, linear | score, composition, spell facts | the independent primary (Phase 1 verdict) |
| `frozen/C+.json` | C+, linear | C's facts plus land facts | whole decks, mana included |
| `frozen/D.json` | D, LightGBM | C's facts | a diagnostic with a different form |

The deck score judge (each run's `judge_win`, or for whole decks the Suggest
Deck rating moved to half-B card quality) stays the production baseline.

## Grading

`grade.py --judges frozen/C.json frozen/C+.json frozen/D.json --prep PREP --src APP --compare ...`
reads two kinds of simulated deck:

- whole decks from `sim_full.py`, the 4.36 harness (`Tools/AdvisorReplay/simulate.py`)
  with the Suggest Deck entry (label, rating, colors, every candidate's label
  and rating) and the drafted pool saved: every judge, C+ included;
- spells-only decks from the deck-value runs (`p3_decomp.py`): C and D; C+ n/a.

## Checks (`.github/workflows/measurement-freeze.yml`)

Fixed before the run:

1. **Frozen = refit.** On the twelve Phase 1 comparisons, the frozen C and the
   deck score judge equal a fresh `regrade.py` refit to 1e-6 points; D to 0.005.
2. **Frozen ≈ Phase 1.** The same readings are within 0.01 points of
   `reports/readings.json`. They can't be equal: Phase 1 broke ties between
   colors with equal spell counts in Python's set order, which changes with the
   hash seed; `judge3.top_two` now breaks them in WUBRG order. A smoke test on
   two sets moved one C reading by 0.004.
3. **Whole decks.** A 25-draft 4.36 simulation in three sets (DSK, FDN, TMT)
   saves whole decks; grading notes no deck that isn't 40 cards and every judge
   (C+ included) reads them.

If a check fails, the frozen files are not committed and the cause is found
first.

## Limits

- The deck score inside every judge uses 17Lands' registered colors. Those
  match the colors read from a deck's own cards in only about 77% of decks
  (smoke test, TMT and HOB): 17Lands often registers a splash color that no
  spell or land in the deck has. Simulated decks are graded with the builder's
  colors. A judge refit on colors read from the cards would need its own
  bake-off.
- The old deck-value harness (`simulate.deck_choice`, `deck_parts`) is gone from
  this branch since the 4.36 merge; its scripts stay runnable on
  `exp/deck-value-wiring`.
