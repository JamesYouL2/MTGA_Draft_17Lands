# A refit deck score for Suggest Deck's ranking (2B): results (2026-12-17)

> **Superseded (2026-12-18).** The verdict is now "no practical gain", not V2. See
> [the pool-size re-read](../2026-12-18-pool-size-reread/RESULTS.md): these
> numbers charged short pools for missing spells as if they had 45 cards,
> which Suggest Deck does not do.

- **Runs.** Fit and pools: run 50225092772. Report: run 50247040782,
  [reports/full.md](reports/full.md). The run's own report job ran out of
  memory, so the report was rerun on the same artifacts; nothing in the
  readings or rules changed.
- **Pools.** The pools are byte-identical to the promotion run's
  (50223562448) in all 19 sets.

**Verdict by the registered rule: V2 is chosen.** All five candidates qualify.
V2 is the smallest whose gain is at least 80% of the largest (V3's), at 83%.
V1 missed that line by 0.0006 points (79.7%), so the choice between V1 and V2
is a coin flip by the rule's own margin. No production change is decided here.

## Readings (16 headline sets, 156,319 pools; first deck, V_k − V0, win-rate points)

| V | first deck changes | deck score | C_e | C+_e | D_e |
|---|---|---|---|---|---|
| V1 (+ color concentration, pips) | 7.0% | +0.43 | +0.19 | +0.20 | +0.15 |
| V2 (+ card-quality distribution) | 13.2% | +0.15 | +0.20 | +0.21 | +0.17 |
| V3 (+ creatures, removal) | 14.7% | +0.19 | +0.25 | +0.24 | +0.20 |
| V4 (+ curve) | 14.8% | +0.18 | +0.25 | +0.24 | +0.20 |
| V5 (+ mana sources) | 17.9% | +0.11 | +0.17 | +0.30 | +0.16 |

SEs are 0.003–0.007, so every reading is 15–85 SEs from zero.

- **V5.** It gains most on C+_e, which shares its land facts, and least on
  the others: the dual-land association again.
- **V3 and V4 read the same.** The curve terms add nothing.
- **E1.** Held-out gains over the controls, in 1e-4 per game: V0 23.8,
  V2 30.7, V3 31.8, V5 32.9. V0's slope is 0.88; every refit is near 1.01.
- **Typical decks.** Atypical first decks fall from 14.8% (V0) to 12.7–13.9%
  for V1–V4.

## By set (C_e)

V3 and V4 are positive or about zero in every set; their lowest are DMU
(−0.001) and KTK (−0.018, flagged). V2, the chosen V, is clearly negative in
three:

- DMU: −0.068 (0.009)
- SNC: −0.064 (0.016)
- KTK: −0.163 (0.017), flagged

V1 is positive in every set. The protocol has no per-set rule.

## E3, deliberately bad decks

Every V passes as registered, but the 15-land change shows how loose that
check is:

- V's share of pools where the 15-land deck rates above the original:
  V0 2%, V1 50%, V2 63%, V3–V4 95%, V5 100%.
- C+_e's share is 100%, which makes the ceiling vacuous (see the protocol's
  Limits). The deck score judge's share is 2–3%.
- This change also swaps in the two best castable sideboard spells, so it is
  not land count alone.
- Suggest Deck's builds use their own land counts, and V only ranks them, so
  V cannot build a 15-land deck. A production port that lets V change land
  counts would inherit this.

The other three changes are rated below the original in 96–100% of pools by
every V.

## Limits

- V and the evaluation judges are fit on the same kind of data with the same
  facts. A shared bias survives, and the 15-land result is one.
- D_e and the deck score judge are the checks on this. Both agree in sign and
  size order, but on the deck score judge V2 gains less than V1.
- Choosing among five Vs on the same pools inflates the chosen one's gain a
  little.

## Next (registered in PROTOCOL.md)

1. Production port of the chosen V.
2. A fresh-sample confirmation (pool3).
3. A whole-draft run (2C).

Before registering these, decide whether V2 (by the rule) or V3 (no
negative headline set, +0.04 more on C_e) goes forward, and whether E3 needs
a ceiling that doesn't depend on C+_e.
