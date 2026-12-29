# Good players' biggest mistakes (exploratory, 2026-12-29)

Asked: in good players' drafts, what are their biggest mistakes, and what would another good player have done instead?

Strong players: 60%+ game win rate over 50+ games, in the 19 sets' public PremierDraft drafts
([draft strategy](../2026-12-29-draft-strategy/README.md) read them). Picks 1 to 9 of each pack.

Written before looking at any win rates:

- **What another good player would do** comes from a choice model (that folder's `agree.py`): each card's own pull, plus a pull
  for the colors taken so far. It is fit on strong drafts from one half and used on the other half, both ways.
- **A pick against the grain**: the model gives one card 50% or more, and the player took a card it gives 10% or less.
- **Its cost**: the drafter's win rate, less what their record predicts, against strong players who took the usual card. Same set,
  pick and model confidence, holding equal the quality of the usual card and the pack, the pool so far and how often the player
  went against the grain earlier in the draft.
- **A mistake** is a kind of pick against the grain that costs. Going against the grain and not losing is a difference of
  opinion, or the crowd being wrong.
- **Kinds**, the first that fits: took a land; passed a land; left the colors; stayed in the colors when others would leave;
  same colors but a rarer card with a lower win rate; same colors, a lower win rate by 1+ points; same colors, about level; same
  colors, a higher win rate by 1+ points. Win rates (GIH WR) are from the half the draft isn't in.
- A reading counts if both halves agree in sign and it is over 2.5 SEs, with SEs over the 19 sets.
- **Placebo:** a pick can't change how good the first pack of round 3 is.
- How often the card ends in the deck is shown too. It doesn't depend on luck in games.

Limits: a matched comparison, not a random one. Drafts from one player can't be told apart, so habits are only held equal within a
draft. Nothing in the app changes from this.
