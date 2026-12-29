# Significance tests, K = 20 (test phase)

Difference = A0 (full system) − other model, per player. Explorers: each of the 11,802 test explorers once; mainstream: the sample of seed 0 (11,802 players). n: players with a defined metric; non-zero: pairs with a non-zero difference (A0 higher / A0 lower). Two-sided Wilcoxon signed-rank test (Pratt zeros); Holm over the 144 tests of this table; significant at 0.05. 95% CI: bootstrap over players (10,000 repetitions, seed 0) of the mean difference. Rel.: mean difference / mean of the other model (– when that mean is 0). r: matched-pairs rank-biserial correlation, computed on the non-zero pairs. No non-zero pair: p = 1. ARP, Miscal.: a negative difference means less popular / better calibrated lists of A0. A5: per-player mean over its 5 seeds. These means weight every explorer once, so they differ slightly from the bootstrap means of table_main.


## Explorers

| Comparison | Metric | n | Non-zero (A0 higher / lower) | Mean diff ×100 | 95% CI ×100 | Rel. % | r | p raw | p Holm | Signif. |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | ndcg@20 | 11,802 | 1,712 (85 / 1,627) | -0.213 | [-0.250, -0.176] | -5.4 | -0.89 | 4.3e-299 | 4.7e-297 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | ndcg@20 | 11,802 | 1,844 (905 / 939) | +0.024 | [-0.034, +0.084] | +0.7 | -0.02 | 0.489 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | ndcg@20 | 11,802 | 2,164 (795 / 1,369) | -0.222 | [-0.287, -0.155] | -5.6 | -0.26 | 2.7e-34 | 2.7e-32 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | ndcg@20 | 11,802 | 1,329 (990 / 339) | +0.191 | [+0.156, +0.227] | +5.4 | +0.49 | 1.4e-71 | 1.5e-69 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | ndcg@20 | 11,802 | 84 (79 / 5) | +0.082 | [+0.062, +0.104] | +2.3 | +0.88 | 6.6e-16 | 5.2e-14 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | ndcg@20 | 11,802 | 2,480 (1,493 / 987) | +0.670 | [+0.539, +0.807] | +22.1 | +0.21 | 3.8e-25 | 3.5e-23 | yes |
| A0 vs MostPop | ndcg@20 | 11,802 | 2,567 (2,085 / 482) | +2.682 | [+2.494, +2.880] | +262.0 | +0.63 | 3.2e-223 | 3.5e-221 | yes |
| A0 vs RecentPop | ndcg@20 | 11,802 | 3,201 (2,026 / 1,175) | +1.340 | [+1.114, +1.573] | +56.7 | +0.26 | 4.0e-50 | 4.0e-48 | yes |
| A0 vs ItemKNN | ndcg@20 | 11,802 | 2,635 (1,511 / 1,124) | +0.537 | [+0.403, +0.674] | +16.9 | +0.15 | 1.0e-14 | 7.8e-13 | yes |
| A0 vs Tag-CBF | ndcg@20 | 11,802 | 2,416 (2,135 / 281) | +3.092 | [+2.908, +3.280] | +504.7 | +0.77 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | ndcg@20 | 11,802 | 1,921 (486 / 1,435) | -0.292 | [-0.343, -0.241] | -7.3 | -0.49 | 1.3e-102 | 1.4e-100 | yes |
| A0 vs S-Hybrid-G + RR-G | ndcg@20 | 11,802 | 1,687 (584 / 1,103) | -0.126 | [-0.169, -0.084] | -3.3 | -0.30 | 1.6e-35 | 1.6e-33 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | niche_recall@20 | 3,321 | 29 (1 / 28) | -0.418 | [-0.639, -0.222] | -14.0 | -0.93 | 5.4e-07 | 3.3e-05 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | niche_recall@20 | 3,321 | 85 (85 / 0) | +1.525 | [+1.163, +1.913] | +146.1 | +1.00 | 3.0e-20 | 2.7e-18 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | niche_recall@20 | 3,321 | 77 (75 / 2) | +1.295 | [+0.944, +1.663] | +101.6 | +0.95 | 9.0e-17 | 7.3e-15 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | niche_recall@20 | 3,321 | 8 (3 / 5) | -0.078 | [-0.223, +0.050] | -2.9 | -0.25 | 0.479 | 1 | no |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | niche_recall@20 | 3,321 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | niche_recall@20 | 3,321 | 109 (56 / 53) | +0.323 | [-0.077, +0.728] | +14.4 | +0.03 | 0.754 | 1 | no |
| A0 vs MostPop | niche_recall@20 | 3,321 | 139 (139 / 0) | +2.570 | [+2.108, +3.062] | – | +1.00 | 4.4e-32 | 4.3e-30 | yes |
| A0 vs RecentPop | niche_recall@20 | 3,321 | 139 (139 / 0) | +2.570 | [+2.108, +3.062] | – | +1.00 | 4.4e-32 | 4.3e-30 | yes |
| A0 vs ItemKNN | niche_recall@20 | 3,321 | 104 (66 / 38) | +0.872 | [+0.477, +1.264] | +51.4 | +0.27 | 0.005 | 0.272 | no |
| A0 vs Tag-CBF | niche_recall@20 | 3,321 | 184 (130 / 54) | +1.343 | [+0.788, +1.909] | +109.5 | +0.41 | 2.2e-08 | 1.5e-06 | yes |
| A0 vs W-Hybrid + RR-G | niche_recall@20 | 3,321 | 43 (40 / 3) | +0.656 | [+0.402, +0.936] | +34.3 | +0.86 | 1.7e-08 | 1.1e-06 | yes |
| A0 vs S-Hybrid-G + RR-G | niche_recall@20 | 3,321 | 55 (53 / 2) | +0.919 | [+0.621, +1.235] | +55.7 | +0.93 | 6.2e-12 | 4.6e-10 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | new_recall@20 | 4,991 | 96 (78 / 18) | +0.616 | [+0.384, +0.857] | +66.0 | +0.62 | 9.2e-10 | 6.5e-08 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | new_recall@20 | 4,991 | 42 (41 / 1) | +0.454 | [+0.303, +0.624] | +41.5 | +0.95 | 6.7e-10 | 4.8e-08 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | new_recall@20 | 4,991 | 117 (115 / 2) | +1.239 | [+0.988, +1.501] | +399.7 | +0.97 | 1.5e-25 | 1.4e-23 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | new_recall@20 | 4,991 | 24 (1 / 23) | -0.268 | [-0.415, -0.137] | -14.8 | -0.92 | 7.1e-06 | 4.1e-04 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | new_recall@20 | 4,991 | 84 (79 / 5) | +0.808 | [+0.606, +1.029] | +109.2 | +0.88 | 6.5e-16 | 5.2e-14 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | new_recall@20 | 4,991 | 62 (37 / 25) | +0.220 | [+0.016, +0.424] | +16.5 | +0.19 | 0.126 | 1 | no |
| A0 vs MostPop | new_recall@20 | 4,991 | 141 (141 / 0) | +1.548 | [+1.267, +1.851] | – | +1.00 | 1.6e-32 | 1.6e-30 | yes |
| A0 vs RecentPop | new_recall@20 | 4,991 | 270 (136 / 134) | -0.616 | [-1.101, -0.142] | -28.5 | +0.00 | 0.972 | 1 | no |
| A0 vs ItemKNN | new_recall@20 | 4,991 | 140 (121 / 19) | +1.216 | [+0.935, +1.510] | +365.4 | +0.73 | 5.9e-18 | 4.8e-16 | yes |
| A0 vs Tag-CBF | new_recall@20 | 4,991 | 137 (90 / 47) | +0.555 | [+0.269, +0.844] | +55.9 | +0.32 | 2.3e-04 | 0.012 | yes |
| A0 vs W-Hybrid + RR-G | new_recall@20 | 4,991 | 98 (94 / 4) | +0.975 | [+0.746, +1.218] | +169.9 | +0.92 | 9.5e-20 | 8.5e-18 | yes |
| A0 vs S-Hybrid-G + RR-G | new_recall@20 | 4,991 | 42 (40 / 2) | +0.412 | [+0.258, +0.579] | +36.3 | +0.90 | 4.5e-09 | 3.1e-07 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | coldstrict_recall@20 | 3,390 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | coldstrict_recall@20 | 3,390 | 15 (0 / 15) | -0.236 | [-0.388, -0.106] | -13.8 | -1.00 | 1.1e-04 | 0.006 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | coldstrict_recall@20 | 3,390 | 83 (78 / 5) | +1.448 | [+1.100, +1.830] | +6199.2 | +0.88 | 1.0e-15 | 8.0e-14 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | coldstrict_recall@20 | 3,390 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs MostPop | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs RecentPop | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs ItemKNN | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs Tag-CBF | coldstrict_recall@20 | 3,390 | 43 (31 / 12) | +0.392 | [+0.142, +0.660] | +36.4 | +0.44 | 0.004 | 0.189 | no |
| A0 vs W-Hybrid + RR-G | coldstrict_recall@20 | 3,390 | 78 (78 / 0) | +1.471 | [+1.124, +1.852] | – | +1.00 | 1.0e-18 | 9.2e-17 | yes |
| A0 vs S-Hybrid-G + RR-G | coldstrict_recall@20 | 3,390 | 20 (20 / 0) | +0.341 | [+0.183, +0.523] | +30.2 | +1.00 | 7.7e-06 | 4.4e-04 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | arp@20 | 11,802 | 11,802 (437 / 11,365) | -6.718 | [-6.811, -6.622] | -9.5 | -0.89 | <1e-300 | <1e-300 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | arp@20 | 11,802 | 11,490 (0 / 11,490) | -6.725 | [-6.846, -6.603] | -9.5 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | arp@20 | 11,802 | 11,802 (0 / 11,802) | -16.283 | [-16.404, -16.162] | -20.3 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | arp@20 | 11,802 | 11,802 (11,802 / 0) | +4.958 | [+4.885, +5.033] | +8.4 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | arp@20 | 11,802 | 11,802 (6,576 / 5,226) | -0.012 | [-0.026, +0.003] | -0.0 | +0.06 | 1.0e-07 | 6.5e-06 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | arp@20 | 11,802 | 11,802 (5,048 / 6,754) | +0.970 | [+0.781, +1.163] | +1.5 | -0.02 | 0.025 | 1 | no |
| A0 vs MostPop | arp@20 | 11,802 | 11,802 (0 / 11,802) | -30.774 | [-30.952, -30.595] | -32.5 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | arp@20 | 11,802 | 11,802 (1 / 11,801) | -20.385 | [-20.565, -20.206] | -24.2 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | arp@20 | 11,802 | 11,802 (1,949 / 9,853) | -10.369 | [-10.624, -10.107] | -14.0 | -0.69 | <1e-300 | <1e-300 | yes |
| A0 vs Tag-CBF | arp@20 | 11,802 | 11,802 (11,028 / 774) | +15.263 | [+15.084, +15.446] | +31.4 | +0.95 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | arp@20 | 11,802 | 11,802 (2 / 11,800) | -12.916 | [-13.007, -12.824] | -16.8 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | arp@20 | 11,802 | 11,771 (0 / 11,771) | -7.004 | [-7.098, -6.911] | -9.9 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | miscal@20 | 11,802 | 9,491 (1,637 / 7,854) | -2.930 | [-3.007, -2.852] | -39.3 | -0.77 | <1e-300 | <1e-300 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | miscal@20 | 11,802 | 10,862 (1,805 / 9,057) | -3.162 | [-3.259, -3.068] | -41.1 | -0.74 | <1e-300 | <1e-300 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | miscal@20 | 11,802 | 11,747 (833 / 10,914) | -11.474 | [-11.635, -11.320] | -71.7 | -0.95 | <1e-300 | <1e-300 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | miscal@20 | 11,802 | 9,703 (5,625 / 4,078) | -0.262 | [-0.322, -0.203] | -5.5 | +0.12 | 1.8e-29 | 1.7e-27 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | miscal@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | miscal@20 | 11,802 | 11,107 (3,704 / 7,403) | -2.403 | [-2.518, -2.288] | -34.7 | -0.44 | <1e-300 | <1e-300 | yes |
| A0 vs MostPop | miscal@20 | 11,802 | 11,802 (4 / 11,798) | -67.134 | [-67.419, -66.862] | -93.7 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | miscal@20 | 11,802 | 11,802 (169 / 11,633) | -30.444 | [-30.762, -30.141] | -87.1 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | miscal@20 | 11,802 | 11,549 (1,330 / 10,219) | -12.268 | [-12.460, -12.071] | -73.1 | -0.91 | <1e-300 | <1e-300 | yes |
| A0 vs Tag-CBF | miscal@20 | 11,802 | 11,649 (1,512 / 10,137) | -13.026 | [-13.262, -12.792] | -74.2 | -0.89 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | miscal@20 | 11,802 | 11,670 (1,687 / 9,983) | -6.254 | [-6.378, -6.129] | -58.0 | -0.84 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | miscal@20 | 11,802 | 11,534 (2,480 / 9,054) | -2.054 | [-2.132, -1.979] | -31.2 | -0.65 | <1e-300 | <1e-300 | yes |


## Mainstream

| Comparison | Metric | n | Non-zero (A0 higher / lower) | Mean diff ×100 | 95% CI ×100 | Rel. % | r | p raw | p Holm | Signif. |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | ndcg@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | ndcg@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | ndcg@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | ndcg@20 | 11,802 | 1,850 (1,527 / 323) | +1.166 | [+1.069, +1.266] | +26.0 | +0.66 | 2.1e-174 | 2.3e-172 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | ndcg@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | ndcg@20 | 11,802 | 2,417 (1,387 / 1,030) | +0.726 | [+0.569, +0.883] | +14.7 | +0.16 | 2.3e-14 | 1.7e-12 | yes |
| A0 vs MostPop | ndcg@20 | 11,802 | 2,568 (2,007 / 561) | +3.678 | [+3.427, +3.936] | +186.2 | +0.58 | 8.0e-186 | 8.7e-184 | yes |
| A0 vs RecentPop | ndcg@20 | 11,802 | 3,378 (2,046 / 1,332) | +1.584 | [+1.259, +1.916] | +38.9 | +0.21 | 2.4e-33 | 2.4e-31 | yes |
| A0 vs ItemKNN | ndcg@20 | 11,802 | 2,416 (1,388 / 1,028) | +0.731 | [+0.574, +0.888] | +14.9 | +0.16 | 1.4e-14 | 1.1e-12 | yes |
| A0 vs Tag-CBF | ndcg@20 | 11,802 | 2,371 (2,224 / 147) | +5.080 | [+4.830, +5.345] | +886.5 | +0.88 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | ndcg@20 | 11,802 | 1,359 (770 / 589) | +0.094 | [+0.044, +0.144] | +1.7 | +0.13 | 7.8e-07 | 4.8e-05 | yes |
| A0 vs S-Hybrid-G + RR-G | ndcg@20 | 11,802 | 1,462 (1,041 / 421) | +0.279 | [+0.224, +0.337] | +5.2 | +0.42 | 7.2e-59 | 7.5e-57 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | niche_recall@20 | 521 | 4 (0 / 4) | -0.768 | [-1.536, -0.192] | -100.0 | -1.00 | 0.046 | 1 | no |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | niche_recall@20 | 521 | 1 (0 / 1) | -0.192 | [-0.576, +0.000] | -100.0 | -1.00 | 0.317 | 1 | no |
| A0 vs MostPop | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs RecentPop | niche_recall@20 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs ItemKNN | niche_recall@20 | 521 | 1 (0 / 1) | -0.192 | [-0.576, +0.000] | -100.0 | -1.00 | 0.317 | 1 | no |
| A0 vs Tag-CBF | niche_recall@20 | 521 | 5 (0 / 5) | -0.960 | [-1.919, -0.192] | -100.0 | -1.00 | 0.025 | 1 | no |
| A0 vs W-Hybrid + RR-G | niche_recall@20 | 521 | 1 (0 / 1) | -0.192 | [-0.576, +0.000] | -100.0 | -1.00 | 0.317 | 1 | no |
| A0 vs S-Hybrid-G + RR-G | niche_recall@20 | 521 | 2 (0 / 2) | -0.384 | [-0.960, +0.000] | -100.0 | -1.00 | 0.157 | 1 | no |
| A0 vs A1 − switching (W-Hybrid + RR-P) | new_recall@20 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | new_recall@20 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | new_recall@20 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | new_recall@20 | 1,890 | 46 (3 / 43) | -1.869 | [-2.531, -1.261] | -75.4 | -0.87 | 3.7e-09 | 2.6e-07 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | new_recall@20 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | new_recall@20 | 1,890 | 12 (6 / 6) | +0.026 | [-0.291, +0.344] | +4.5 | +0.00 | 0.999 | 1 | no |
| A0 vs MostPop | new_recall@20 | 1,890 | 12 (12 / 0) | +0.608 | [+0.291, +0.979] | – | +1.00 | 5.3e-04 | 0.029 | yes |
| A0 vs RecentPop | new_recall@20 | 1,890 | 111 (10 / 101) | -4.674 | [-5.732, -3.660] | -88.5 | -0.82 | 5.7e-18 | 4.7e-16 | yes |
| A0 vs ItemKNN | new_recall@20 | 1,890 | 12 (6 / 6) | +0.026 | [-0.291, +0.344] | +4.5 | +0.00 | 0.999 | 1 | no |
| A0 vs Tag-CBF | new_recall@20 | 1,890 | 39 (9 / 30) | -1.085 | [-1.720, -0.450] | -64.1 | -0.54 | 7.7e-04 | 0.041 | yes |
| A0 vs W-Hybrid + RR-G | new_recall@20 | 1,890 | 9 (0 / 9) | -0.450 | [-0.767, -0.185] | -42.5 | -1.00 | 0.003 | 0.140 | no |
| A0 vs S-Hybrid-G + RR-G | new_recall@20 | 1,890 | 31 (0 / 31) | -1.473 | [-2.037, -0.970] | -70.8 | -1.00 | 2.6e-08 | 1.7e-06 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | coldstrict_recall@20 | 1,111 | 34 (0 / 34) | -2.745 | [-3.735, -1.845] | -100.0 | -1.00 | 5.5e-09 | 3.8e-07 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs MostPop | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs RecentPop | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs ItemKNN | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs Tag-CBF | coldstrict_recall@20 | 1,111 | 23 (0 / 23) | -1.980 | [-2.835, -1.215] | -100.0 | -1.00 | 1.6e-06 | 9.6e-05 | yes |
| A0 vs W-Hybrid + RR-G | coldstrict_recall@20 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs S-Hybrid-G + RR-G | coldstrict_recall@20 | 1,111 | 24 (0 / 24) | -1.980 | [-2.835, -1.215] | -100.0 | -1.00 | 9.6e-07 | 5.8e-05 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | arp@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | arp@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | arp@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | arp@20 | 11,802 | 11,802 (11,802 / 0) | +25.931 | [+25.707, +26.156] | +43.2 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | arp@20 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | arp@20 | 11,802 | 11,798 (5,349 / 6,449) | +0.264 | [+0.191, +0.339] | +0.3 | -0.07 | 3.0e-10 | 2.2e-08 | yes |
| A0 vs MostPop | arp@20 | 11,802 | 11,802 (5 / 11,797) | -8.755 | [-8.832, -8.674] | -9.2 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | arp@20 | 11,802 | 11,802 (8,194 / 3,608) | +1.607 | [+1.529, +1.687] | +1.9 | +0.45 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | arp@20 | 11,802 | 11,798 (5,368 / 6,430) | +0.412 | [+0.327, +0.499] | +0.5 | -0.06 | 2.6e-08 | 1.7e-06 | yes |
| A0 vs Tag-CBF | arp@20 | 11,802 | 11,799 (11,799 / 0) | +32.651 | [+32.471, +32.832] | +61.2 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | arp@20 | 11,802 | 10,059 (10,059 / 0) | +3.623 | [+3.467, +3.776] | +4.4 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | arp@20 | 11,802 | 11,802 (11,802 / 0) | +9.470 | [+9.390, +9.552] | +12.4 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | miscal@20 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | miscal@20 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | miscal@20 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | miscal@20 | 11,799 | 11,788 (5,175 / 6,613) | -5.707 | [-6.026, -5.390] | -36.2 | -0.29 | 1.1e-159 | 1.2e-157 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | miscal@20 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | miscal@20 | 11,799 | 10,356 (4,532 / 5,824) | -0.855 | [-0.971, -0.742] | -7.8 | -0.16 | 9.0e-53 | 9.3e-51 | yes |
| A0 vs MostPop | miscal@20 | 11,799 | 11,785 (21 / 11,764) | -45.223 | [-45.545, -44.896] | -81.8 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | miscal@20 | 11,799 | 11,039 (4,015 / 7,024) | -4.057 | [-4.236, -3.879] | -28.7 | -0.42 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | miscal@20 | 11,799 | 10,360 (4,548 / 5,812) | -0.816 | [-0.934, -0.701] | -7.5 | -0.16 | 3.5e-50 | 3.6e-48 | yes |
| A0 vs Tag-CBF | miscal@20 | 11,799 | 11,774 (1,412 / 10,362) | -25.904 | [-26.318, -25.487] | -72.0 | -0.91 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | miscal@20 | 11,799 | 8,622 (7,036 / 1,586) | +1.540 | [+1.427, +1.652] | +18.1 | +0.66 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | miscal@20 | 11,799 | 11,737 (8,047 / 3,690) | +3.003 | [+2.867, +3.135] | +42.5 | +0.50 | <1e-300 | <1e-300 | yes |


## Long-tail coverage@20 (group level, no p-value)

| Comparison | Group | A0 | Other | Diff (5 seeds) | Same sign in all seeds |
|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | explorer | 0.2530 | 0.2084 | +0.0447 ± 0.0009 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | mainstream | 0.0097 | 0.0097 | +0.0000 ± 0.0000 | no difference |
| A0 vs A2 − re-ranking (S-Hybrid-P) | explorer | 0.2530 | 0.1089 | +0.1441 ± 0.0016 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | mainstream | 0.0097 | 0.0097 | +0.0000 ± 0.0000 | no difference |
| A0 vs A3 − switching − re-ranking (EASE) | explorer | 0.2530 | 0.0464 | +0.2066 ± 0.0015 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | mainstream | 0.0097 | 0.0097 | +0.0000 ± 0.0000 | no difference |
| A0 vs A4 − per-player scaling (F = 1 for all) | explorer | 0.2530 | 0.2795 | -0.0265 ± 0.0007 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | mainstream | 0.0097 | 0.2407 | -0.2310 ± 0.0030 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | explorer | 0.2530 | 0.5365 | -0.2835 ± 0.0011 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | mainstream | 0.0097 | 0.0097 | +0.0000 ± 0.0000 | no difference |
| A0 vs A6 EASE → ItemKNN (k = 200) | explorer | 0.2530 | 0.2490 | +0.0041 ± 0.0018 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | mainstream | 0.0097 | 0.0344 | -0.0247 ± 0.0023 | yes |
| A0 vs MostPop | explorer | 0.2530 | 0.0000 | +0.2530 ± 0.0011 | yes |
| A0 vs MostPop | mainstream | 0.0097 | 0.0000 | +0.0097 ± 0.0004 | yes |
| A0 vs RecentPop | explorer | 0.2530 | 0.0002 | +0.2528 ± 0.0011 | yes |
| A0 vs RecentPop | mainstream | 0.0097 | 0.0002 | +0.0095 ± 0.0004 | yes |
| A0 vs ItemKNN | explorer | 0.2530 | 0.1865 | +0.0665 ± 0.0005 | yes |
| A0 vs ItemKNN | mainstream | 0.0097 | 0.0437 | -0.0340 ± 0.0033 | yes |
| A0 vs Tag-CBF | explorer | 0.2530 | 0.2115 | +0.0415 ± 0.0017 | yes |
| A0 vs Tag-CBF | mainstream | 0.0097 | 0.3091 | -0.2994 ± 0.0049 | yes |
| A0 vs W-Hybrid + RR-G | explorer | 0.2530 | 0.0969 | +0.1561 ± 0.0018 | yes |
| A0 vs W-Hybrid + RR-G | mainstream | 0.0097 | 0.0613 | -0.0516 ± 0.0013 | yes |
| A0 vs S-Hybrid-G + RR-G | explorer | 0.2530 | 0.1395 | +0.1136 ± 0.0016 | yes |
| A0 vs S-Hybrid-G + RR-G | mainstream | 0.0097 | 0.1418 | -0.1321 ± 0.0019 | yes |
