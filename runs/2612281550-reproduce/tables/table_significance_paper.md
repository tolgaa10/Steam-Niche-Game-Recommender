# Paired comparison of the full system with the ablation variants and the other models, K = 10

Cell: mean paired difference ×100 (A0 − other model), Holm marker, and in brackets the matched-pairs rank-biserial r. * p < 0.05, ** p < 0.01, *** p < 0.001 after Holm over all 144 tests of the primary family (12 comparisons × 6 metrics × 2 groups). 0: the two lists give the same value for every player. Details: significance_K10.md.

| A0 vs | Explorers NDCG | Explorers Niche-R | Explorers New-R | Explorers CS-R | Mainstream NDCG | Mainstream Niche-R | Mainstream New-R | Mainstream CS-R |
|---|---|---|---|---|---|---|---|---|
| A1 − switching (W-Hybrid + RR-P) | -0.12*** (-0.89) | -0.07 (-1.00) | +0.41*** (+0.80) | +0.72*** (+1.00) | 0 | 0 | 0 | 0 |
| A2 − re-ranking (S-Hybrid-P) | +0.04 (+0.01) | +0.77*** (+1.00) | +0.19** (+1.00) | 0 | 0 | 0 | 0 | 0 |
| A3 − switching − re-ranking (EASE) | -0.09*** (-0.17) | +0.71*** (+1.00) | +0.59*** (+1.00) | +0.72*** (+1.00) | 0 | 0 | 0 | 0 |
| A4 − per-player scaling (F = 1 for all) | +0.14*** (+0.43) | +0.05 (+0.78) | -0.21** (-0.69) | -0.41*** (-1.00) | +0.67*** (+0.57) | -0.38 (-1.00) | -1.29*** (-1.00) | -1.98*** (-1.00) |
| A5 − Tag-CBF (random C_O games in the slots) | +0.05*** (+0.85) | 0 | +0.42*** (+0.85) | +0.71*** (+0.85) | 0 | 0 | 0 | 0 |
| A6 EASE → ItemKNN (k = 200) | +0.51*** (+0.20) | -0.05 (-0.16) | -0.04 (-0.12) | 0 | +0.51*** (+0.13) | 0 | +0.00 (+0.00) | 0 |
| MostPop | +2.12*** (+0.61) | +1.39*** (+1.00) | +0.72*** (+1.00) | +0.72*** (+1.00) | +2.83*** (+0.55) | 0 | +0.21 (+1.00) | 0 |
| RecentPop | +0.88*** (+0.18) | +1.39*** (+1.00) | -0.21 (+0.05) | +0.72*** (+1.00) | +0.89*** (+0.12) | 0 | -1.19** (-0.74) | 0 |
| ItemKNN | +0.46*** (+0.16) | +0.44 (+0.23) | +0.51*** (+0.61) | +0.72*** (+1.00) | +0.51*** (+0.14) | 0 | +0.00 (+0.00) | 0 |
| Tag-CBF | +2.44*** (+0.75) | +0.69* (+0.36) | +0.10 (+0.08) | +0.06 (+0.03) | +3.85*** (+0.87) | -0.77 (-1.00) | -0.79* (-0.88) | -1.08* (-1.00) |
| W-Hybrid + RR-G | -0.12*** (-0.34) | +0.32*** (+1.00) | +0.53*** (+1.00) | +0.72*** (+1.00) | +0.05 (+0.13) | 0 | -0.21 (-1.00) | 0 |
| S-Hybrid-G + RR-G | -0.02*** (-0.23) | +0.40*** (+1.00) | +0.11 (+1.00) | 0 | +0.23*** (+0.24) | -0.19 (-1.00) | -0.93*** (-1.00) | -1.26** (-1.00) |
