# Stage 1's result, and an amendment to stage 2 (2026-12-25, before stage 2 ran)

## What stage 1 found (run 51847190142, 19 sets, 6,031 drafts)

All checks passed and both power checks hold. Table: [reports/tune.md](reports/tune.md).
Win-rate points against today's deck value:

| head | deck score + fit + lands | C + fit + lands | deck score | C | C+ | D | stage 2's rules |
|---|---|---|---|---|---|---|---|
| **floor** | +0.16 | +0.18 | +0.07 | +0.09 | +0.05 | +0.07 | **pass** |
| **r0.0** | +0.07 | +0.12 | +0.05 | +0.10 | +0.11 | +0.10 | **pass** |
| r0.3 | -0.20 | -0.18 | -0.01 | +0.01 | -0.09 | -0.06 | fail |
| r0.6 | -0.40 | -0.38 | -0.11 | -0.09 | -0.25 | -0.19 | fail |
| r1.2 | -0.65 | -0.63 | -0.24 | -0.22 | -0.45 | -0.35 | fail |
| points | +0.32 | +0.26 | -0.22 | -0.27 | -0.14 | -0.27 | fail |
| r0.0-points | +0.35 | +0.29 | -0.22 | -0.27 | -0.13 | -0.27 | fail |
| r0.6-lands | +1.24 | +1.19 | -0.77 | -0.82 | -0.09 | -0.96 | fail |
| r0.6-halflands | +0.85 | +0.86 | -0.32 | -0.31 | +0.04 | -0.40 | fail |

- **The lower the replacement level, the worse.** The best is the set's average, 0. The 23rd
  spell of a finished deck is 0.6 SDs below it, but a likely reason is that a slot still
  empty mid-draft is filled by a later pick, which is better than that. With a low level any playable looks
  valuable now, and the decks end with weaker cards (mean rating down) as full as before.
- **What helps is the other half of the idea:** a card can't have a negative value, and an
  empty slot always counts as an average card, not less and less so as the draft goes on.
- **Lands and points** gain only through the terms this experiment added to the judges
  (lands, pair fit). The frozen judges read a loss. C+, the outside check on lands, reads
  the land heads at about zero.

## The flaw in the stage 1 rule

It named r0.0-points, r0.0-lands-points and points. The rule compared heads on the two
deciding judges only, not on the guards stage 2 applies. All three choices rest on
"-points", and both points heads tested fail those guards on 6,031 drafts by a wide margin
(D -0.27, limit -0.10; TDM clearly worse). More drafts would only make that failure surer.

## Amendment

Written after seeing stage 1, before any stage 2 draft was sampled. Stage 2's drafts are
new, so its readings are not biased by this choice.

- **Heads:** floor and r0.0, the only two that passed, and **r0.0-floor**, both together,
  which wasn't in stage 1. The heads the old rule named are not run.
- **No land head** goes on: none passed.
- **Stricter:** to be ported a head must also beat base (95% lower bound above 0) on the
  frozen deck score and C, not just on the deciding judges with the added terms.
- **What is ported:** r0.0-floor if it qualifies and beats both singles on the deciding
  judges. Otherwise floor (one line), unless r0.0 qualifies and beats it or floor doesn't
  qualify. Otherwise r0.0-floor if only it qualifies. Otherwise nothing.
- Everything else stands: 1,000 drafts a set, salt `repl2`, the drafts of stage 1 and of the
  composition run left out, the four rules, the spells-short check, the power checks.
