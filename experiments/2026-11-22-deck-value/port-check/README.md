# Port check: src/advisor/deck_value.py against the Phase 3-lite prototype

2026-12-01, helper commit c463041 on fork branch `feat/deck-value` (from main
`d55b3e7`). 40 TDM Premier Draft drafts, salt `dvcheck`
(`Tools/AdvisorReplay/sample.py`), the app's TDM dataset, all picks.

Both scripts put `p3_heads.py` (this folder's parent) on the path:
`python <script> <repo> dataset.json.gz drafts.json.gz <drafts>`.

- `builds_match.py`, 10 drafts: for every pool + pack card (3,150 states) the
  helper's filler count and every quick build (consistency, curve, greedy per
  pair, soup; non-filler cards and colors) are identical to the prototype's.
  The port differs only in how a build is scored.
- `check_deck_value.py`, 40 drafts, 1,560 picks. V's form: the helper scores
  builds with today's deck score as Suggest Deck does (splash priced since #286);
  the prototype used the pre-#286 score minus 0.229 per splash spell.
  - marginal top card the same on 98.5% of picks;
  - blend-1 top card the same on 98.1%;
  - blend-1 differs from main's top card on 18.8% (prototype) and 19.0% (helper).
  - Cost of `marginal_values` per pick (local WSL, one core): mean 0.26 s,
    median 0.22 s, p95 0.56 s, max 1.67 s.
