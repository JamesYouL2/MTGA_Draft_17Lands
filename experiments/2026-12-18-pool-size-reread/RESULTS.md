# Re-reading 2A and 2B with the missing-spell charge on the pool's own size: results

Run [50419793772](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/50419793772).
The protocol is in [PROTOCOL.md](PROTOCOL.md), registered before the run.

**Both original verdicts change.**

- **2A:** the ranking gap no longer counts.
- **2B:** V2–V5 no longer qualify. V1 does, but its gain is too small to be
  practical, so the verdict is "no practical gain".
- **V3 should not be ported.** Its confirmation was graded with the old
  charge and, by this protocol, no longer supports a port.
- **Removing the Safe Core promotion still stands.**

Readings are head minus base, paired by pool, in win-rate points. The
original numbers come from the reports in `../2026-12-17-same-pool/` and
`../2026-12-17-deck-score-v2/`.

## 2A: same-pool decks

Reports: [reports/2a-full.md](reports/2a-full.md), and
[reports/2a-pool42.md](reports/2a-pool42.md) for pools of 42+ cards.

### Checks

- **R0 passes in all 19 sets.** The pools and builds are the same as the
  original run's. So are Suggest Deck's first, top and shown decks. On pools
  of 42+ cards, every deck and every grade is identical.
- **K0, K2, K3, K5 as before.** K4 fails as it did originally, so KTK and
  TMT stay flagged. The headline is the same 17 sets, 166,994 pools.

### Verdicts: ranking no longer counts

| rule | original | corrected |
|---|---|---|
| **Ranking** (→ 2B) | counts, for bestC and bestC+ | **does not count** |
| Promotion | counts | counts |
| Generation | does not count | does not count |
| Mana | fires for ranking and promotion | fires for promotion only |
| Close | no | no |
| Power Up | gain on drafters' decks; small loss on the first deck | unchanged |

### What changed

| reading | judge | original | corrected | 42+ pools only |
|---|---|---|---|---|
| R5 bestC − first | C | +0.464 | **+0.332** | +0.327 |
| | C+ | +0.407 | +0.274 | +0.265 |
| | D | +0.388 | +0.275 | +0.280 |
| | deck score judge | +0.311 | **−0.147** | −0.129 |
| R5 bestC+ − first | C | +0.345 | **+0.209** | +0.211 |
| | C+ | +0.510 | +0.379 | +0.364 |
| | D | +0.291 | +0.175 | +0.186 |
| | deck score judge | +0.218 | **−0.244** | −0.218 |
| R2 first − top, where the promotion fires | C | −1.054 | −0.957 | −1.024 |
| | C+ | −0.482 | −0.386 | −0.473 |
| | D | −1.293 | −1.255 | −1.415 |
| R1 first − human | C | +0.913 | +1.052 | +1.091 |

- **Ranking fails on the deck score judge.**
  - bestC still passes on C, C+ and D, but the deck score judge now reads it
    as −0.15 (85 SEs). The rule asks that judge to agree because it doesn't
    share C's form.
  - bestC+ is below 0.25 on C (+0.21).
  - In the original, both picks gained on the deck score judge (+0.31 and
    +0.22). That gain came from short pools, where the old charge marked
    Suggest Deck's basic-padded first decks down.
- **The fit judges keep 60–75% of the headroom.** The corrected reading on all
  pools is now close to the one on 42+-card pools. What is left is a
  disagreement between C's form and the deck score's, not the artifact.
- **By set, the headroom on C that remains sits in three multicolor sets.**

  | set | bestC+ − first on C | deck score judge |
  |---|---|---|
  | TDM | +1.05 | −0.52 |
  | SNC | +0.85 | −0.22 |
  | KTK (flagged) | +0.87 | −0.39 |

  - OTJ reads +0.32.
  - DFT, MSH and SOS read about +0.25, and DSK and FRA +0.19.
  - BLB reads +0.08, and the other nine sets +0.07 or less.
  - The deck score judge reads it as negative in every set.
  - Sets whose pools are all or nearly all full (DMU, LTR and KTK, nearly so
    NEO and SNC) are unchanged or nearly so, as the check requires. The large drops are in sets with short pools: BLB
    +0.30 → +0.08, EOE +0.16 → +0.02, OTJ +0.66 → +0.32, MSH +0.52 → +0.25.
- **The promotion verdict holds.** Where it fires, the promotion still costs
  about 1 point on C and D, on full pools as well.
- **The first deck reads better against drafters' decks.** R1 is +1.05 on C,
  up from +0.91. The old charge had been marking the builds down on short
  pools.

### What this means for 2A's agenda

- By the registered rule, the ranking gap no longer sends work to the deck
  score refit (2B).
- What remains:
  - a +0.2–0.3 gap on the fit judges, which the app's own score disagrees
    with;
  - about +0.9 in TDM and SNC.
- A refit aimed at the multicolor sets would be a new registration.

## 2B: refit deck score

Reports: [reports/2b-full.md](reports/2b-full.md), and
[reports/2b-pool42.md](reports/2b-pool42.md) for pools of 42+ cards.

**R0 passes in all 19 sets for V0–V5, and P0 passes.** The corrected charge
changed a candidate's own first deck in 0–6% of a set's pools, most in OTJ.
V0's never moved. Headline: 16 sets, 156,319 pools.

### Verdict: no practical gain (was: V2 chosen)

First deck, V_k − V0, original → corrected:

| V | C_e | C+_e | D_e | deck score judge | qualifies now |
|---|---|---|---|---|---|
| V1 | +0.191 → +0.040 | +0.199 → +0.042 | +0.149 → +0.029 | +0.432 → −0.026 | yes, but under the 0.10 minimum |
| V2 | +0.201 → +0.069 | +0.205 → +0.069 | +0.167 → +0.067 | +0.149 → −0.240 | no |
| V3 | +0.246 → **+0.117** | +0.242 → +0.109 | +0.199 → +0.099 | +0.189 → **−0.215** | no |
| V4 | +0.246 → +0.117 | +0.242 → +0.108 | +0.197 → +0.098 | +0.184 → −0.220 | no |

V5 also fails: +0.033 on C_e and −0.305 on the deck score judge. Its numbers
are in the report.

- **Why V2–V5 fail.** Rule 2 asks that the deck score judge's upper bound not
  be below −0.05. Theirs run from −0.21 to −0.30.
- **More than half of every gain was the artifact.** V3 keeps 48% of its
  C_e gain and V1 21%.
- **42+-card pools give the same verdict.** V3 reads +0.099 on C_e and −0.251
  on the deck score judge there.
- **V3 still leads on the fit judges.** It is positive on C_e in every
  headline set except DMU (−0.001). Its largest are TDM (+0.27) and MSH
  (+0.26).

## How to read the disagreement

Neither side is a neutral referee:

- The deck score judge is V0's own formula on fresh ratings, so it leans
  toward V0's picks.
- C_e, C+_e and D_e read the facts the candidates were fit on, so they lean
  toward the candidates' picks.

The failure therefore doesn't show that V3's decks are worse. It shows that
the two kinds of judge disagree, and that the +0.12 is small even by the
judges that favor V3. The original runs hid this, because the old charge made
the deck score judge side with the candidates.

## What follows

1. **No deck-score port.** The outcome falls under the protocol's last case,
   so the pool3 confirmation is not re-read, and any new candidate needs its
   own registration.
2. **The promotion removal (`feat/no-safe-promotion`) goes ahead.** On the
   pools where it fires, every judge reads the promotion as a loss, the deck
   score judge included (−0.76).
3. **A V3 repair is optional and low in value.** V3's whole gain is about 0.1
   points. The multicolor sets (TDM, SNC) are the only place 2A leaves a
   large gap, and the judges disagree there too.

## Limits

- The judges and V1–V5 were fit with the old charge and not refit. The
  protocol says drafters' decks were rarely affected by it; that was an
  expectation and has not been measured.
- The 42+-card readings are descriptive.
