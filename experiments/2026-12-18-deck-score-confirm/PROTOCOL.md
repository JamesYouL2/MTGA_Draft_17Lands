# Confirming V2 and V3 on fresh pools (registered 2026-12-18, before running)

2B ([RESULTS.md](../2026-12-17-deck-score-v2/RESULTS.md), runs 50225092772
and 50247040782) found that all five refit deck scores beat the current one at
ranking Suggest Deck's builds. Its rule chose V2. V1 missed the rule's 80% line
by 0.0006 points. V3 gained more (+0.25 against +0.20 on C_e) and was not
clearly negative in any headline set, where V2 was in DMU, SNC and KTK. The
same pools picked the candidates and graded them, so their gains are a little
inflated.

This run grades V2 and V3 on fresh pools, adds a per-set rule, and caps the
bad-deck check (E3) by a judge that does not share the 17Lands land
association. It changes nothing in the app.

## What is fixed from 2B

- **The candidates.** V2 and V3 are used exactly as 2B fit them (run
  50225092772's `v2-fit` artifact). Nothing is refit.
- **The judges.** C_e, C+_e and D_e from the same artifact, and the deck score
  judge.
- **The app copy.** 4.36 (bb9b8bf), with the Safe Core promotion. Removing it
  is a separate PR that hasn't merged. V plugs in exactly as in 2B.
- **Gradings, colorings and E3's four changes** are as in 2B.

## Pools

- **Salt `pool3`**, up to 10,000 a set, same code and arguments as before.
- **Both earlier samples are left out:** the same-pool run's (pool1, run
  50217460472) and the promotion and 2B runs' (pool2, run 50223562448). So no
  pool here has picked or graded anything before.
- **Flagged sets.** A set with fewer than 1,000 drafts left outside Phase 1's
  sample falls back to drafts inside it. Such sets are flagged, as HOB, KTK
  and TMT were, and are left out of the headline.

## Heads

| head | what ranks Suggest Deck's builds |
|---|---|
| V0 | the deck score (4.36 unchanged); E3 rates by V0 |
| V2 | 2B's V2 |
| V3 | 2B's V3 |

## Checks (P0: the report fails and shows no reading if any fails)

- Every head has all 19 sets and passes the same-pool K0.
- All heads have the same pools.
- In every pool all heads build the same decks.
- The pools leave out every pool1 and pool2 draft.

## Readings

- **E2.** first(V) − first(V0), paired by pool, graded on the other half by
  C_e, C+_e, D_e and the deck score judge, under the three colorings, with
  the same tables as 2B.
- **V3 − V2.** The same, paired by pool.
- **By set.** Each set's reading on C_e and C+_e.
- **Lands.** The share of pools where the first deck's land count differs from
  V0's. E2 is split between pools where it differs and pools where it
  doesn't.
- **E3.** Each change's share of pools where V rates the changed deck above
  the original, for V0, V2 and V3. Beside it are the deck score judge's and
  C+_e's shares on the grading half.

## Rules (fixed now)

**A candidate's ranking is confirmed** if all of these hold:

1. first(V) − first(V0) is positive by 3 SEs or more on C_e and C+_e, and by
   2 SEs or more on D_e.
2. The deck score judge's 95% upper bound is not below −0.05.
3. C_e and C+_e have the same sign under all three colorings.
4. **Per set.** No headline set has a 95% upper bound below −0.05 on C_e or
   on C+_e.

**Which one goes forward:**
- If both are confirmed, V3 goes forward if V3 − V2 is positive by 3 SEs or
  more on both C_e and C+_e, and their mean is at least 0.03 points.
  Otherwise V2 goes forward, being the smaller.
- If one is confirmed, that one goes forward.
- If neither is confirmed, neither does, and the report gives each one's
  failed rules.

**E3, safe to port as is**, is a separate verdict for the one that goes
forward. For every change, V's share must be at most max(10%, 2 × the deck
score judge's share). C+_e's share is shown but not used: in 2B it rated the
15-land change better in 100% of pools.

- 2B's shares on the 15-land change were 63% for V2 and 95% for V3, against
  2–3% for the deck score judge. So both will most likely fail E3 here.
- That failure would not undo a confirmed ranking. It would mean the port
  must not let V choose land counts, or must change V's land preference, and
  that the land readings above need a look.

## Limits

- **Every judge but the deck score judge is fit on 17Lands game results.**
  Where fewer lands go with more wins in that data, these judges agree with
  V. Only the deck score judge disagrees, and it was designed by hand.
- **The app copy keeps the promotion.** If the promotion PR merges, the port
  is measured again on the app without it.
- This confirms ranking only. Deck value in drafting and whole drafts are 2C.

## Files

- `confirm_report.py` and `tests/` here.
- `same_pool.py --scorer/--guard` (2026-12-17-same-pool).
- The 2B report's loaders and checks (2026-12-17-deck-score-v2).
- Workflow: `.github/workflows/deck-score-confirm.yml`.
