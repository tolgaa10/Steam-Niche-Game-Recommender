# 2612201900-test-all

- Original run folder: `testall_20261220-190041`
- Purpose: score every model once on the test window with the selected settings (33 variants, 62,893 players).
- Command: `python run_test_all.py` (v1.0); same step in this package: `python scripts/run_test.py`
- Date: 20 Dec 2026, 19:00
- Duration and peak memory: 14 min (867 s); 4.0 GB
- Input runs: `2612201833-tune-5seeds`
- Checks: 27 run, 0 failed (checks.json); counts of the test phase (counts_check.json)
- Feeds: Table V, Fig. 2, RQ1 shares; Tables VI and VII (A0-A3 and the baselines); demo
- Files: per-player metrics of all variants; top-20 lists of the 13 selected models (Random: seed 0). Added from the v1.0 cache, so that the numbers can be computed without the dataset: `test_items.parquet` (labels of the 37,950 candidate games) and `test_players.parquet` (group, F and test-positive counts of the 62,893 scored players). Left out: `parts/`, the lists of the values that were not selected and those of Random for seeds 1-4 (their coverage is read from `agg_seeds.csv`).

The configuration, log and check files are those of the original run and use its folder and script names (v1.0).
