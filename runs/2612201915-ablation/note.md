# 2612201915-ablation

- Original run folder: `ablation_20261220-191526`
- Purpose: ablation variants A4 (F = 1), A5 (random games in the slots, one draw per seed), A6 (ItemKNN instead of EASE) on the players of the test run.
- Command: `python ablation.py` (v1.0); same step in this package: `python scripts/run_ablation.py`
- Date: 20 Dec 2026, 19:15
- Duration and peak memory: 9 min (557 s); 3.8 GB
- Input runs: `2612201900-test-all`
- Checks: 20 run, 0 failed; A0, A2 and A3 scored again equal the saved test results exactly (checks.json)
- Feeds: Table VI; Table VII (A4-A6)
- Files: per-player metrics and lists of A4-A6, aggregates of A0-A6. Left out: `parts/`.

The configuration, log and check files are those of the original run and use its folder and script names (v1.0).
