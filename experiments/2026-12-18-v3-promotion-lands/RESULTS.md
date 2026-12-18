# V3 × the Safe Core promotion, and V3's land switches: results (2026-12-18)

- **Runs.** 50355763074 built the pools; report-only run 50366943762 wrote
  [reports/full.md](reports/full.md), the registered report, and
  [reports/pool42.md](reports/pool42.md), a sensitivity reading added after
  the run.
- **P0.** It passed in both readings. A few first-deck mismatches are
  explained by ties or label collisions, as in the promotion experiment.

**The registered verdict is to port V3 on the app without the promotion. I
don't recommend porting V3 yet.** Most of V3's measured gain comes from short
pools, where the graders and Suggest Deck charge for missing spells
differently. On pools of 42 cards or more, which is what the live app sees, V3
gains a quarter as much on C_e, and the deck score judge reads it as worse.
Removing the promotion holds either way.

## Why pool size matters

The dumps' pools are the deck plus sideboard without basics, and many are
short of 42 cards: 38% in TDM, and every pool in BLB and EOE. On a short pool:

- **Suggest Deck** charges for missing spells against the pool's own size,
  expecting about 21 spells at 40 cards, so it fills the deck with basics.
- **The graders and V3's score column** charge against a full 45-card pool,
  expecting 23 spells.

So in short pools every judge, and V3, marks V0's basic-padded decks down by
up to 22 points, and V3 "wins" by playing a 23rd spell. In the live app a
finished draft's pool is full, and the two charges agree. This also affects
2A's ranking headroom, 2B and the confirmation, which used the same graders
on the same kind of pools.

## Part A

First deck, paired by pool, win-rate points:

| reading | all pools: deck score | C_e | C+_e | D_e | 42+ cards: deck score | C_e | C+_e | D_e |
|---|---|---|---|---|---|---|---|---|
| V3np − V0 (combined) | +0.293 | +0.462 | +0.396 | +0.364 | **−0.140** | +0.335 | +0.264 | +0.269 |
| V0np − V0 (removal) | +0.084 | +0.126 | +0.090 | +0.114 | +0.056 | +0.123 | +0.080 | +0.119 |
| V3np − V3 (removal under V3) | +0.129 | +0.230 | +0.168 | +0.182 | +0.130 | +0.251 | +0.188 | +0.199 |
| V3 − V0 (V3) | +0.163 | +0.232 | +0.228 | +0.181 | **−0.270** | +0.084 | +0.076 | +0.071 |
| V3np − V0np | +0.209 | +0.336 | +0.307 | +0.250 | −0.196 | +0.212 | +0.184 | +0.150 |
| interaction | +0.046 | +0.104 | +0.078 | +0.068 | +0.074 | +0.128 | +0.108 | +0.079 |

- **Pools.** All pools: 148,305 in 15 headline sets. 42+ cards: 58,521 in 13
  sets; BLB and EOE have no such pools.
- **SEs.** At most 0.009, so every reading is 8 SEs or more from zero.
- **Removing the promotion is robust.** It reads +0.12 on C_e under the deck
  score and +0.25 under V3, on full pools too, and every judge's lower bound
  is above the margin.
- **V3 shrinks.** It reads +0.08 on C_e on full pools, against +0.23 on all
  pools. The deck score judge reads −0.27. The combined change would fail
  rule 1's deck-score condition on full pools: −0.140, upper bound −0.13.
- **The interaction is positive in both readings.** Removing the promotion is
  worth more under V3, which puts more soup and splash decks on top.

## Part B: where V3's gain and losses come from (full pools)

| V0's lands → V3's | pools | deck score | C_e | C+_e | D_e | Δ colors |
|---|---|---|---|---|---|---|
| same land count | 6,703 | −0.78 | +1.03 | +1.00 | +0.88 | +0.46 |
| 18 → 17 | 908 | −1.08 | +1.59 | +1.61 | +1.03 | +0.60 |
| 17 → 19 | 729 | −11.13 | −3.87 | −4.27 | −3.65 | −2.27 |
| 17 → 20 | 123 | −21.21 | −5.69 | −6.66 | −2.83 | −2.41 |
| 17 → 18 | 211 | −0.29 | +1.19 | +1.11 | +0.86 | −1.02 |

- **The artifact.** The 19→17 and 20→17 switches, 2,700 pools with large
  gains on all pools, vanish on full pools.
- **V3's real failure mode.** It drops a multicolor 17-land deck for one with
  about 2.3 fewer colors, padded to 19–20 lands with basics. Every judge reads
  it as much worse, the deck score judge included. This happens in about 1.5%
  of full pools and eats most of the gain.
- **The useful part.** Where the land count stays the same, V3's switches
  gain about +1.0 on each fit judge.
- **Mana simulator, same land count.** V3's decks have +1.1 points of turn-3
  color screw and −0.8 castable turn-3 plays. These are small mana costs of
  the extra colors.
- **Mana simulator, 18 → 17.** Mulligans +1.8, turn-4 screw +4.7, turn-5 flood
  −6.3. These are exact consequences of the land count.

## What follows

1. **The promotion PR (`feat/no-safe-promotion`) stands.** Its gain holds on
   full pools and under V3.
2. **Don't port V3 as fit.** Its real gain is small, and its 17→19/20 switches
   are clear losses.
3. **Fix the measurement first.** The graders, and any V's score column,
   should charge for missing spells with the pool's own size, as Suggest Deck
   does, or readings should keep to full pools. 2A's ranking headroom and 2B
   should then be re-read before the next refit.
4. **A V3 repair.** It would keep V3's same-land ranking and stop it from
   choosing basic-padded decks with fewer spells, for example by a
   missing-spell guard. It needs its own registration after step 3.
