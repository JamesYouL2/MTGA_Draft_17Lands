# Blind spots (registered 2026-12-28)

## Why

Tuning the score now gains 0.05 to 0.15 win-rate points at a time. The larger gains came from things the advisor
couldn't see, and those were found by chance. This looks for them on purpose, in 19 sets, with real results as the
arbiter and no judge fit on drafters' decks.

## What it does

1. **Scan.** Replays picks 1 to 9 of each pack of up to 300 drafts a set by strong players (60%+ over 50+ games) and
   notes the advisor's top card. The app is main at 12fe15e. `feat/strong-lands` (dcb1112, PR #340) is scanned too, for lands.
2. **Arbiter.** Which of a deck's spells turn up is chance. So each spell's worth is read from games where more copies of
   it than average were in the opening hand or drawn, against the same deck's other spells. A strong deck or player can't
   lift a card this way, as it can in GIH WR.
3. **Leads.** Each kind of card (type, cost, colors, rarity, tag; [`groups.py`](../../Tools/BlindSpots/groups.py)) gets a
   **gap**: its worth less what its GIH WR says. Two more kinds come from the scan: spells one side takes at least three times
   as often as the other (20 picks or more).

The advisor's ratings come from half of each set's games, and the arbiter for its picks from the other half.

## Readings

- **Who is right when they differ:** the advisor's card less the player's, in win-rate points a draft. A card counts by how
  often it makes the deck once taken, over a typical 23rd spell. Picks where either took a land are left out.
- **Size** of a gap, points a draft: gap x share that make the deck x picks. The picks are the advisor's own if the kind is
  overrated, or those it is short of the players if underrated. This is the most a perfect fix could gain, as kinds overlap.

## Rules (fixed now)

- A gap is **sure** at 3.5 SEs, in 8 sets or more. About 50 kinds are looked at. The SE is the larger of the sets' own and
  the one from how much they differ.
- **Work:** sure, and 0.5 points a draft or more. **Note:** 0.2 or more. Anything less is dropped.
- "Work" starts a fix with its own test. Nothing is changed from this run.
- No reading is shown unless all 19 sets are there, card worth rises with GIH WR in each, and each has 40 cards and 100
  strong drafts.

## Known before registering

- A first look at 3,381 strong drafts from the land bar run, with an app that included #340. The advisor takes combat
  tricks and colorless cards about 1.6 times as often as players, and players take common two-color lands 3 times as often.
  Some build-around cards differ most (DMU's Shield-Wall Sentinel: 84% of packs against 9%).
- The lands the advisor took most there had been measured in December, and were worth more than a basic
  (Villainous Hideout +1.2, Great Hall of the Citadel +0.8, Adventurer's Inn +0.5, within its error of zero).
- A trial on HOB with wins dealt at random. The method also recovers planted values in simulated games
  ([tests](../../Tools/BlindSpots/tests/test_luck.py)). That found an error in the formula taken from the land value work:
  it left out that an opened copy can't be drawn later. The land values move by 0.04 or less by kind.

## Limits

- A card's worth is measured in the decks that play it. A build-around is still flattered by the decks built for it. How
  often it makes the deck catches only part of that.
- Strong players' picks only point to leads. They copy each other, and some take rares to collect them.
- Thin cards, mostly rares, count at what their GIH WR says.
- Lands are counted here, not valued.
