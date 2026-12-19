# Confirming V2 and V3 on fresh pools: results (2026-12-18)

> **Superseded (2026-12-18).** This confirmation of V3 no longer supports a port. See
> [the pool-size re-read](../2026-12-18-pool-size-reread/RESULTS.md): these
> numbers charged short pools for missing spells as if they had 45 cards,
> which Suggest Deck does not do.

- **Run.** 50338127481, with report [reports/full.md](reports/full.md).
- **Pools.** Salt pool3; the pools job checked that no pool1 or pool2 draft
  is used.
- **Sets.** The headline has 15 sets, 148,305 pools. MSH joined HOB, KTK and
  TMT as flagged: after leaving out two earlier samples it had fewer than
  1,000 drafts outside Phase 1's sample.

**Verdict by the registered rules: V3 is confirmed and goes forward. V2 is
not confirmed. E3 fails for V3, so V3 is not safe to port as is.**

## Ranking

First deck, paired by pool, win-rate points (SE):

| | deck score | C_e | C+_e | D_e |
|---|---|---|---|---|
| V2 − V0 | +0.123 (0.007) | +0.186 (0.003) | +0.192 (0.003) | +0.151 (0.003) |
| V3 − V0 | +0.163 (0.007) | +0.232 (0.003) | +0.228 (0.003) | +0.181 (0.003) |
| V3 − V2 | +0.040 (0.003) | +0.046 (0.001) | +0.036 (0.001) | +0.031 (0.001) |

- **Against 2B.** These are within about 0.03 of 2B's readings (V3 there:
  +0.25 and +0.24), so selecting on 2B's pools inflated little.
- **Why V2 fails.** The per-set rule: in DMU, V2 reads −0.085 (0.010) on C_e
  and −0.101 (0.011) on C+_e.
- **V3 by set.** Its lowest are DMU (−0.018 on C_e, −0.035 on C+_e) and KTK
  (+0.003, flagged), and it is positive everywhere else.
- **V3 against V2.** V3 beats V2 directly by 25–35 SEs on C_e and C+_e, so it
  would go forward even if both were confirmed.

## Lands

V3 changes the first deck in 14.6% of pools. In 4.2% the land count changes,
by −1.0 lands on average.

| V3 − V0, where the first deck changes | pools | deck score | C_e | C+_e | D_e |
|---|---|---|---|---|---|
| land count differs | 6,292 | +5.70 (0.14) | +3.07 (0.06) | +3.11 (0.06) | +2.09 (0.05) |
| same land count | 15,299 | −0.77 (0.01) | +0.92 (0.01) | +0.87 (0.01) | +0.85 (0.01) |

- **Where the land count changes,** every judge reads a large gain,
  including the deck score judge, which is never fit on game results. So the
  fewer-land builds V3 picks among Suggest Deck's own builds are not what the
  land association alone would favor. They are better decks by the
  hand-designed score too.
- **Where it doesn't,** V3 still gains about 0.9 on every fit judge. The deck
  score judge reads −0.77, as expected: V0 ranks by that score.

## E3, deliberately bad decks

V3 rates the 15-land change above the original in 95% of pools, against 3%
for the deck score judge and 100% for C+_e. So it fails "safe to port as is",
as the protocol expected. V2: 64%. The other three changes pass.

What this means for a port:
- V3 may rank Suggest Deck's builds, which keep their own land counts; that
  use is what this run confirms.
- V3 must not choose land counts. That covers adding or cutting lands,
  Auto-Optimize land swaps, and builds that search over land counts.

## Limits

- Every judge but the deck score judge is fit on 17Lands game results.
- The app copy keeps the Safe Core promotion. If its removal merges, the port
  is measured again without it.
- Ranking only: deck value in drafting and whole drafts are 2C.

## Next

1. **Production port of V3.** It would rank Suggest Deck's builds only, with
   land counts left to the builders. It should be checked against this run's
   readings on the same pools.
2. **2C.** Whole simulated drafts with V3 in deck value.
