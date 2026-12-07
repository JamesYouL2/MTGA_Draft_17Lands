# Deck value wiring with a land credit (LANDTERM.md)

19 sets, 9500 drafts. Constants from half A: basic IWD -1.841 points, seen share 0.4277. Process hours: check-main 0.3, landterm 136.0.

| reading | land head minus wiring, win-rate points (SE) |
|---|---|
| **primary: deck win rate on half B plus land credit** | **-0.908 (0.025), -36.9 SE** |
| deck win rate on half B alone | -1.206 (0.018), -67.7 SE |
| land credit alone, decks of one or two colors | +0.298 (0.016), +18.3 SE |
| rank regret (guard; positive is worse) | -0.0014 (0.0056), -0.3 SE |
| missed top | -0.0065 (0.0101), -0.6 SE |
| top card changed | 11.92% of 366260 picks |

**Reading: drop.**

On these drafts the wiring's land credit is -0.272 (0.014), -20.0 SE against main's; the land head recovers 110% of it. Land head minus main on the primary: -0.377 (0.027), -14.1 SE.

Power check: gihwr-only minus the wiring, rank regret +0.0603 (0.0198), +3.1 SE (has power).

Input check: main here matches run 46782062870 (grade, deck win rate, lands) on 9464 of 9464 drafts.

| per draft (mean) | main | wiring | land head |
|---|---|---|---|
| pool nonbasic lands | 3.888 | 3.023 | 5.209 |
| deck nonbasic lands (copies) | 1.929 | 1.114 | 2.569 |
| land credit, 1-2 colors | 0.543 | 0.273 | 0.568 |

## Primary per set (win-rate points)

| set | land head minus wiring | drafts |
|---|---|---|
| BLB | -0.210 | 493 |
| DFT | -0.797 | 495 |
| DMU | -0.606 | 494 |
| DSK | -0.802 | 494 |
| EOE | -0.033 | 500 |
| FDN | -0.650 | 495 |
| FIN | -1.394 | 500 |
| FRA | -0.775 | 500 |
| HOB | -0.623 | 500 |
| KTK | -1.222 | 496 |
| LTR | -0.625 | 494 |
| MSH | -0.172 | 499 |
| NEO | +0.348 | 496 |
| OTJ | -1.316 | 496 |
| SNC | -1.606 | 481 |
| SOS | -1.139 | 500 |
| TDM | -2.718 | 500 |
| TLA | -0.171 | 500 |
| TMT | -2.740 | 500 |

