# The second judge: fit (JUDGE2.md)

450934 half-B decks, 2031887 games, 19 sets; game win rate 0.5530.

Sets whose data tag no removal (removal reads 0 there): none.

| term | log-odds | SE | win-rate points per unit | deck-score points per unit |
|---|---|---|---|---|
| deck score - 75 | +0.04081 | 0.00166 | +1.009 | 1 |
| creatures | +0.01304 | 0.00226 | +0.322 | +0.32 |
| creatures_short | +0.00377 | 0.00303 | +0.093 | +0.09 |
| removal | +0.01351 | 0.00284 | +0.334 | +0.33 |
| removal_short | -0.00809 | 0.00612 | -0.200 | -0.20 |
| removal_past_6 | -0.00498 | 0.00297 | -0.123 | -0.12 |
| early | +0.00148 | 0.00255 | +0.037 | +0.04 |
| early_short | -0.00499 | 0.00395 | -0.123 | -0.12 |
| heavy | +0.00088 | 0.00262 | +0.022 | +0.02 |
| heavy_past_4 | -0.00358 | 0.00459 | -0.088 | -0.09 |

c0 -0.1367. SEs are the larger of the model's and the set-clustered.

## Held out by set

| set | log loss, deck score | log loss, second judge | difference | spread, deck score | spread, second judge |
|---|---|---|---|---|---|
| BLB | 0.67496 | 0.67487 | -0.000091 | 0.1176 | 0.1216 |
| DFT | 0.67409 | 0.67410 | +0.000001 | 0.1187 | 0.1197 |
| DMU | 0.67152 | 0.67136 | -0.000160 | 0.1230 | 0.1249 |
| DSK | 0.67566 | 0.67559 | -0.000067 | 0.1455 | 0.1415 |
| EOE | 0.67291 | 0.67285 | -0.000057 | 0.1358 | 0.1346 |
| FDN | 0.67504 | 0.67499 | -0.000054 | 0.1488 | 0.1483 |
| FIN | 0.67377 | 0.67386 | +0.000092 | 0.1415 | 0.1372 |
| FRA | 0.67110 | 0.67097 | -0.000131 | 0.1228 | 0.1240 |
| HOB | 0.66580 | 0.66570 | -0.000099 | 0.1435 | 0.1492 |
| KTK | 0.66885 | 0.66871 | -0.000144 | 0.1257 | 0.1292 |
| LTR | 0.67363 | 0.67328 | -0.000348 | 0.1337 | 0.1433 |
| MSH | 0.66910 | 0.66880 | -0.000306 | 0.1313 | 0.1373 |
| NEO | 0.67214 | 0.67196 | -0.000179 | 0.1329 | 0.1339 |
| OTJ | 0.67584 | 0.67585 | +0.000006 | 0.1239 | 0.1248 |
| SNC | 0.67401 | 0.67375 | -0.000257 | 0.1391 | 0.1437 |
| SOS | 0.67263 | 0.67274 | +0.000110 | 0.1398 | 0.1323 |
| TDM | 0.67542 | 0.67520 | -0.000214 | 0.1201 | 0.1275 |
| TLA | 0.67225 | 0.67226 | +0.000007 | 0.1205 | 0.1195 |
| TMT | 0.66372 | 0.66364 | -0.000072 | 0.1453 | 0.1442 |

Pooled difference in log loss per game -0.000104; the second judge is better in 14 of 19 sets.

**Valid** as a judge (needs a lower pooled log loss and 14 of 19 sets better).
