# Safe Core promotion: results (2026-12-17)

Pools: run 50223562448 (salt pool2, 10,000 a set, the same-pool run's drafts
left out). Report: run 50233785388, [reports/full.md](reports/full.md). The
report was rerun twice after amendments to one P0 check, both made before any
reading was seen ([PROTOCOL.md](PROTOCOL.md), amendments).

**Verdict by the registered rule: remove the promotion.** All four judges'
95% lower bounds are above −0.05, C and C+ stay above it under every
coloring, and no headline set is below it on C or C+. It also clears the
improvement bar (3 SEs on C and C+).

## P0

Passed. Head's first deck is base's top-rated deck in every pool, except
for 8 pools:
- 5 pools (DFT 2, FDN 1, HOB 2) where a label collision hides the top
  deck in both heads. Suggest Deck keys its entries by display label; this
  is a separate bug.
- 3 pools (LTR, OTJ, SOS) where Safe Core and a soup deck tie exactly for
  the top rating.

## Readings (16 headline sets, 156,319 pools; color rule)

First deck, head (no promotion) minus base (4.36), win-rate points (SE):

| | deck score | C | C+ | D |
|---|---|---|---|---|
| all pools | +0.074 (0.005) | +0.108 (0.003) | +0.075 (0.003) | +0.111 (0.003) |
| pools where the first deck changes (7.0%) | +0.93 (0.09) | +0.98 (0.04) | +0.43 (0.05) | +1.21 (0.05) |

- The same-pool run read −1.05 on C where the promotion fired, and this run
  reads +0.98 where removing it changes the first deck.
- Where the first deck changes, head's first deck is a soup deck in 79% and a
  splash entry in 20%. 98% have three or more colors. On average it has +2.0
  colors, +1.7 duals, +0.9 removal and +0.42 mean card quality.
- Atypical first decks (K5): 14.8% in base, 15.3% in head.
- gap3 (promote within 3 points, descriptive only): +0.024 on C over all
  pools, a quarter of removing the promotion.

## By set

The gain is largest in the multicolor sets: on C, TDM +0.68, KTK +0.61 (flagged),
SNC +0.49 and SOS +0.14. In most others it is +0.00 to +0.09. Two headline sets read slightly
negative on C+ only: BLB −0.019 (0.008) and DMU −0.031 (0.006). Both are
within the −0.05 margin, and DMU's C+ reading rests on the dual-land facts.

## Limits

- The judges are fit on 17Lands game results of decks like these: the gain
  is "players who ran decks like these won more", graded on the other rating
  half. Three-color decks in the data are built by drafters who chose them.
  The soup decks Suggest Deck builds are its own, and K5 shows they are not
  more atypical than base's.
- Safe Core stays shown and labeled. Users who want the two-color deck still
  see it, but it is no longer first.

## Next

- PR: `feat/no-safe-promotion` (ce8b393, on upstream main bb9b8bf).
- Separate fix: the label collision in `suggest_deck`'s returned dict.
