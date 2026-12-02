# Deck value wiring: what the skipped lands cost (registered 2026-12-01, before running)

## Why

Run 46734820138 (WIRING.md) held: the wiring gained +0.80 points of simulated
deck win rate on half-B ratings, at 44.9 SEs. But the deck score gives a
nonbasic land no value in a deck of one or two colors (lands count only as
fixing, in decks of three colors or more), and the judge uses the same deck
score. The wiring's pools hold 0.87 more spells, so it drafts about 0.9 fewer
land cards per draft. That run can't say what those lands were worth.

This check prices them with 17Lands' own game results, which the deck score
doesn't use for lands.

## The price of a land

For a land in a deck, the comparison is the basic land that would take its
slot. With p the chance a copy is seen in a game, a deck's win rate is about
p × GIH WR + (1 − p) × GNS WR for that copy. Swapping the land for a basic
changes it by about p × (IWD of the land − IWD of the basic), where IWD is
GIH WR − GNS WR. So:

- **credit per copy** = p × (IWD of the land − IWD of the deck's basics), in
  win-rate points. p is the land's own share of copies seen. The basics are
  those of the deck's colors, pooled.
- **Ratings:** half B only, the judge's half (the advisors drafted on half A).
  Copies are counted as 17Lands counts them, as fold_ratings.py counts them.
- **Which decks:** the deck's own colors, two-color decks with no splash only.
  17Lands groups games by main colors, which puts splash decks with their main
  pair, and in a splash deck a dual fixes the splash. fold_ratings.py
  `--land-counts` counts land games again with the splash kept apart
  ("WR" vs "WR+B"). It also counts "2c", every two-color deck with no splash.
- **Fallback:** the deck's pair, then "2c". A land, or the deck's basics, needs
  500 copies in hand (holdout.MIN_SAMPLES) in that group. Below that in both,
  the land gets no credit, and the report counts how often that happens.
- **A deck's land credit** is the sum over its nonbasic land copies, in the
  deck Suggest Deck builds (the same deck the judge grades).

IWD isn't a clean causal effect: a card drawn means a longer game, and late
draws of lands mean flood. Both biases also hit the basic it is compared with,
which is why the credit is a difference from the basics, not the land's own
IWD.

## Design

- **Same drafts, same halves:** salt wire1, the first 500 per set, 19 sets.
  sample.py and fold_ratings.py are deterministic, so the drafts and both
  rating halves are those of run 46734820138.
- **Heads:** main (src/ at d55b3e7) and wiring (src/ at 37bf979, the code
  measured in run 46734820138; 45b286c only changes docs and a comment).
  No gihwr-only, no replay of the drafter's own picks (regret isn't read here).
- **Harness:** land_decomp.py, which is p3_decomp.py with each simulated deck's
  nonbasic lands and the pool's nonbasic lands saved. The advice, decks and
  grades are unchanged.
- **Check:** the report compares each draft's simulated win rate and half-B
  grade with run 46734820138's. If over 1% of drafts differ, the report says
  so. The reading still uses this run's numbers.
- **Combining:** paired by draft, equal-weight mean over sets, SE = √(Σ SE²) / sets,
  as in WIRING.md.

## Outcomes

- **Primary:** wiring minus main of (deck win rate on half B + land credit),
  crediting decks of one or two colors.
- **Also reported, no rule:**
  - the land credit alone (wiring minus main);
  - the same, crediting every deck (three colors or more by its own group,
    then All Decks; their lands are partly priced as fixing already, so this
    double-counts);
  - nonbasic lands per draft in the pool and in the deck, per head;
  - the lands main's decks played that the wiring's didn't, with each one's
    credit;
  - how many land lookups went uncredited.

## Decision

With G the deck win-rate gain in this run and C the land credit difference
(negative when the wiring's decks lose land value):

- **land term needed:** the primary is under 2 SEs, OR C ≤ −0.5 × G.
- **land cost small:** the primary is at least 3 SEs AND |C| < 0.25 × G.
- **mixed:** anything else.

## What each outcome means

- **land cost small:** the wiring PR's land caveat gets this number. No land
  term is needed before the stack merges.
- **land term needed:** a land term goes into deck value (V, or the deck score
  itself) with its own registered measurement. The wiring PR says so; whether
  it waits is the owner's call.
- **mixed:** the PR states the cost. A land term becomes the next deck-value
  follow-up, not a blocker.

## Result (run 46782062870): mixed

| reading | wiring minus main, win-rate points (SE) |
|---|---|
| deck win rate on half B (G) | +0.803 (0.018), +44.9 SEs |
| land credit, decks of one or two colors (C) | −0.272 (0.014), −20.0 SEs |
| **primary: deck win rate plus land credit** | **+0.531 (0.022), +24.0 SEs** |
| land credit, every deck | −0.244 (0.014), −17.3 SEs |

- **Reading:** the primary clears 3 SEs easily, but C is 34% of G: over the
  quarter that "small" allows, under the half that "needed" requires. Mixed.
- **Check:** every draft's deck and grade match run 46734820138 (main
  9464/9464, wiring 9464/9464).
- **Where the cost comes from:** the wiring's decks play 1.11 nonbasic land
  copies per draft against main's 1.93 (pools 3.02 against 3.89). A copy is
  worth about +0.28 points on average, so the lands main plays are mostly
  worth having, though some are worth less than a basic (Brokers Hideout
  −0.78, Escape Tunnel −1.07).
- **Uncredited:** 8.3% of main's land copies and 6.8% of the wiring's got no
  credit, nearly all in KTK and TDM, where few decks are two colors with no
  splash. Main loses more of them, so if they are worth what the rest are,
  C is understated by about 0.02 points.
- **Three colors:** almost no simulated deck has three colors (main 0.2%,
  wiring 1.4%), so crediting every deck changes little.

Per the rule: the wiring PR states the cost, and a land term in deck value is
the next deck-value follow-up, not a blocker. Full report: reports/lands.md.
