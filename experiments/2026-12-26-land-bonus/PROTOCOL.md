# Lands in the advisor, and the weight of value to the deck (registered 2026-12-26)

The user asked how the advisor should use lands: "obviously you should take Abandoned Air Temple very
high". Today it can't. In 60 packs of drafters holding that land, the advisor never put it first, and
drafters took it 47% of the time. Its own rating is good, but value to the deck is zero for every nonbasic
land in a deck of one or two colors, which costs it about 13 points a pack.

[Land value](../2026-12-26-land-value/RESULTS.md) now says what lands add over a basic: +0.18 win-rate points a
copy for a dual in two colors, more for lands with a good ability, +2.8 for the Temple. In December a land
bonus lost 0.9 points, but it paid several times too much for each land, and values below zero still counted.

## Heads

The app is main with #330 and the deck value PR (`exp/replacement-level-app`, a7c5f0c).

| head | change |
|---|---|
| base | none |
| bonus | value to the deck adds each nonbasic land's points in builds of one or two colors: its kind's mean plus a slope on its IWD ([`credit.json`](../2026-12-26-land-value/credit.json)); never below zero |
| strong | the same, but only what a land adds beyond 0.20 points (the user's bar): ordinary duals get nothing |
| rating | a land's own score is that of the spell adding as much to a deck (0.65 points for each SD of win rate), not its win rate in hand |
| both | bonus and rating |
| w0.5, w1.5, w2 | value to the deck counts 0.5, 1.5 or 2 instead of 1 |
| both-w0.5, both-w1.5 | both, at those weights |
| gihwr-only | overall win rate alone: known worse, power check |

Everything a head uses is in the app's data (rules text, IWD). Splash and three-color builds are left alone:
the deck score prices their fixing.

## Run

19 sets, 1,000 drafts each, salt `land1`; drafts of runs 51207799580, 51847190142, 51883648951 and 51898966592
left out. Advisor and Suggest Deck use rating half A, the judges half B. Base and both are repeated without
shared deck values.

## Judges

The **deciding** two are the deck score and C, each plus the deck's pair fit and the value of its lands. A land's
value here is its **own** measured value ([`lands.json`](lands.json), 193 lands), pulled toward what its kind
and half B's IWD say as far as its error asks (SD left between lands: 0.34). So a bonus built on kind and IWD
is checked against what each land really did, not against its own formula. Decks of one or two colors only.

The frozen deck score, C and D can't see lands. They show what a head gives up in spells. The guard on D is
read with the lands' value added; C+ sees duals and is read as it is.

## Rules

"Surely better" is 3 SEs or more on both deciding judges (about 20 comparisons, 5% in all).

A head **qualifies** if it passes replacement value's four rules (95% lower bound above -0.05 on both deciding
judges; rank regret under +2 SE; no set clearly worse than -0.05 on both; above -0.10 on C+ and on D with lands)
and the spells-short check, and is surely better than base. The three weights must also gain on the frozen deck
score and C (95% lower bound above 0), since they change nothing about lands.

What is ported:
1. **Lands:** the best of strong, bonus and rating that qualify, by the mean of the deciding judges. "both" replaces
   it if it qualifies, is surely better and adds 0.02 points or more.
2. **Weight:** if lands ends at "both", the better of both-w0.5 and both-w1.5 replaces it on the same terms. Otherwise
   the best of w0.5, w1.5 and w2 that qualifies is named; if a land head won as well, the two together need a test first.

Shown, deciding nothing: how often the advisor puts strong lands first, and lands and duals per deck.

## Known before registering

- Land value's results, and how the first three land heads rank five known lands in drafters' packs: bonus puts the
  Temple first in 62% of 40 packs, both 68%, rating 2%, base 0%. "strong" was added after that. No deck was graded.
- A trial run of three drafts in each of TLA and OTJ, another sample, to check that everything works. Its
  readings were shown (SEs of 0.1 to 1 points, so they say nothing); nothing was changed after it.
- The earlier runs' readings, on other drafts.

## Limits

- Models grade the decks; these are not game results. Rank regret, from drafters' event wins, is the only outside check.
- The measured land values come from all of a set's games, so they share half of them with the advisor's IWD. A land
  whose luck was good in both looks a little better than it is.
- A land's value was measured in the decks drafters put it in.

## Files

`heads.py`, `lands.py` (makes `lands.json`), `bonus_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/land-bonus.yml`).
