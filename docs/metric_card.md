# Metric card

Every player metric is computed on the full ranking of the player's candidates, cut at K = 10 (report) and K = 20. `rel` = all positives of the player in the test window, including those outside the candidate
set. Group value of a seed = mean over the sampled players (exploratory players: weight = number of draws); reported value = mean over the five seeds, std with ddof = 1. Players for whom a metric is undefined are left
out of the mean.

Ties: a ranking tie is broken by the lower game id, for every model (`topk_det` in `src/models.py`). Popularity groups of Miscal.: ties by game id as well.

| Metric | Definition | Formula | Defined for | Scale | Code | Test |
|---|---|---|---|---|---|---|
| NDCG@K | accuracy with binary relevance | DCG = Σ_{p≤K} hit_p / log2(p+1); IDCG = Σ_{p≤min(\|rel\|,K)} 1 / log2(p+1); DCG / IDCG | every scored player | 0–1, higher is better; ×100 in the report | `src/metrics.py`, `evaluate_lists` | `test_metrics.py` |
| Recall@K | share of the positives found | hits / \|rel\| | every scored player | 0–1 | same | `test_metrics.py` |
| Niche-Recall@K (Niche-R) | share of the niche positives found | hits on niche games / niche positives | players with ≥ 1 niche positive (3,321 / 511 per seed, exploratory / mainstream) | 0–1; ×100 | same | `test_metrics.py` |
| New-Recall@K (New-R) | the same for cold-new and warm-new games | hits on new games / new positives | players with ≥ 1 new positive (4,985 / 1,889) | 0–1; ×100 | same | `test_metrics.py` |
| ColdStrict-Recall@K (CS-R) | the same for cold-new games without any history review | hits on them / positives on them | players with ≥ 1 such positive (3,388 / 1,118) | 0–1; ×100 | same | `test_metrics.py` |
| ARP@K | average normalized popularity of the list | mean of p̂_i = log(1+pop_i) / log(1+max pop) | every scored player | 0–1, lower = less popular | same | `test_metrics.py` |
| Cov.@K | long-tail coverage | candidate niche and new games in ≥ 1 list of the group / all of them | group and seed, not a player | 0–1, higher = more games shown | `src/metrics.py`, `coverage` | `test_metrics.py` |
| Miscal.@K | popularity miscalibration | JSD (base 2) between the head/mid/tail shares of the history positives and of the list; head and tail: most and least popular games holding 20% of the reviews each | players with ≥ 1 history positive | 0–1 bit, lower = better calibrated | `src/metrics.py`, `jsd` | `test_metrics.py` |
| CBF share@K | share of listed games outside the EASE set | games with < 20 reviews in the list / games in the list | every scored player | 0–1, descriptive | `src/switch.py`, `cbf_share` | – |
| Target share@K | share of niche or new games in the list | target games in the list / games in the list | every scored player | 0–1, descriptive | `src/metrics.py` | – |

## Quantities used by the system and the tests

| Quantity | Definition | Code | Test |
|---|---|---|---|
| F(NR_u) | strict percentile: share of eligible players with a lower niche share; NR_u = 0 gives 0 | `src/data.py`, `strict_percentile` | `test_switch_rerank.py` |
| Slot positions | position p is a Tag-CBF slot when ⌊ρ_u p⌋ > ⌊ρ_u (p−1)⌋ | `src/switch.py`, `cbf_slots` | `test_switch_rerank.py` |
| Re-ranking | s' = s − λ_u p̂_i, s min-max normalized per player | `src/switch.py`, `src/models.py` | `test_switch_rerank.py` |
| Removal of seen games | a reviewed game never enters a list | `src/models.py`, `src/switch.py` | `test_switch_rerank.py` |
| Paired test | two-sided Wilcoxon signed-rank (Pratt); no non-zero pair: p = 1 | `src/significance.py`, `paired_test` | `test_statistics.py` |
| Effect size r | (R⁺ − R⁻) / (R⁺ + R⁻) on the non-zero pairs with Pratt ranks | same | `test_statistics.py` |
| Holm correction | over the 144 tests of one K | `src/significance.py`, `holm` | `test_statistics.py` |
| Game labels, candidates | Table III | `src/data.py`, `derive_history` | `test_labels.py` |

The tests hold small examples; the calculation by hand of every expected value is in a comment.
