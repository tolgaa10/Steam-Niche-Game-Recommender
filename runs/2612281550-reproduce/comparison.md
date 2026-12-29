# Comparison with the references

Mode: `--from-runs`; run folder `2612281550-reproduce`.

**Overall: PASS** (372 of 372 comparisons pass; one line of part 1 stands for a whole table). All lines: comparison.csv.

| Part | Comparisons | PASS | FAIL |
|---|---|---|---|
| 1 result tables | 14 | 14 | 0 |
| 2 report tables | 286 | 286 | 0 |
| 3 text, Tables II-III | 68 | 68 | 0 |
| 4 per-seed values | 3 | 3 | 0 |
| 5 figure | 1 | 1 | 0 |

## Known errors of report v1.0

The report v1.0 prints 10 numbers wrongly. The result files of v1.0 were already correct; the numbers will be corrected in the report v1.1, and the comparison uses the correct values. No result, selection or conclusion depends on them.

| Place | Item | Printed in v1.0 | Correct value | Computed here | Reason |
|---|---|---|---|---|---|
| Table IV | W-Hybrid + RR-G, Obj. ×100 | 3.76±0.07 | 3.76±0.06 | 3.76±0.06 | rounded twice: std 0.0646 -> 0.065 -> 0.07 |
| Table IV | S-Hybrid-P, Obj. ×100 | 3.67±0.08 | 3.68±0.08 | 3.68±0.08 | rounded twice: mean 3.6755 -> 3.675 -> 3.67 |
| Table V | Random, Expl. NDCG | 0.03 | 0.01 | 0.01 | does not match the result files |
| Table V | Random, Expl. New-R | 0.01 | 0.02 | 0.02 | does not match the result files |
| Table V | Random, Expl. CS-R | 0.02 | 0.03 | 0.03 | does not match the result files |
| Table V | Tag-CBF, Expl. ARP | 0.547 | 0.497 | 0.497 | exchanged with the mainstream value |
| Table V | Tag-CBF, Main. ARP | 0.497 | 0.547 | 0.547 | exchanged with the explorer value |
| Table III | cutoffs_entropy_nr_nichepop | 0.587 / 0.025 / 268 | 0.587 / 0.025 / 269 | 0.587 / 0.025 / 269 | ties at the head cut-off were not considered: a niche game has at most 269 reviews, not 268 (see the note on ties) |
| IV-D | a6_loss_explorers_mainstream | 17% / 12% | 16% / 12% | 16% / 12% | rounded twice: 16.497% -> 16.5% -> 17% |
| V-D | sensitivity_niche_share_ratio | 2.5 to 4.7 | 2.5 to 4.6 | 2.5 to 4.6 | rounded twice: 4.647 -> 4.65 -> 4.7 (niche share top 20%) |

### Note on ties at the head cut-off (Table III and Section III-E, "pop_i ≤ 268")

The value belongs to the test phase: its definitions are computed from all reviews before 30 September 2022 (training and validation data; `hist` in the exploratory analysis `eda.py` of v0.2, caption of Table II). The analysis reported 269 reviews for the last head game, and the report took one less, 268, as the maximum of a niche game. That holds only without ties, and it is wrong in this phase:

| phase | games with a review | head games (20%) | reviews of the last head game | games with more reviews | games with exactly that many | of these head | niche | neither | most reviews of a niche game |
|---|---|---|---|---|---|---|---|---|---|
| test | 36,102 | 7,221 | 269 | 7,220 | 10 | 1 | 8 | 1 | 269 |

Rule for the ties: the head games are the first ceil(0.20 x number of games with a review) rows after sorting the catalog by the number of reviews (descending). There is no second sort key: the order of games with the same number of reviews is the one left by the pandas default sort (quicksort, not stable), so it follows neither the game id nor the positive ratio. It is the same in `eda.py` (v0.2) and in `src/data.py`, and with the pinned package versions it is repeated exactly. The tied games that are not head are niche when at least 70% of their reviews are positive. In the validation phase the last head game also has 269 reviews (15 games are tied: 7 head, 4 niche, 4 neither), so 268 is not the maximum there either.

## Result tables, per-seed values and figures

| Item | Reference | Computed | Status |
|---|---|---|---|
| table_tuning_seeds.csv | 110 cells | 110 equal (largest difference 0.0e+00) | PASS |
| table_main_K10.csv | 533 cells | 533 equal (largest difference 1.1e-16) | PASS |
| table_main_K20.csv | 533 cells | 533 equal (largest difference 1.1e-16) | PASS |
| table_paper_K10.csv | 377 cells | 377 equal (largest difference 1.1e-16) | PASS |
| table_ablation_K10.csv | 1134 cells | 1134 equal (largest difference 0.0e+00) | PASS |
| table_ablation_K20.csv | 1134 cells | 1134 equal (largest difference 0.0e+00) | PASS |
| significance_K10.csv | 2880 cells | 2880 equal (largest difference 0.0e+00) | PASS |
| significance_K20.csv | 2880 cells | 2880 equal (largest difference 0.0e+00) | PASS |
| significance_coverage.csv | 432 cells | 432 equal (largest difference 0.0e+00) | PASS |
| table_sensitivity.csv | 767 cells | 767 equal (largest difference 9.8e-15) | PASS |
| table_users_K10.md | 294 cells | 294 equal | PASS |
| table_users_K20.md | 294 cells | 294 equal | PASS |
| table_rq1.md | 20 cells | 20 equal | PASS |
| table_significance_paper.md | 117 cells | 117 equal | PASS |
| test run, agg_seeds.csv | 4880 values | 4880 equal | PASS |
| ablation, agg_seeds.csv | 1680 values | 1680 equal | PASS |
| RQ1 shares, rq1_seeds.csv | 30 values | 30 equal | PASS |
| fig_rerank_lambda.png | 2040 x 1050 pixels | 0.000% of the pixels differ | PASS |

## Numbers of the text and of Tables II and III

| Item | Report | Computed | Status |
|---|---|---|---|
| reviews_players_games (Table II) | 41.15 M / 13.78 M / 37,610 | 41.15 M / 13.78 M / 37,610 | PASS |
| review_period (Table II) | 2010-10-15 - 2022-12-31 | 2010-10-15 - 2022-12-31 | PASS |
| split_reviews (Table II) | 35.92 M / 2.18 M / 3.05 M | 35.92 M / 2.18 M / 3.05 M | PASS |
| positive_share_h0_h2_h5 (Table II) | 85.8% / 80.0% / 73.0% | 85.8% / 80.0% / 73.0% | PASS |
| eligible_explorers_mainstream (Table II) | 221,221 / 11,802 / 162,124 | 221,221 / 11,802 / 162,124 | PASS |
| head_games (Table II, V-A) | 7,221; 96.2% | 7,221; 96.2% | PASS |
| niche_games_m3_m5_m10 (Table II) | 18,654 / 17,838 / 15,134 | 18,654 / 17,838 / 15,134 | PASS |
| new_games_cold_warm (Table II) | 1,782 / 1,615 | 1,782 / 1,615 | PASS |
| ease_games (Table II) | 23,491 | 23,491 | PASS |
| test_positives_all_niche_new (Table II) | 2.40 M / 57,345 / 214,333 | 2.40 M / 57,345 / 214,333 | PASS |
| cutoffs_entropy_nr_nichepop (Table III) (corrected) | 0.587 / 0.025 / 269 | 0.587 / 0.025 / 269 | PASS |
| zero_hours_share (III-H) | 0.4% | 0.4% | PASS |
| validation_eligible_explorers_mainstream (IV-A) | 161,876 / 9,652 / 116,784 | 161,876 / 9,652 / 116,784 | PASS |
| validation_ease_games (IV-A) | 22,465 | 22,465 | PASS |
| positives_outside_candidates (IV-B) | 55,026 | 55,026 | PASS |
| cold_strict_games (IV-B) | 1,641 | 1,641 | PASS |
| players_per_mean_explorers (IV-B) | 11,802 / 3,321 / 4,985 / 3,388 | 11,802 / 3,321 / 4,985 / 3,388 | PASS |
| players_per_mean_mainstream (IV-B) | 11,802 / 511 / 1,889 / 1,118 | 11,802 / 511 / 1,889 / 1,118 | PASS |
| rq1_niche_share_explorers (IV-C) | 0.106 ± 0.002 | 0.106 ± 0.002 | PASS |
| rq1_niche_share_mainstream (IV-C) | 0.027 ± 0.001 | 0.027 ± 0.001 | PASS |
| rq1_new_share_explorers (IV-C) | 0.214 ± 0.001 | 0.214 ± 0.001 | PASS |
| rq1_new_share_mainstream (IV-C) | 0.108 ± 0.002 | 0.108 ± 0.002 | PASS |
| rq1_ratio_niche_new (Abstract, V-A) | 4 / 2 | 4 / 2 | PASS |
| ndcg_ease (IV-C) | 3.00 ± 0.09 / 4.21 ± 0.07 | 3.00 ± 0.09 / 4.21 ± 0.07 | PASS |
| niche_r_itemknn_ease_tagcbf (IV-C) | 0.90 ± 0.19 / 0.63 ± 0.16 / 0.73 ± 0.17 | 0.90 ± 0.19 / 0.63 ± 0.16 / 0.73 ± 0.17 | PASS |
| new_r_recentpop (IV-C) | 0.83 ± 0.15 / 1.64 ± 0.22 | 0.83 ± 0.15 / 1.64 ± 0.22 | PASS |
| cs_r_tagcbf (IV-C) | 0.65 ± 0.13 | 0.65 ± 0.13 | PASS |
| cs_r_switching (IV-C) | 0.71 ± 0.17 | 0.71 ± 0.17 | PASS |
| cs_r_of_cf_and_popularity_models (IV-C) | 0 | 0 | PASS |
| niche_r_rr_global_perplayer (IV-C) | 0.97 ± 0.20 / 1.37 ± 0.19 | 0.97 ± 0.20 / 1.37 ± 0.19 | PASS |
| ndcg_mainstream_global_lambda_0.5 (IV-C) | 3.78 ± 0.07 | 3.78 ± 0.07 | PASS |
| system_ndcg_niche_new_cs (IV-C) | 2.91 ± 0.07 / 1.31 ± 0.17 / 0.74 ± 0.09 / 0.71 ± 0.17 | 2.91 ± 0.07 / 1.31 ± 0.17 / 0.74 ± 0.09 / 0.71 ± 0.17 | PASS |
| system_ndcg_share_of_ease (IV-C) | 97% | 97% | PASS |
| sg_rrg_mainstream_ndcg (IV-C) | 4.03 ± 0.06 | 4.03 ± 0.06 | PASS |
| sg_rrg_mainstream_share_of_ease (IV-C) | 96% | 96% | PASS |
| a4_mainstream_loss (IV-D, V-A) | 14% | 14% | PASS |
| a6_loss_explorers_mainstream (IV-D) (corrected) | 16% / 12% | 16% / 12% | PASS |
| a5_coverage_factor (IV-D, V-A) | 2 | 2 | PASS |
| tests_in_holm_family (IV-E) | 144 | 144 | PASS |
| vs_ease_ndcg_ci (IV-E) | -0.15 to -0.03 | -0.15 to -0.03 | PASS |
| vs_ease_ndcg_relative (Abstract, IV-E) | -3.0% | -3.0% | PASS |
| vs_ease_ndcg_r (IV-E) | -0.17 | -0.17 | PASS |
| vs_ease_niche_r_relative (IV-E) | +103% | +103% | PASS |
| vs_ease_players_with_other_hit_niche_new_cs (IV-E) | 42 / 51 / 36 | 42 / 51 / 36 | PASS |
| vs_ease_all_in_favour_of_system (IV-E) | yes | yes | PASS |
| a1_ndcg_relative (IV-E, V-A) | -4.0% | -4.0% | PASS |
| a5_players_with_other_hit (IV-E) | 39 | 39 | PASS |
| vs_sg_rrg_ndcg_ci (IV-E) | -0.05 to 0.02 | -0.05 to 0.02 | PASS |
| miscal_reduction (Abstract) | 61% | 61% | PASS |
| new_r_more_than_five_fold (Abstract) | yes | yes | PASS |
| coverage_factor_to_ease (V-A) | 4 | 4 | PASS |
| target_share_of_explorer_ease_lists (V-A) | 1.9% | 1.9% | PASS |
| tagcbf_less_accurate_on_validation (V-B) | 6 | 6 | PASS |
| warm_recall_recentpop_system (V-B) | 1.98 / 0.72 | 1.98 / 0.72 | PASS |
| sensitivity_settings_raised_in_all_seeds (V-D) | 12 / 12 | 12 / 12 | PASS |
| sensitivity_ndcg_kept (V-D) | 96% to 99% | 96% to 99% | PASS |
| sensitivity_niche_share_ratio (V-D) (corrected) | 2.5 to 4.6 | 2.5 to 4.6 | PASS |
| sensitivity_new_share_ratio (V-D) | 1.5 to 2.2 | 1.5 to 2.2 | PASS |
| catalog_games (III-A) | 50,872 | 50,872 | PASS |
| duplicate_pairs (III-D) | 21 | 21 | PASS |
| test_positives_on_unseen_games (III-D) | 16.4% | 16.4% | PASS |
| eligible_without_niche_positive (III-E) | 73.3%; median 0 | 73.3%; median 0 | PASS |
| fewest_reviews_of_a_head_game (III-E) | 269 | 269 | PASS |
| cold_new_dropped_for_tags (III-H) | 174 | 174 | PASS |
| zero_hours_reviews (III-H) | 176,329 | 176,329 | PASS |
| a4_tagcbf_games_per_top10 (IV-D) | 2 | 2 | PASS |
| system_recall_niche_new (V-B) | 1.3% / 0.7% | 1.3% / 0.7% | PASS |
| settings_with_niche_share_cutoff_zero (V-D) | h=5, nicheshare=33 | h=5, nicheshare=33 | PASS |

Not compared: running times and memory (they depend on the computer; see steps.json of the runs) and two facts about earlier experiments that the final runs do not contain: the 9.5% NDCG@10 loss under the first selection rule and the single-seed ItemKNN choice k = 100 (Section IV-A). Table I and Fig. 1 hold no computed numbers (Fig. 1 is drawn again; the fonts of the computer can change its look).
