# Results: SNC's three-color fetches, not settled, so not in the PR (2026-12-29)

485 of SNC's 500 drafts read. Win-rate points (SE), fetch less pr:

| | points |
|---|---|
| spells given up | -0.67 (0.09) |
| lands | +0.56 (0.02) |
| **spells and lands (deciding)** | **-0.12 (0.10)** |
| facts | +0.75 (0.11) |
| names | +0.63 (0.12) |

**By the rule it stays out:** the deciding measure isn't above 0. A deck gets 1.4 more of these lands (3.1 against 1.8), and 78% of decks change.

**The deciding measure priced these lands low (found afterwards).** It pulls each land's own reading toward an ordinary fetch's 0.13 one land
at a time. Priced at what the four measured together in the grading half (0.83 and 0.76), the lands add +1.10 (0.26) and the total is
+0.42 (0.28): still not clearly above 0. So the sign rests on how these lands are priced, and SNC alone can't settle that.

The PR as it is does nothing in SNC against no land value: -0.02 (0.02), 2% of decks differ.
The code is in [`fetch.patch`](fetch.patch), on #340 at 6743c02.
