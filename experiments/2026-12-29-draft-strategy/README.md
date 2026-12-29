# What good drafters do, and what pays (exploratory, 2026-12-29)

Asked: where do strong players disagree most with the advisor and with each other? Lean on colors early or stay open? How
often do drafters move for a late bomb? Is one main color better for catching bombs? Do bombs or overall quality matter more?

Every public PremierDraft draft in 19 sets, read into arrays by [`extract.py`](extract.py) on CI, then analyzed locally.

Written before looking at any win rates:

- **Opened packs are random.** What the first pack of round 2 or 3 holds can't depend on the drafter. So win rates after
  opening a bomb in your colors, a bomb outside them, or none compare like with like (within a set and color pair).
- **Early picks** are compared at the same set, pick, player strength and gap between the best card in the drafter's color
  and the best one outside it. That is a matched comparison, not a random one.
- Card quality (GIH WR) comes from the half of the drafts a draft is not in.
- Each reading is shown for the two halves of the drafts, and with an SE over the 19 sets. A reading counts only if both
  halves agree in sign and it is over 2.5 SEs.
- Nothing in the app changes from this.
