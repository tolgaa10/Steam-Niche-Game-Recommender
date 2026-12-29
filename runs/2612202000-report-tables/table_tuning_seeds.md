# Tuning with five seeds (validation phase)

Candidate rule: reviewed_or_new (pool fix). Run: `val_seeds_20261220-183305`. Seeds [0, 1, 2, 3, 4]. For seed s (numpy default_rng(s), as in the test phase): explorers = bootstrap sample (with replacement) of the 9,652 validation explorers; mainstream = 9,652 validation mainstream players drawn without replacement; Random uses seed s. Deterministic models were scored once for 56,765 players and the seed values are weighted means of the per-user metrics. Objective of a seed = mean of the two groups' NDCG@10 in that seed. Means ± std over the 5 seeds (ddof = 1).

Selection: RecentPop, ItemKNN, EASE and W-Hybrid take the value with the highest 5-seed mean objective. The re-rankings and the S-Hybrid settings use the group rule on 5-seed means: explorer and mainstream NDCG@10 means each ≥ 95% of the selected EASE's (λ = 50: explorers 0.02846 ± 0.00068, mainstream 0.04619 ± 0.00167); largest admissible value. Each stage is built on the values selected by the 5-seed rule in the stages before it.

Ratios to EASE: "per seed" = mean ± std of the seed-wise ratio; "of means" = ratio of the 5-seed means (the quantity the group rule uses). "Nearest rival" = the other value of the same setting with the closest mean objective; Δ = objective(selected) − objective(rival), paired over seeds; Δ / std(Δ) is given for information and does not change the selection.

| Setting | Search space | Trials | Rule | Selected | Objective (selected) | Expl. NDCG@10 / EASE | Main. NDCG@10 / EASE | Nearest rival | Δ obj. (paired) | Δ / std(Δ) | Old pool (5 seeds) | Same |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RecentPop W | 7, 14, 30, 60, 90 | 5 values × 5 seeds | max mean objective | 60 | 0.01817 ± 0.00061 | 46.3% ± 4.3% | 50.1% ± 1.2% | 7 | 0.00039 ± 0.00023 | 1.69 | 60 | yes |
| ItemKNN k | 25, 50, 100, 200, 400 | 5 values × 5 seeds | max mean objective | 200 | 0.03250 ± 0.00080 | 79.3% ± 2.6% | 91.9% ± 2.1% | 100 | 0.00008 ± 0.00012 | 0.67 | 200 | yes |
| EASE lambda | 50, 100, 500, 1000, 2000 | 5 values × 5 seeds | max mean objective | 50 | 0.03733 ± 0.00078 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100 | 0.00002 ± 0.00016 | 0.14 | 50 | yes |
| W-Hybrid alpha | 0, 0.25, 0.5, 0.75, 1 | 5 values × 5 seeds | max mean objective | 1 | 0.03733 ± 0.00078 | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.75 | 0.00447 ± 0.00051 | 8.75 | 1 | yes |
| W-Hybrid + RR-G lambda | 0, 0.1, 0.25, 0.5, 1 | 5 values × 5 seeds | group rule (5-seed means) | 0.25 | 0.03759 ± 0.00065 | 101.7% ± 0.6% | 100.2% ± 0.8% | 0.1 | 0.00005 ± 0.00006 | 0.77 | 0.25 | yes |
| W-Hybrid + RR-P lambda_max | 0, 0.1, 0.25, 0.5, 1 | 5 values × 5 seeds | group rule (5-seed means) | 0.5 | 0.03757 ± 0.00083 | 101.7% ± 0.7% | 100.0% ± 0.0% | 0.25 | 0.00002 ± 0.00012 | 0.16 | 0.5 | yes |
| S-Hybrid-G rho | 0, 0.1, 0.2, 0.3, 0.5 | 5 values × 5 seeds | group rule (5-seed means) | 0.1 | 0.03596 ± 0.00068 | 96.7% ± 0.3% | 96.1% ± 0.5% | 0 | -0.00136 ± 0.00011 | -11.99 | 0.1 | yes |
| S-Hybrid-P rho_max | 0, 0.1, 0.2, 0.3, 0.5 | 5 values × 5 seeds | group rule (5-seed means) | 0.2 | 0.03675 ± 0.00082 | 96.0% ± 0.3% | 100.0% ± 0.0% | 0 | -0.00057 ± 0.00004 | -13.04 | 0.2 | yes |
| S-Hybrid-G + RR-G lambda | 0, 0.1, 0.25, 0.5, 1 | 5 values × 5 seeds | group rule (5-seed means) | 0.25 | 0.03629 ± 0.00055 | 98.9% ± 0.8% | 96.2% ± 1.0% | 0.1 | 0.00016 ± 0.00016 | 0.96 | 0.25 | yes |
| S-Hybrid-P + RR-P lambda_max | 0, 0.1, 0.25, 0.5, 1 | 5 values × 5 seeds | group rule (5-seed means) | 0.5 | 0.03709 ± 0.00080 | 98.4% ± 0.7% | 100.0% ± 0.0% | 0.25 | 0.00007 ± 0.00010 | 0.70 | 0.5 | yes |

All selections equal those with the old candidate rule: **yes**.
Trials: 50 (setting × value), each on 5 seeds. Time 27.3 min, peak memory 3.48 GB.

Checks: per seed the explorer set has exactly as many draws as validation explorers and the mainstream set the same number (True); "Obj. on earlier set" and "Old pool obj." are the objectives on the same player set (all explorers with weight 1 + the first tuning sample) with the new and the old candidate rule, for the 53 trials that exist in both runs. Largest number of players whose NDCG@10 differs between the rules, over the trials of a model: Random 21, MostPop 0, TagCBF 468, RecentPop 0, ItemKNN 0, EASE 0, W-Hybrid 468, W-Hybrid + RR-G 126, W-Hybrid + RR-P 11, S-Hybrid-G 122, S-Hybrid-P 34, S-Hybrid-G + RR-G 36, S-Hybrid-P + RR-P 12; all metrics in [0, 1] (True). Smoke test: a deterministic model gives identical per-user metrics when scored separately in two seeds' samples; leak check as before.

## All trials

| Setting | Trial | Objective | Expl. NDCG@10 | Main. NDCG@10 | Expl. / EASE (per seed) | Main. / EASE (per seed) | Expl. / EASE (of means) | Main. / EASE (of means) | Admissible | Selected | Obj. on earlier set | Old pool obj. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RecentPop | RecentPop|W=14 | 0.01457 ± 0.00048 | 0.01251 ± 0.00071 | 0.01662 ± 0.00053 | 44.0% ± 3.4% | 36.0% ± 0.5% | 44.0% | 36.0% | – |  | 0.01412 | 0.01412 |
| RecentPop | RecentPop|W=30 | 0.01618 ± 0.00053 | 0.01412 ± 0.00091 | 0.01824 ± 0.00088 | 49.7% ± 3.8% | 39.5% ± 0.5% | 49.6% | 39.5% | – |  | 0.01592 | 0.01592 |
| RecentPop | RecentPop|W=60 | 0.01817 ± 0.00061 | 0.01316 ± 0.00106 | 0.02317 ± 0.00130 | 46.3% ± 4.3% | 50.1% ± 1.2% | 46.3% | 50.2% | – | ✔ | 0.01805 | 0.01805 |
| RecentPop | RecentPop|W=7 | 0.01778 ± 0.00072 | 0.01317 ± 0.00089 | 0.02238 ± 0.00115 | 46.3% ± 4.0% | 48.4% ± 1.0% | 46.3% | 48.5% | – |  | 0.01703 | 0.01703 |
| RecentPop | RecentPop|W=90 | 0.01558 ± 0.00056 | 0.01108 ± 0.00109 | 0.02008 ± 0.00136 | 39.0% ± 4.2% | 43.4% ± 1.4% | 38.9% | 43.5% | – |  | 0.01541 | 0.01541 |
| ItemKNN | ItemKNN|k=100 | 0.03241 ± 0.00075 | 0.02281 ± 0.00023 | 0.04201 ± 0.00157 | 80.2% ± 2.6% | 91.0% ± 2.0% | 80.2% | 91.0% | – |  | 0.03312 | 0.03312 |
| ItemKNN | ItemKNN|k=200 | 0.03250 ± 0.00080 | 0.02254 ± 0.00045 | 0.04245 ± 0.00183 | 79.3% ± 2.6% | 91.9% ± 2.1% | 79.2% | 91.9% | – | ✔ | 0.03280 | 0.03280 |
| ItemKNN | ItemKNN|k=25 | 0.03127 ± 0.00080 | 0.02313 ± 0.00054 | 0.03940 ± 0.00177 | 81.3% ± 1.9% | 85.3% ± 2.3% | 81.3% | 85.3% | – |  | 0.03177 | 0.03177 |
| ItemKNN | ItemKNN|k=400 | 0.03116 ± 0.00078 | 0.02135 ± 0.00036 | 0.04096 ± 0.00158 | 75.1% ± 2.2% | 88.7% ± 2.6% | 75.0% | 88.7% | – |  | 0.03155 | 0.03155 |
| ItemKNN | ItemKNN|k=50 | 0.03223 ± 0.00059 | 0.02341 ± 0.00037 | 0.04106 ± 0.00149 | 82.3% ± 2.2% | 88.9% ± 2.7% | 82.3% | 88.9% | – |  | 0.03276 | 0.03276 |
| EASE | EASE|lambda=100 | 0.03730 ± 0.00076 | 0.02845 ± 0.00084 | 0.04616 ± 0.00157 | 100.0% ± 0.9% | 99.9% ± 0.4% | 100.0% | 99.9% | – |  | 0.03798 | 0.03798 |
| EASE | EASE|lambda=1000 | 0.03682 ± 0.00078 | 0.02764 ± 0.00089 | 0.04600 ± 0.00147 | 97.1% ± 1.3% | 99.6% ± 1.3% | 97.1% | 99.6% | – |  | 0.03718 | 0.03718 |
| EASE | EASE|lambda=2000 | 0.03606 ± 0.00076 | 0.02651 ± 0.00095 | 0.04561 ± 0.00133 | 93.1% ± 1.7% | 98.8% ± 1.6% | 93.2% | 98.7% | – |  | 0.03623 | 0.03623 |
| EASE | EASE|lambda=50 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | – | ✔ | 0.03803 | 0.03803 |
| EASE | EASE|lambda=500 | 0.03710 ± 0.00075 | 0.02785 ± 0.00090 | 0.04635 ± 0.00147 | 97.9% ± 1.0% | 100.4% ± 1.1% | 97.9% | 100.3% | – |  | 0.03753 | 0.03753 |
| W-Hybrid | Hybrid|lambda=50|alpha=0 | 0.00576 ± 0.00025 | 0.00512 ± 0.00047 | 0.00640 ± 0.00020 | 18.0% ± 1.7% | 13.9% ± 0.6% | 18.0% | 13.9% | – |  | 0.00576 | 0.00545 |
| W-Hybrid | Hybrid|lambda=50|alpha=0.25 | 0.01249 ± 0.00093 | 0.01158 ± 0.00084 | 0.01340 ± 0.00121 | 40.7% ± 3.4% | 29.0% ± 2.3% | 40.7% | 29.0% | – |  | 0.01357 | 0.01351 |
| W-Hybrid | Hybrid|lambda=50|alpha=0.5 | 0.02039 ± 0.00103 | 0.01955 ± 0.00080 | 0.02122 ± 0.00169 | 68.8% ± 3.9% | 45.9% ± 3.2% | 68.7% | 45.9% | – |  | 0.02136 | 0.02137 |
| W-Hybrid | Hybrid|lambda=50|alpha=0.75 | 0.03285 ± 0.00067 | 0.02583 ± 0.00044 | 0.03988 ± 0.00163 | 90.8% ± 1.5% | 86.3% ± 1.5% | 90.8% | 86.3% | – |  | 0.03366 | 0.03368 |
| W-Hybrid | Hybrid|lambda=50|alpha=1 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | – | ✔ | 0.03803 | 0.03803 |
| W-Hybrid + RR-G | GlobalReRank|lambda=50|alpha=1|lambda=0 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | yes |  | 0.03803 | 0.03803 |
| W-Hybrid + RR-G | GlobalReRank|lambda=50|alpha=1|lambda=0.1 | 0.03755 ± 0.00067 | 0.02875 ± 0.00080 | 0.04634 ± 0.00144 | 101.0% ± 0.6% | 100.3% ± 0.5% | 101.0% | 100.3% | yes |  | 0.03820 | 0.03820 |
| W-Hybrid + RR-G | GlobalReRank|lambda=50|alpha=1|lambda=0.25 | 0.03759 ± 0.00065 | 0.02893 ± 0.00080 | 0.04626 ± 0.00132 | 101.7% ± 0.6% | 100.2% ± 0.8% | 101.7% | 100.1% | yes | ✔ | 0.03839 | 0.03839 |
| W-Hybrid + RR-G | GlobalReRank|lambda=50|alpha=1|lambda=0.5 | 0.03552 ± 0.00041 | 0.02883 ± 0.00058 | 0.04221 ± 0.00090 | 101.3% ± 0.9% | 91.4% ± 1.5% | 101.3% | 91.4% | no |  | 0.03597 | 0.03595 |
| W-Hybrid + RR-G | GlobalReRank|lambda=50|alpha=1|lambda=1 | 0.01835 ± 0.00055 | 0.01747 ± 0.00056 | 0.01924 ± 0.00088 | 61.4% ± 1.9% | 41.7% ± 1.4% | 61.4% | 41.6% | no |  | 0.01902 | 0.01845 |
| W-Hybrid + RR-P | PerPlayerReRank|lambda=50|alpha=1|lambda_max=0 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | yes |  | 0.03803 | 0.03803 |
| W-Hybrid + RR-P | PerPlayerReRank|lambda=50|alpha=1|lambda_max=0.1 | 0.03745 ± 0.00076 | 0.02871 ± 0.00079 | 0.04619 ± 0.00167 | 100.9% ± 0.6% | 100.0% ± 0.0% | 100.9% | 100.0% | yes |  | 0.03809 | 0.03809 |
| W-Hybrid + RR-P | PerPlayerReRank|lambda=50|alpha=1|lambda_max=0.25 | 0.03755 ± 0.00077 | 0.02891 ± 0.00078 | 0.04619 ± 0.00167 | 101.6% ± 0.6% | 100.0% ± 0.0% | 101.6% | 100.0% | yes |  | 0.03824 | 0.03824 |
| W-Hybrid + RR-P | PerPlayerReRank|lambda=50|alpha=1|lambda_max=0.5 | 0.03757 ± 0.00083 | 0.02894 ± 0.00065 | 0.04619 ± 0.00167 | 101.7% ± 0.7% | 100.0% ± 0.0% | 101.7% | 100.0% | yes | ✔ | 0.03821 | 0.03821 |
| W-Hybrid + RR-P | PerPlayerReRank|lambda=50|alpha=1|lambda_max=1 | 0.03421 ± 0.00085 | 0.02222 ± 0.00053 | 0.04619 ± 0.00167 | 78.1% ± 2.0% | 100.0% ± 0.0% | 78.1% | 100.0% | no |  | 0.03466 | 0.03457 |
| S-Hybrid-G | SHybridGlobal|lambda=50|rho=0 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | yes |  | 0.03803 | 0.03803 |
| S-Hybrid-G | SHybridGlobal|lambda=50|rho=0.1 | 0.03596 ± 0.00068 | 0.02753 ± 0.00068 | 0.04440 ± 0.00142 | 96.7% ± 0.3% | 96.1% ± 0.5% | 96.7% | 96.1% | yes | ✔ | 0.03658 | 0.03648 |
| S-Hybrid-G | SHybridGlobal|lambda=50|rho=0.2 | 0.03388 ± 0.00080 | 0.02609 ± 0.00070 | 0.04167 ± 0.00160 | 91.7% ± 0.7% | 90.2% ± 0.7% | 91.7% | 90.2% | no |  | 0.03457 | 0.03446 |
| S-Hybrid-G | SHybridGlobal|lambda=50|rho=0.3 | 0.03159 ± 0.00075 | 0.02445 ± 0.00078 | 0.03873 ± 0.00162 | 85.9% ± 0.8% | 83.8% ± 0.9% | 85.9% | 83.9% | no |  | 0.03247 | 0.03233 |
| S-Hybrid-G | SHybridGlobal|lambda=50|rho=0.5 | 0.02490 ± 0.00079 | 0.01950 ± 0.00075 | 0.03029 ± 0.00176 | 68.5% ± 1.2% | 65.6% ± 1.8% | 68.5% | 65.6% | no |  | 0.02581 | 0.02548 |
| S-Hybrid-P | SHybridPerPlayer|lambda=50|rho_max=0 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | yes |  | 0.03803 | 0.03803 |
| S-Hybrid-P | SHybridPerPlayer|lambda=50|rho_max=0.1 | 0.03733 ± 0.00078 | 0.02846 ± 0.00068 | 0.04619 ± 0.00167 | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% | 100.0% | yes |  | 0.03803 | 0.03803 |
| S-Hybrid-P | SHybridPerPlayer|lambda=50|rho_max=0.2 | 0.03675 ± 0.00082 | 0.02732 ± 0.00069 | 0.04619 ± 0.00167 | 96.0% ± 0.3% | 100.0% ± 0.0% | 96.0% | 100.0% | yes | ✔ | 0.03745 | 0.03737 |
| S-Hybrid-P | SHybridPerPlayer|lambda=50|rho_max=0.3 | 0.03604 ± 0.00086 | 0.02589 ± 0.00070 | 0.04619 ± 0.00167 | 91.0% ± 0.7% | 100.0% ± 0.0% | 91.0% | 100.0% | no |  | 0.03675 | 0.03666 |
| S-Hybrid-P | SHybridPerPlayer|lambda=50|rho_max=0.5 | 0.03450 ± 0.00082 | 0.02281 ± 0.00083 | 0.04619 ± 0.00167 | 80.1% ± 1.1% | 100.0% ± 0.0% | 80.2% | 100.0% | no |  | 0.03525 | 0.03509 |
| S-Hybrid-G + RR-G | SHybridGlobalReRank|lambda=50|rho=0.1|lambda=0 | 0.03596 ± 0.00068 | 0.02753 ± 0.00068 | 0.04440 ± 0.00142 | 96.7% ± 0.3% | 96.1% ± 0.5% | 96.7% | 96.1% | yes |  | 0.03658 | 0.03648 |
| S-Hybrid-G + RR-G | SHybridGlobalReRank|lambda=50|rho=0.1|lambda=0.1 | 0.03613 ± 0.00064 | 0.02774 ± 0.00073 | 0.04453 ± 0.00130 | 97.5% ± 0.4% | 96.4% ± 0.8% | 97.5% | 96.4% | yes |  | 0.03676 | 0.03666 |
| S-Hybrid-G + RR-G | SHybridGlobalReRank|lambda=50|rho=0.1|lambda=0.25 | 0.03629 ± 0.00055 | 0.02816 ± 0.00074 | 0.04442 ± 0.00123 | 98.9% ± 0.8% | 96.2% ± 1.0% | 98.9% | 96.2% | yes | ✔ | 0.03698 | 0.03688 |
| S-Hybrid-G + RR-G | SHybridGlobalReRank|lambda=50|rho=0.1|lambda=0.5 | 0.03543 ± 0.00045 | 0.02822 ± 0.00064 | 0.04264 ± 0.00101 | 99.2% ± 0.7% | 92.4% ± 1.4% | 99.1% | 92.3% | no |  | 0.03601 | 0.03592 |
| S-Hybrid-G + RR-G | SHybridGlobalReRank|lambda=50|rho=0.1|lambda=1 | 0.02329 ± 0.00062 | 0.02049 ± 0.00052 | 0.02608 ± 0.00092 | 72.0% ± 2.6% | 56.5% ± 1.3% | 72.0% | 56.5% | no |  | 0.02381 | 0.02371 |
| S-Hybrid-P + RR-P | SHybridPerPlayerReRank|lambda=50|rho_max=0.2|lambda_max=0 | 0.03675 ± 0.00082 | 0.02732 ± 0.00069 | 0.04619 ± 0.00167 | 96.0% ± 0.3% | 100.0% ± 0.0% | 96.0% | 100.0% | yes |  | 0.03745 | 0.03737 |
| S-Hybrid-P + RR-P | SHybridPerPlayerReRank|lambda=50|rho_max=0.2|lambda_max=0.1 | 0.03680 ± 0.00080 | 0.02741 ± 0.00070 | 0.04619 ± 0.00167 | 96.3% ± 0.5% | 100.0% ± 0.0% | 96.3% | 100.0% | yes |  | 0.03750 | 0.03741 |
| S-Hybrid-P + RR-P | SHybridPerPlayerReRank|lambda=50|rho_max=0.2|lambda_max=0.25 | 0.03702 ± 0.00074 | 0.02785 ± 0.00077 | 0.04619 ± 0.00167 | 97.8% ± 0.7% | 100.0% ± 0.0% | 97.8% | 100.0% | yes |  | 0.03769 | 0.03761 |
| S-Hybrid-P + RR-P | SHybridPerPlayerReRank|lambda=50|rho_max=0.2|lambda_max=0.5 | 0.03709 ± 0.00080 | 0.02799 ± 0.00061 | 0.04619 ± 0.00167 | 98.4% ± 0.7% | 100.0% ± 0.0% | 98.3% | 100.0% | yes | ✔ | 0.03772 | 0.03764 |
| S-Hybrid-P + RR-P | SHybridPerPlayerReRank|lambda=50|rho_max=0.2|lambda_max=1 | 0.03484 ± 0.00082 | 0.02348 ± 0.00063 | 0.04619 ± 0.00167 | 82.5% ± 2.2% | 100.0% ± 0.0% | 82.5% | 100.0% | no |  | 0.03541 | 0.03533 |

Untuned baselines:

| Model | Objective (mean ± std over its seeds) | Seeds |
|---|---|---|
| Random|s=0 | 0.00017 ± 0.00000 | 1 |
| Random|s=1 | 0.00016 ± 0.00000 | 1 |
| Random|s=2 | 0.00011 ± 0.00000 | 1 |
| Random|s=3 | 0.00022 ± 0.00000 | 1 |
| Random|s=4 | 0.00016 ± 0.00000 | 1 |
| MostPop | 0.01103 ± 0.00061 | 5 |
| TagCBF | 0.00576 ± 0.00025 | 5 |
