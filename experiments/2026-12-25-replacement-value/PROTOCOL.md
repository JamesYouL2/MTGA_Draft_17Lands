# Should value to the deck be measured over a replacement card? (registered 2026-12-25)

> **Stage 2 was amended** after stage 1 and before it ran: see [STAGE2.md](STAGE2.md).

## Why

The advisor adds each card's value to the deck: how much it raises the deck score
of the best deck its pool can build. The deck score is mostly the **average**
rating of the deck's spells. On finished decks that is fine: 97% of drafters'
decks have 23 spells, and there the total over a replacement card and the average
order decks the same way. During a draft it isn't. On 5,887 of drafters' picks in
19 sets, with the app at main (da69029):

- 10% of cards had a **negative** value, at least one in a third of packs.
  Usually the deck was short (20 spells on average) and a slightly
  below-average 21st lowered the average, though the deck needs a 21st card.
- Values are stretched to the pack's spread however small they are. In one
  pack a card worth -0.05 deck score points fell from about 65 to 19.

**Over replacement**, an empty slot counts as a card you could always get. A card
adds its rating over that when it fills a slot, its rating over the card it
replaces when the deck is full, and nothing when it is worse than replacement.

In code: the pool is padded with 23 fillers at every pick, rated at replacement
level. Today it is padded with 22 fillers at the first pick, fading to none by the
last, rated at the set's mean.

**Lands.** The deck score gives a two-color deck nothing for a nonbasic land. A
land takes a basic's slot, so its replacement is a basic. A land term built on
that lost 0.91 points in November (`../2026-11-22-deck-value/wiring/LANDTERM.md`):
the advisor bought too many lands. The two problems above would do that. Weak
playables added nothing or less while every dual added something, and the stretch
made the difference large. So it gets a second try on top of replacement value.

## Heads

The app is main with the shrink of pair rates (#330), 15c1d86.

| head | change |
|---|---|
| base | none |
| floor | values below zero count as zero |
| points | a card moves by its deck score points on the card score's own scale (15 per SD of win rate, so 28.75 per point), not stretched to the pack |
| r0.0, r0.3, r0.6, r0.9, r1.2, r1.8 | replacement value; replacement level that many SDs below the set's mean |
| r*-points | the same, with points |
| r0.6-lands, r0.6-halflands (and -points) | plus November's land term, whole or half: 0.428 x (the land's IWD + 1.84) win-rate points a copy, in decks of one or two colors |
| gihwr-only | overall win rate alone: known worse, power check |

**0.6 is measured**, not a guess: the 23rd spell of drafters' suggested decks is
rated 0.59 SDs below the mean (-0.33 to -0.86 by set), as is the best card in the
deck's colors still there at picks 12 and 13.

## Two stages

1. **Tune:** all heads, 19 sets, 320 drafts each (salt `repl1`).
2. **Confirm:** the heads stage 1 names, base and gihwr-only, on 19 sets and 1,000
   other drafts each (salt `repl2`, stage 1's drafts left out). Only this stage decides.

Both leave out the composition run's drafts (51207799580). The advisor and Suggest
Deck use rating half A, the judges half B.

## Judges

The **deciding** judges are the lane run's (deck score and C, each plus 2.9 points
for each point of the deck's pair fit) plus the value of the deck's nonbasic
lands: the land term's formula, with half B's IWD. Without that, no judge but C+
sees what lands are worth. The frozen judges are shown too; C+ sees lands and duals.

## Checks (if one fails, no reading is shown)

The lane run's: the same drafts and scored picks in every head; base and two heads
repeated without shared deck values match exactly; at most 2% of a set's decks
ungraded. **Power:** gihwr-only is worse by 3 SEs on both deciding judges and 2 SEs
on rank regret (stage 1's smaller sample may miss the last; then stage 1 is still
read, but only as tuning).

## Rules

"Beats" means a 95% lower bound above 0 on both deciding judges, paired by draft.

**Stage 1** names the heads to confirm:

- **Level and scaling.** r0.6, unless the r head with the best mean reading beats
  it. Then r0.6-points, unless that is beaten too. Then the best head.
- **Lands.** The better of whole and half with the chosen scaling, if it beats the
  same head without lands. It is confirmed at the chosen level.
- **The small fix.** The better of floor and points, if it beats base.

**Stage 2.** A head passes on the four-rule run's rules (95% lower bound above
-0.05 on both deciding judges; rank regret under +2 SE; no set clearly worse than
-0.05 on both; above -0.10 on C+ and D), and if its decks are not further short of
23 spells (95% upper bound under 0.05 a deck). To be ported it must pass and beat base:

- the head with lands, if it also beats the one without;
- otherwise the head without, unless the small fix passes and beats it;
- otherwise the small fix, if it passes and beats base;
- otherwise nothing.

## Known before registering

- The figures above, on drafters' picks of other samples.
- A trial on three drafts in each of six sets (738 picks, of another sample).
  Cards with a negative value: 8.2% today, 3.0% with r0.6, 1.3% with r1.2. The top
  card changed on 6 to 14% of picks, and where it did drafters had taken the new
  one 40 to 53% of the time and today's 19 to 27%. It grades no deck.
- A smoke run of eight drafts, whose readings were shown (every SE over 0.2, so
  they say nothing). The levels, judges and rules were set before it.
- r0.0 differs from today only in not fading, so it shows what the level adds.

## Limits

- Models grade the decks; these are not game results.
- The deck score is a deciding judge and also what the value is made of. C has to
  agree, but it reads the deck score too.
- The land term's formula is both in the heads and in the judges, on different
  halves of the games. IWD of a land is not a trial: it can carry which decks play
  duals. C+ is the outside check.
- The land constants are November's, averaged over sets.

## Files

`heads.py`, `repl_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/replacement-value.yml`).
