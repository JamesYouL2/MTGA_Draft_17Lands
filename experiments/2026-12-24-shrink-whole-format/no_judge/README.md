# The shrink without a judge (2026-12-24, before the run's results were seen)

Not in the protocol. The judges rate cards by overall win rate only, so they lean
toward any change that pulls pair rates to the overall rate, as the shrink does.
This check has no judge: on DSK, FIN, HOB and SOS, does a card's shrunk pair rate on
even days predict its pair rate on odd days better, and the reverse?

Error in points, chance in the predicted rate taken out:

| copies behind the rate | cards | as shown | n / (n + 1,000) | best constant | overall rate alone |
|---|---|---|---|---|---|
| all | 5,720 | 0.978 | 0.730 | 700 | 1.444 |
| 500 to 2,000 | 2,396 | 1.363 | 0.990 | 650 | 1.679 |
| 2,000 to 8,000 | 2,557 | 0.634 | 0.533 | 900 | 1.333 |
| 8,000 or more | 767 | 0.405 | 0.378 | 1,850 | 1.106 |

The shrunk rate is better at every size, on half of a whole format's games. These
four sets also gave the constant, on other splits of the same games.

`pair.py` reads the count files `sizing/counts.py` of the early run makes.
