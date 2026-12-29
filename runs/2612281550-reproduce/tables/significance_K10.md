# Significance tests, K = 10 (test phase)

Difference = A0 (full system) − other model, per player. Explorers: each of the 11,802 test explorers once; mainstream: the sample of seed 0 (11,802 players). n: players with a defined metric; non-zero: pairs with a non-zero difference (A0 higher / A0 lower). Two-sided Wilcoxon signed-rank test (Pratt zeros); Holm over the 144 tests of this table; significant at 0.05. 95% CI: bootstrap over players (10,000 repetitions, seed 0) of the mean difference. Rel.: mean difference / mean of the other model (– when that mean is 0). r: matched-pairs rank-biserial correlation, computed on the non-zero pairs. No non-zero pair: p = 1. ARP, Miscal.: a negative difference means less popular / better calibrated lists of A0. A5: per-player mean over its 5 seeds. These means weight every explorer once, so they differ slightly from the bootstrap means of table_main.


## Explorers

| Comparison | Metric | n | Non-zero (A0 higher / lower) | Mean diff ×100 | 95% CI ×100 | Rel. % | r | p raw | p Holm | Signif. |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | ndcg@10 | 11,802 | 695 (36 / 659) | -0.123 | [-0.155, -0.092] | -4.0 | -0.89 | 1.0e-122 | 1.1e-120 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | ndcg@10 | 11,802 | 1,009 (507 / 502) | +0.037 | [-0.019, +0.096] | +1.3 | +0.01 | 0.827 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | ndcg@10 | 11,802 | 1,167 (484 / 683) | -0.090 | [-0.152, -0.028] | -3.0 | -0.17 | 8.8e-09 | 6.9e-07 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | ndcg@10 | 11,802 | 634 (454 / 180) | +0.141 | [+0.108, +0.175] | +5.1 | +0.43 | 9.4e-28 | 9.7e-26 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | ndcg@10 | 11,802 | 39 (36 / 3) | +0.048 | [+0.031, +0.066] | +1.7 | +0.85 | 1.3e-07 | 9.2e-06 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | ndcg@10 | 11,802 | 1,678 (1,002 / 676) | +0.515 | [+0.378, +0.656] | +21.4 | +0.20 | 1.4e-15 | 1.3e-13 | yes |
| A0 vs MostPop | ndcg@10 | 11,802 | 1,714 (1,379 / 335) | +2.121 | [+1.937, +2.310] | +264.3 | +0.61 | 5.0e-142 | 5.5e-140 | yes |
| A0 vs RecentPop | ndcg@10 | 11,802 | 2,351 (1,391 / 960) | +0.878 | [+0.656, +1.105] | +42.9 | +0.18 | 6.4e-19 | 6.3e-17 | yes |
| A0 vs ItemKNN | ndcg@10 | 11,802 | 1,755 (1,016 / 739) | +0.458 | [+0.320, +0.602] | +18.6 | +0.16 | 2.6e-11 | 2.2e-09 | yes |
| A0 vs Tag-CBF | ndcg@10 | 11,802 | 1,629 (1,420 / 209) | +2.440 | [+2.261, +2.627] | +505.6 | +0.75 | 2.0e-199 | 2.2e-197 | yes |
| A0 vs W-Hybrid + RR-G | ndcg@10 | 11,802 | 925 (302 / 623) | -0.122 | [-0.167, -0.077] | -4.0 | -0.34 | 1.2e-25 | 1.2e-23 | yes |
| A0 vs S-Hybrid-G + RR-G | ndcg@10 | 11,802 | 849 (323 / 526) | -0.016 | [-0.053, +0.020] | -0.5 | -0.23 | 1.1e-11 | 9.6e-10 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | niche_recall@10 | 3,321 | 7 (0 / 7) | -0.072 | [-0.152, -0.017] | -4.9 | -1.00 | 0.008 | 0.448 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | niche_recall@10 | 3,321 | 47 (47 / 0) | +0.768 | [+0.524, +1.039] | +123.1 | +1.00 | 7.1e-12 | 6.5e-10 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | niche_recall@10 | 3,321 | 42 (42 / 0) | +0.706 | [+0.469, +0.969] | +103.1 | +1.00 | 9.1e-11 | 7.9e-09 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | niche_recall@10 | 3,321 | 9 (8 / 1) | +0.053 | [-0.042, +0.150] | +4.0 | +0.78 | 0.020 | 1 | no |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | niche_recall@10 | 3,321 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | niche_recall@10 | 3,321 | 67 (28 / 39) | -0.049 | [-0.351, +0.247] | -3.4 | -0.16 | 0.182 | 1 | no |
| A0 vs MostPop | niche_recall@10 | 3,321 | 78 (78 / 0) | +1.392 | [+1.051, +1.752] | – | +1.00 | 1.0e-18 | 1.0e-16 | yes |
| A0 vs RecentPop | niche_recall@10 | 3,321 | 78 (78 / 0) | +1.392 | [+1.051, +1.752] | – | +1.00 | 1.0e-18 | 1.0e-16 | yes |
| A0 vs ItemKNN | niche_recall@10 | 3,321 | 70 (43 / 27) | +0.443 | [+0.144, +0.752] | +46.6 | +0.23 | 0.054 | 1 | no |
| A0 vs Tag-CBF | niche_recall@10 | 3,321 | 109 (74 / 35) | +0.688 | [+0.261, +1.127] | +97.8 | +0.36 | 1.9e-04 | 0.011 | yes |
| A0 vs W-Hybrid + RR-G | niche_recall@10 | 3,321 | 20 (20 / 0) | +0.323 | [+0.163, +0.506] | +30.2 | +1.00 | 7.7e-06 | 5.1e-04 | yes |
| A0 vs S-Hybrid-G + RR-G | niche_recall@10 | 3,321 | 26 (26 / 0) | +0.405 | [+0.228, +0.608] | +41.0 | +1.00 | 3.4e-07 | 2.4e-05 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | new_recall@10 | 4,991 | 40 (36 / 4) | +0.408 | [+0.258, +0.574] | +130.2 | +0.80 | 4.1e-07 | 2.9e-05 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | new_recall@10 | 4,991 | 18 (18 / 0) | +0.187 | [+0.093, +0.297] | +35.1 | +1.00 | 2.2e-05 | 0.001 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | new_recall@10 | 4,991 | 51 (51 / 0) | +0.586 | [+0.413, +0.781] | +430.2 | +1.00 | 9.2e-13 | 8.5e-11 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | new_recall@10 | 4,991 | 32 (5 / 27) | -0.212 | [-0.338, -0.094] | -22.7 | -0.69 | 1.0e-04 | 0.006 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | new_recall@10 | 4,991 | 39 (36 / 3) | +0.417 | [+0.267, +0.582] | +136.5 | +0.85 | 1.2e-07 | 9.2e-06 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | new_recall@10 | 4,991 | 34 (15 / 19) | -0.037 | [-0.189, +0.109] | -4.9 | -0.12 | 0.493 | 1 | no |
| A0 vs MostPop | new_recall@10 | 4,991 | 67 (67 / 0) | +0.722 | [+0.534, +0.933] | – | +1.00 | 2.7e-16 | 2.6e-14 | yes |
| A0 vs RecentPop | new_recall@10 | 4,991 | 124 (65 / 59) | -0.205 | [-0.524, +0.105] | -22.2 | +0.05 | 0.608 | 1 | no |
| A0 vs ItemKNN | new_recall@10 | 4,991 | 67 (54 / 13) | +0.508 | [+0.308, +0.723] | +238.1 | +0.61 | 5.3e-07 | 3.7e-05 | yes |
| A0 vs Tag-CBF | new_recall@10 | 4,991 | 83 (45 / 38) | +0.096 | [-0.114, +0.309] | +15.3 | +0.08 | 0.441 | 1 | no |
| A0 vs W-Hybrid + RR-G | new_recall@10 | 4,991 | 47 (47 / 0) | +0.529 | [+0.363, +0.712] | +274.2 | +1.00 | 7.1e-12 | 6.5e-10 | yes |
| A0 vs S-Hybrid-G + RR-G | new_recall@10 | 4,991 | 11 (11 / 0) | +0.106 | [+0.040, +0.186] | +17.2 | +1.00 | 9.1e-04 | 0.052 | no |
| A0 vs A1 − switching (W-Hybrid + RR-P) | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | coldstrict_recall@10 | 3,390 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | coldstrict_recall@10 | 3,390 | 24 (0 / 24) | -0.411 | [-0.616, -0.231] | -36.4 | -1.00 | 9.6e-07 | 6.6e-05 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | coldstrict_recall@10 | 3,390 | 39 (36 / 3) | +0.710 | [+0.461, +0.993] | +7403.4 | +0.85 | 1.2e-07 | 9.2e-06 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | coldstrict_recall@10 | 3,390 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs MostPop | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs RecentPop | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs ItemKNN | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs Tag-CBF | coldstrict_recall@10 | 3,390 | 33 (17 / 16) | +0.063 | [-0.174, +0.295] | +9.5 | +0.03 | 0.860 | 1 | no |
| A0 vs W-Hybrid + RR-G | coldstrict_recall@10 | 3,390 | 36 (36 / 0) | +0.719 | [+0.472, +1.001] | – | +1.00 | 2.0e-09 | 1.7e-07 | yes |
| A0 vs S-Hybrid-G + RR-G | coldstrict_recall@10 | 3,390 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A1 − switching (W-Hybrid + RR-P) | arp@10 | 11,802 | 11,794 (150 / 11,644) | -5.466 | [-5.523, -5.409] | -7.3 | -0.96 | <1e-300 | <1e-300 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | arp@10 | 11,802 | 10,008 (0 / 10,008) | -4.966 | [-5.064, -4.870] | -6.7 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | arp@10 | 11,802 | 11,802 (0 / 11,802) | -11.469 | [-11.566, -11.373] | -14.2 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | arp@10 | 11,802 | 11,802 (11,802 / 0) | +6.753 | [+6.698, +6.808] | +10.8 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | arp@10 | 11,802 | 11,799 (7,306 / 4,493) | -0.036 | [-0.052, -0.020] | -0.1 | +0.10 | 1.4e-19 | 1.4e-17 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | arp@10 | 11,802 | 11,793 (5,918 / 5,875) | +2.960 | [+2.757, +3.168] | +4.5 | +0.15 | 1.7e-45 | 1.8e-43 | yes |
| A0 vs MostPop | arp@10 | 11,802 | 11,802 (0 / 11,802) | -26.441 | [-26.615, -26.270] | -27.6 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | arp@10 | 11,802 | 11,802 (248 / 11,554) | -13.859 | [-14.036, -13.688] | -16.7 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | arp@10 | 11,802 | 11,802 (2,460 / 9,342) | -5.300 | [-5.562, -5.030] | -7.1 | -0.52 | <1e-300 | <1e-300 | yes |
| A0 vs Tag-CBF | arp@10 | 11,802 | 11,802 (11,395 / 407) | +19.491 | [+19.296, +19.688] | +39.1 | +0.99 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | arp@10 | 11,802 | 11,802 (1 / 11,801) | -8.789 | [-8.862, -8.719] | -11.3 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | arp@10 | 11,802 | 6,938 (0 / 6,938) | -2.636 | [-2.707, -2.564] | -3.7 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | miscal@10 | 11,802 | 8,062 (979 / 7,083) | -4.060 | [-4.155, -3.967] | -35.2 | -0.83 | <1e-300 | <1e-300 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | miscal@10 | 11,802 | 8,697 (1,203 / 7,494) | -4.102 | [-4.212, -3.992] | -35.5 | -0.78 | <1e-300 | <1e-300 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | miscal@10 | 11,802 | 11,658 (807 / 10,851) | -11.829 | [-11.998, -11.659] | -61.3 | -0.95 | <1e-300 | <1e-300 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | miscal@10 | 11,802 | 9,419 (6,783 / 2,636) | +1.463 | [+1.395, +1.532] | +24.4 | +0.51 | <1e-300 | <1e-300 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | miscal@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | miscal@10 | 11,802 | 10,173 (3,717 / 6,456) | -2.569 | [-2.722, -2.416] | -25.6 | -0.34 | 1.1e-219 | 1.2e-217 | yes |
| A0 vs MostPop | miscal@10 | 11,802 | 11,802 (0 / 11,802) | -77.637 | [-77.875, -77.400] | -91.2 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | miscal@10 | 11,802 | 11,797 (446 / 11,351) | -24.558 | [-24.879, -24.244] | -76.7 | -0.98 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | miscal@10 | 11,802 | 11,271 (1,616 / 9,655) | -12.036 | [-12.255, -11.812] | -61.7 | -0.85 | <1e-300 | <1e-300 | yes |
| A0 vs Tag-CBF | miscal@10 | 11,802 | 11,507 (2,827 / 8,680) | -10.440 | [-10.719, -10.163] | -58.3 | -0.68 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | miscal@10 | 11,802 | 11,290 (1,258 / 10,032) | -7.324 | [-7.459, -7.194] | -49.5 | -0.89 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | miscal@10 | 11,802 | 5,705 (1,118 / 4,587) | -1.662 | [-1.733, -1.591] | -18.2 | -0.64 | <1e-300 | <1e-300 | yes |


## Mainstream

| Comparison | Metric | n | Non-zero (A0 higher / lower) | Mean diff ×100 | 95% CI ×100 | Rel. % | r | p raw | p Holm | Signif. |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | ndcg@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | ndcg@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | ndcg@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | ndcg@10 | 11,802 | 1,002 (783 / 219) | +0.667 | [+0.584, +0.755] | +18.4 | +0.57 | 1.4e-71 | 1.5e-69 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | ndcg@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | ndcg@10 | 11,802 | 1,580 (894 / 686) | +0.508 | [+0.348, +0.668] | +13.4 | +0.13 | 8.6e-08 | 6.5e-06 | yes |
| A0 vs MostPop | ndcg@10 | 11,802 | 1,721 (1,324 / 397) | +2.827 | [+2.584, +3.080] | +192.0 | +0.55 | 4.1e-113 | 4.4e-111 | yes |
| A0 vs RecentPop | ndcg@10 | 11,802 | 2,450 (1,371 / 1,079) | +0.886 | [+0.572, +1.211] | +25.9 | +0.12 | 4.0e-09 | 3.2e-07 | yes |
| A0 vs ItemKNN | ndcg@10 | 11,802 | 1,579 (895 / 684) | +0.512 | [+0.353, +0.673] | +13.5 | +0.14 | 5.6e-08 | 4.3e-06 | yes |
| A0 vs Tag-CBF | ndcg@10 | 11,802 | 1,535 (1,435 / 100) | +3.850 | [+3.611, +4.102] | +857.5 | +0.87 | 4.1e-255 | 4.6e-253 | yes |
| A0 vs W-Hybrid + RR-G | ndcg@10 | 11,802 | 636 (360 / 276) | +0.048 | [+0.004, +0.094] | +1.1 | +0.13 | 9.3e-04 | 0.052 | no |
| A0 vs S-Hybrid-G + RR-G | ndcg@10 | 11,802 | 664 (412 / 252) | +0.233 | [+0.180, +0.287] | +5.7 | +0.24 | 2.8e-10 | 2.4e-08 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | niche_recall@10 | 521 | 2 (0 / 2) | -0.384 | [-0.960, +0.000] | -100.0 | -1.00 | 0.157 | 1 | no |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs MostPop | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs RecentPop | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs ItemKNN | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs Tag-CBF | niche_recall@10 | 521 | 4 (0 / 4) | -0.768 | [-1.536, -0.192] | -100.0 | -1.00 | 0.046 | 1 | no |
| A0 vs W-Hybrid + RR-G | niche_recall@10 | 521 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs S-Hybrid-G + RR-G | niche_recall@10 | 521 | 1 (0 / 1) | -0.192 | [-0.576, +0.000] | -100.0 | -1.00 | 0.317 | 1 | no |
| A0 vs A1 − switching (W-Hybrid + RR-P) | new_recall@10 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | new_recall@10 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | new_recall@10 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | new_recall@10 | 1,890 | 27 (0 / 27) | -1.287 | [-1.817, -0.820] | -85.9 | -1.00 | 2.0e-07 | 1.5e-05 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | new_recall@10 | 1,890 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | new_recall@10 | 1,890 | 6 (3 / 3) | +0.000 | [-0.265, +0.265] | +0.0 | +0.00 | 1 | 1 | no |
| A0 vs MostPop | new_recall@10 | 1,890 | 4 (4 / 0) | +0.212 | [+0.053, +0.423] | – | +1.00 | 0.046 | 1 | no |
| A0 vs RecentPop | new_recall@10 | 1,890 | 31 (4 / 27) | -1.190 | [-1.772, -0.635] | -84.9 | -0.74 | 3.6e-05 | 0.002 | yes |
| A0 vs ItemKNN | new_recall@10 | 1,890 | 6 (3 / 3) | +0.000 | [-0.265, +0.265] | +0.0 | +0.00 | 1 | 1 | no |
| A0 vs Tag-CBF | new_recall@10 | 1,890 | 17 (1 / 16) | -0.794 | [-1.270, -0.370] | -78.9 | -0.88 | 2.7e-04 | 0.016 | yes |
| A0 vs W-Hybrid + RR-G | new_recall@10 | 1,890 | 4 (0 / 4) | -0.212 | [-0.423, -0.053] | -50.0 | -1.00 | 0.046 | 1 | no |
| A0 vs S-Hybrid-G + RR-G | new_recall@10 | 1,890 | 19 (0 / 19) | -0.926 | [-1.376, -0.529] | -81.4 | -1.00 | 1.3e-05 | 8.5e-04 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | coldstrict_recall@10 | 1,111 | 24 (0 / 24) | -1.980 | [-2.835, -1.215] | -100.0 | -1.00 | 9.6e-07 | 6.6e-05 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs MostPop | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs RecentPop | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs ItemKNN | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs Tag-CBF | coldstrict_recall@10 | 1,111 | 12 (0 / 12) | -1.080 | [-1.710, -0.540] | -100.0 | -1.00 | 5.3e-04 | 0.031 | yes |
| A0 vs W-Hybrid + RR-G | coldstrict_recall@10 | 1,111 | 0 (0 / 0) | 0 | [0, 0] | – | 0 | 1 | 1 | no |
| A0 vs S-Hybrid-G + RR-G | coldstrict_recall@10 | 1,111 | 15 (0 / 15) | -1.260 | [-1.935, -0.675] | -100.0 | -1.00 | 1.1e-04 | 0.007 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | arp@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | arp@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | arp@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | arp@10 | 11,802 | 11,802 (11,802 / 0) | +19.667 | [+19.515, +19.821] | +29.6 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | arp@10 | 11,802 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | arp@10 | 11,802 | 11,778 (5,224 / 6,554) | +0.118 | [+0.031, +0.206] | +0.1 | -0.10 | 2.5e-20 | 2.5e-18 | yes |
| A0 vs MostPop | arp@10 | 11,802 | 11,802 (3 / 11,799) | -9.604 | [-9.695, -9.513] | -10.0 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | arp@10 | 11,802 | 11,802 (8,985 / 2,817) | +2.951 | [+2.860, +3.043] | +3.5 | +0.62 | <1e-300 | <1e-300 | yes |
| A0 vs ItemKNN | arp@10 | 11,802 | 11,778 (5,239 / 6,539) | +0.251 | [+0.156, +0.350] | +0.3 | -0.09 | 3.8e-18 | 3.6e-16 | yes |
| A0 vs Tag-CBF | arp@10 | 11,802 | 11,799 (11,799 / 0) | +31.441 | [+31.233, +31.644] | +57.5 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | arp@10 | 11,802 | 6,641 (6,641 / 0) | +1.859 | [+1.779, +1.943] | +2.2 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | arp@10 | 11,802 | 11,802 (11,802 / 0) | +8.634 | [+8.586, +8.684] | +11.1 | +1.00 | <1e-300 | <1e-300 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | miscal@10 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A2 − re-ranking (S-Hybrid-P) | miscal@10 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A3 − switching − re-ranking (EASE) | miscal@10 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A4 − per-player scaling (F = 1 for all) | miscal@10 | 11,799 | 11,711 (6,490 / 5,221) | +0.267 | [+0.016, +0.517] | +2.2 | +0.09 | 2.4e-18 | 2.3e-16 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | miscal@10 | 11,799 | 0 (0 / 0) | 0 | [0, 0] | +0.0 | 0 | 1 | 1 | no |
| A0 vs A6 EASE → ItemKNN (k = 200) | miscal@10 | 11,799 | 9,282 (4,157 / 5,125) | -1.146 | [-1.309, -0.983] | -8.3 | -0.14 | 2.1e-38 | 2.2e-36 | yes |
| A0 vs MostPop | miscal@10 | 11,799 | 11,753 (11 / 11,742) | -56.712 | [-57.030, -56.394] | -81.8 | -1.00 | <1e-300 | <1e-300 | yes |
| A0 vs RecentPop | miscal@10 | 11,799 | 10,619 (6,074 / 4,545) | +0.764 | [+0.557, +0.970] | +6.5 | +0.13 | 9.3e-33 | 9.7e-31 | yes |
| A0 vs ItemKNN | miscal@10 | 11,799 | 9,287 (4,165 / 5,122) | -1.129 | [-1.294, -0.965] | -8.2 | -0.14 | 1.8e-37 | 1.9e-35 | yes |
| A0 vs Tag-CBF | miscal@10 | 11,799 | 11,703 (2,029 / 9,674) | -22.885 | [-23.333, -22.433] | -64.5 | -0.82 | <1e-300 | <1e-300 | yes |
| A0 vs W-Hybrid + RR-G | miscal@10 | 11,799 | 5,245 (4,297 / 948) | +1.760 | [+1.672, +1.848] | +16.2 | +0.66 | <1e-300 | <1e-300 | yes |
| A0 vs S-Hybrid-G + RR-G | miscal@10 | 11,799 | 11,580 (7,940 / 3,640) | +3.864 | [+3.731, +3.996] | +44.2 | +0.55 | <1e-300 | <1e-300 | yes |


## Long-tail coverage@10 (group level, no p-value)

| Comparison | Group | A0 | Other | Diff (5 seeds) | Same sign in all seeds |
|---|---|---|---|---|---|
| A0 vs A1 − switching (W-Hybrid + RR-P) | explorer | 0.1193 | 0.0937 | +0.0256 ± 0.0013 | yes |
| A0 vs A1 − switching (W-Hybrid + RR-P) | mainstream | 0.0049 | 0.0049 | +0.0000 ± 0.0000 | no difference |
| A0 vs A2 − re-ranking (S-Hybrid-P) | explorer | 0.1193 | 0.0593 | +0.0600 ± 0.0014 | yes |
| A0 vs A2 − re-ranking (S-Hybrid-P) | mainstream | 0.0049 | 0.0049 | +0.0000 ± 0.0000 | no difference |
| A0 vs A3 − switching − re-ranking (EASE) | explorer | 0.1193 | 0.0272 | +0.0921 ± 0.0016 | yes |
| A0 vs A3 − switching − re-ranking (EASE) | mainstream | 0.0049 | 0.0049 | +0.0000 ± 0.0000 | no difference |
| A0 vs A4 − per-player scaling (F = 1 for all) | explorer | 0.1193 | 0.1426 | -0.0233 ± 0.0012 | yes |
| A0 vs A4 − per-player scaling (F = 1 for all) | mainstream | 0.0049 | 0.1356 | -0.1307 ± 0.0013 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | explorer | 0.1193 | 0.2643 | -0.1450 ± 0.0013 | yes |
| A0 vs A5 − Tag-CBF (random C_O games in the slots) | mainstream | 0.0049 | 0.0049 | +0.0000 ± 0.0000 | no difference |
| A0 vs A6 EASE → ItemKNN (k = 200) | explorer | 0.1193 | 0.1540 | -0.0347 ± 0.0025 | yes |
| A0 vs A6 EASE → ItemKNN (k = 200) | mainstream | 0.0049 | 0.0180 | -0.0131 ± 0.0012 | yes |
| A0 vs MostPop | explorer | 0.1193 | 0.0000 | +0.1193 ± 0.0019 | yes |
| A0 vs MostPop | mainstream | 0.0049 | 0.0000 | +0.0049 ± 0.0003 | yes |
| A0 vs RecentPop | explorer | 0.1193 | 0.0001 | +0.1192 ± 0.0019 | yes |
| A0 vs RecentPop | mainstream | 0.0049 | 0.0001 | +0.0048 ± 0.0003 | yes |
| A0 vs ItemKNN | explorer | 0.1193 | 0.1148 | +0.0045 ± 0.0018 | yes |
| A0 vs ItemKNN | mainstream | 0.0049 | 0.0218 | -0.0169 ± 0.0016 | yes |
| A0 vs Tag-CBF | explorer | 0.1193 | 0.1353 | -0.0160 ± 0.0018 | yes |
| A0 vs Tag-CBF | mainstream | 0.0049 | 0.2003 | -0.1954 ± 0.0039 | yes |
| A0 vs W-Hybrid + RR-G | explorer | 0.1193 | 0.0473 | +0.0720 ± 0.0012 | yes |
| A0 vs W-Hybrid + RR-G | mainstream | 0.0049 | 0.0160 | -0.0111 ± 0.0008 | yes |
| A0 vs S-Hybrid-G + RR-G | explorer | 0.1193 | 0.0768 | +0.0425 ± 0.0011 | yes |
| A0 vs S-Hybrid-G + RR-G | mainstream | 0.0049 | 0.0717 | -0.0668 ± 0.0004 | yes |
