# How much do pack weights and sampled future picks change draft quality?

Keep the 4.36 draft policy for now. Increasing the weight by pack showed
little overall benefit. Using two other drafters' continuations made most
decks different, lowered the three learned judges' estimates and cost
2.30 times as much CPU as changing the weight.

[Protocol and reproduction](PROTOCOL.md) · [Per-set results and intervals](reports/report.json)

## Paired pilot

404 complete drafts from 17 sets, 24 attempted per set. Four lacked a
usable 4.36 simulation, one each in DMU, DSK, OTJ and SNC. All 1,212 decks
in the remaining comparisons had 40 cards and were graded. The same pack
histories were replayed under each policy, with wheel corrections.

Changes from 4.36 in predicted game win-rate percentage points. Parentheses
give approximate 95% intervals using paired differences within each set
and equal weights across sets. C was the primary estimate.

| Judge or cost | Weight by pack (0.5, 1, 1.5) | Two matched continuations |
|---|---:|---:|
| C | −0.020 (−0.146 to +0.105) | −0.347 (−0.551 to −0.142) |
| C+ | −0.040 (−0.172 to +0.091) | −0.460 (−0.676 to −0.244) |
| D | +0.020 (−0.138 to +0.177) | −0.533 (−0.805 to −0.261) |
| Deck score | +0.003 (−0.083 to +0.089) | −0.059 (−0.215 to +0.098) |
| Final deck changed | 44.9% | 96.3% |
| CPU seconds per draft in the pilot | 2.65 | 6.12 |

The pack schedule could still have a modest effect. The continuation
method made a larger change, and the deck score was less negative than
the learned judges. The continuations were fixed for all candidates at
each pick. They cannot adapt to the card chosen. In particular, the
first decision has no color evidence to distinguish donors. This pilot
leaves richer rollouts and other weighting schedules open.

### Checks after seeing the results

Dropping any single set leaves C between −0.051 and +0.018 for the
pack schedule and between −0.399 and −0.270 for continuations. C was
positive in 7 and 5 sets respectively.

The two highest C readings for the pack schedule were SNC (+0.476)
and TDM (+0.441), with the other judges also positive in both. Those
47 drafts are a lead for a fresh test. The comparison was noticed after
looking across 17 sets and cannot justify a set-specific rule.

### Validation and limits

- The first usable baseline replay matched the saved simulation in each
  of 17 sets. Both new policies reproduced the full first FDN simulation
  with the quick-build shortcuts disabled. The 81 focused tests passed.
- The pilot reused offc3 packs and the shipped 4.36 advisor and builder.
  A release decision needs independent drafts and a pick-order check on
  the intended release baseline.
- The judges share information. These estimates measure offline grading
  of simulated decks. No games were played with these decks.

## Suggested order for simpler future changes

1. **Keep one replay and grading path.** Preserve baseline parity, the
   pool-size correction and separate rating halves as checks. Use the
   same policy interface for new trials. Finish the
   [multicolor judge check](../2026-12-20-multicolor-confirm/RESULTS.md)
   before using a learned judge to change color preferences.
2. **Remove redundant draft bonuses.** Start with power and composition,
   one at a time, then test the proposed deletions together. The composition
   rules return early, so removing one can expose another. Require the
   final combination to preserve deck quality and pick order.
3. **Test repeated Auto-Optimize.** Reuse the ported swap logic on the
   same pools for one press, three and convergence. Check marginal gains,
   mana, cycles and runtime before adding automatic refinement.
4. **If spending more on weighting, test the same schedule on fresh SNC
   and TDM drafts with other sets as controls.** Check whether the gain
   differs across groups before considering code for particular formats.
5. **Run the combined release comparison once the changes are selected.**
   Include each change alone and together against the release baseline.
6. **Defer synergy modeling and branching rollouts.** Require a separate
   held-out prediction gain for synergy, or a better continuation model
   on a small pilot, before adding another model or runtime dependency.
