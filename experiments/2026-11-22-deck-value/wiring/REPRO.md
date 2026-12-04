# Deck value wiring on 4.35: reproduction (registered 2026-12-04, before running)

## Why

Run 46734820138 (WIRING.md) measured the wiring at 37bf979 on the helper as
the fork wrote it (c463041), against main d55b3e7. Upstream merged the helper
as #292 and released 4.35 (8125d6a); the release commit c6a9c29 changed
src/advisor/deck_value.py and the builders before release:

- stacked pool entries (`count` > 1) are split into single copies, and the
  filler count is taken over copies;
- a supplied tier list reaches the quick builders and the deck score's rating.

The app passes the advisor one pool entry per copy and no tier list, and the
replay does the same, so these changes should leave every value unchanged. The
wiring branch now merges 4.35 (1a41b0d). This run checks that, rather than
assuming it.

## Design

WIRING.md's design, unchanged except the code: base 8125d6a (4.35), head
1a41b0d (feat/deck-value-wiring merged with 4.35), gihwr-only patched onto the
base. Same salt `wire1`, first 500 drafts per set, 19 sets, same rating halves
(fold_ratings.py is deterministic). Report: p3c_report.py as in WIRING.md, plus
repro_report.py comparing each draft's half-B grade and deck win with run
46734820138, per head.

## Rule

- **Reproduces:** every draft graded in both runs has the same grade, for main
  and for wiring (expected 9464/9464 each, as the land check found). Run
  46734820138's numbers then stand for the merged code, and the wiring PR cites
  both runs.
- **Does not reproduce:** WIRING.md's rule is applied to this run's own numbers
  (holds if primary >= 3 SE and rank regret < 3 SE), the PR cites this run, and
  the differing drafts are inspected before handing it over.

## Result (run 47402320882, 2026-12-04)

**Reproduces.** Every draft graded in both runs got the same half-B grade and
deck win: main 9464/9464, wiring 9464/9464, gihwr-only 9464/9464. The numbers
are run 46734820138's: wiring +0.803 points on half B (44.9 SE), rank regret
-1.2 SE, gihwr-only +2.3 SE worse on rank regret. 0.72 s per advisor call on a
CI runner (main 0.004). Report: reports/repro.md.
