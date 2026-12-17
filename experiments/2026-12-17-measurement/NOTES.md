# Phase 1 notes and possible next steps (2026-12-17)

Notes on what the measurement run ([RESULTS.md](RESULTS.md), run 50149580802)
means for the next cycle, and the follow-ups it points to. Nothing here has been
run yet; each step needs its own registered protocol before it runs.

## Notes

### What we can and can't measure

- **Real game outcomes are too weak to judge advisor changes.** About 7,000
  real decks per arm see a 1-point difference in game win rate at 2 SEs,
  28,000 see 0.5, 112,000 see 0.25. The deck-value changes so far are 0.0-0.8
  points. Prospective play (the roadmap's "ultimate metric") can't measure any
  of them. The only real-outcome check that works is the existing replay's
  event wins per swapped pick, and it only flags large harm.
- **Offline judges are very precise.** On 9,000 paired simulated drafts, SEs
  are 0.01-0.03 win-rate points. So every decision rests on a judge, and the
  judge's validity, not sample size, is what limits us.
- **The budget can't be read from game data.** Premier Draft matches players by
  record. Game win rate is 55.8% at 0-0 and 55.3% at 6-0. With about 4.5 games a
  deck, a deck's own strength can't be separated from its record. We only know
  that the deck-to-deck spread left after the player buckets is below about 2.5
  win-rate points. Don't retry this with the same data; it would need opponent
  strength, which the public dumps don't give (`opp_rank` is empty).

### The judges

- **The linear judge C replaces the second judge.** C is the deck score plus
  composition plus about 25 spell facts, ridge-regularized. It finds about a
  quarter more held-out deck signal than the deck score (30.7 vs 23.4, 1e-4 per
  game), in all 19 sets, and holds up on later weeks. Its heaviest facts are
  color focus (pips the top two colors pay, number of colors), cheap plays,
  creatures, removal and the spread of card quality.
- **LightGBM (D) is better within a set, not across sets.** It beats C by 9 SEs
  on later weeks but not on held-out sets. Simulated decks come from the same 19
  sets the judges are fit on, so within-set accuracy may be what readings need.
  The rule picked C (it needs both splits), but this is an open question. D also
  reads the off-color ablations at a third of the other judges' size, with
  calibration 0.92, so it isn't trusted for readings as it stands.
- **Lands matter beyond spells.** Land facts add 1.0e-4 (16 SEs) over C. Fewer
  lands and more nonbasic lands read as better. These are associations on
  drafters' own builds, the same selection worry as the 16-land result.
  Simulated decks don't save lands, so no judge can read them yet.
- **The judges are observational.** C's weights describe drafters' own decks,
  where correlated columns share credit. If the advisor or deck score starts
  optimizing C's terms, C stops being independent, the same circularity the
  deck score had. Keep a judge out of whatever is being tuned.

### Method problems found (and fixed in this run)

- **Rating leakage.** Scoring decks with ratings that include their own games
  inflates a judge by 1.26e-4 a game (21 SEs). That's more than the second
  judge's claimed edge, so its 12-07 check was contaminated. On clean ratings
  it still beats the deck score (1.0e-4, 15 SEs, 16 of 19 sets), so its readings
  stand. Fit and check every judge on decks scored with the other half's
  ratings.
- **Stale tool copy.** The experiment branches carry an old
  `Tools/DeckScoreFit/features.py` that doesn't pass splash colors to the deck
  score, so the second judge's real-deck scores priced every splash as a third
  main color. Main already passes them. Merge main into experiment branches
  before reusing their tools.
- **Garbled card names.** The TMT dump writes "Bespoke B?" for a card whose name
  lost a letter. `features.App.deck` drops those decks, 12% of TMT, on main too.
  This run matched such names to the one card they can be.

### Readings that moved

- **Off-color flat 0.30** reads as a gain on C (+0.044, 3.7 SEs) and on D, not
  just neutral as on the deck score judge.
- **The power bonus's support fades on C** (removing it: -0.021, 1.1 SEs). By
  the ablation rule it would pass for removal on C, though not on the deck score
  judge (-3.6 SEs).
- The wiring (+0.77 on C) and the land-term drop (-1.26 on C) hold on every
  judge.

## Possible next steps

Ordered by value for the effort.

1. **Done 2026-12-17 ([FROZEN.md](FROZEN.md)): frozen C, C+ and D, whole-deck
   simulation and grading, checked on run 50169506255.** Was: **Make C a reusable judge.** Save the final C fit (coefficients,
   standardization, fit decks, ratings halves) as a file, plus a grading script
   like `judge2_apply.py`. Future registrations then name two primaries: the
   deck score judge and C, where losing by 2 SEs on either is a fail. Small, no
   new CI run.
2. **Re-measure off-color flat 0.30 on 4.36 and hand it over.** Merge 4.36 into
   `feat/offcolor-flat`, rerun the confirmation design on a fresh salt with C as
   a primary, and update the PR body. It's confirmed on 4.35 only, so this needs
   a new run before handover.
3. **Save lands on simulated decks.** Add the built deck's lands to
   `p3_decomp`'s saved parts so C+ can judge new runs. That's required before
   any mana, land-count or deck-builder work, where lands are the point. Small
   code change; it pays off on the next simulation run.
4. **Same-pool deck building, judged by C+.** Suggest Deck's builds have lands,
   so on real 17Lands pools we can already compare the human's deck, the app's
   first suggestion and the other candidates (Safe Core included). That answers
   "can we build a better deck from the same pool?" without new search code
   first, and sizes the headroom before building beam search.
5. **Within-set judge question.** A registered comparison of C and D on
   within-set held-out drafts (a draft-hash split rather than time). If D wins
   clearly there and stays calibrated, use it as a third reading for
   simulated-draft runs, all of which are within-set.
6. **Power bonus follow-up.** A fresh-salt ablation (500 drafts a set) with
   both judges as primaries, by the existing removal rule. If it passes on both,
   that's a removal PR.
7. **Refit the deck score toward C's terms.** Color focus, curve and quality
   spread are what the deck score misses. A refit would improve the app's deck
   ratings and, through deck value, its picks. It needs a judge outside the fit,
   such as C+ with lands, D, or a C refit on the other rating half, or it
   becomes circular again. The biggest potential gain of this list and the most
   design work.
8. **Upstream fix for garbled names.** A small PR to `features.App.deck` (main)
   that matches "?" names to their one possible card, so DeckScoreFit refits
   stop dropping 12% of TMT decks. Independent of everything else.

Dropped: measuring the deck-to-deck budget from game data (not identifiable
under record matchmaking) and prospective playtesting as a decision measure
(thousands of decks per point).
